"""One-click OTA episode packager & manifest updater for 《汐见风铃与盛夏微光》.

Usage:
  python tools/publish_episode.py s2_ep01
  python tools/publish_episode.py --all
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
import time
import zipfile
from pathlib import Path

MONTH_RE = re.compile(r"^\d{4}-(0[1-9]|1[0-2])$")
STORY_DATE_RE = re.compile(
    r"^(?:(?:0?[1-9]|1[0-2])月(?:0?[1-9]|[12]\d|3[01])日|(?:0[1-9]|1[0-2])\.(?:0[1-9]|[12]\d|3[01]))$"
)

PROJECT_ROOT = Path(__file__).resolve().parent.parent
OTA_DIR = PROJECT_ROOT / "ota"
SOURCE_DIR = OTA_DIR / "source"
EPISODES_DIR = OTA_DIR / "episodes"
MANIFEST_PATH = OTA_DIR / "manifest.json"
ANDROID_JSON = PROJECT_ROOT / "android.json"
STORY_CHECK_PY = PROJECT_ROOT / "story_memory" / "07_tools" / "check.py"

REPO_OWNER = "seven-2077"
REPO_NAME = "seabreeze-windchime"
REPO_BRANCH = "main"

VALID_OPS = {
    "meta",
    "bg",
    "cg",
    "show",
    "hide",
    "bgm",
    "sfx",
    "voice",
    "say",
    "choice",
    "affection",
    "pause",
    "label",
    "goto",
    "ending",
}

ASSET_SUBDIRS = ("bg", "cg", "sprites", "bgm", "sfx", "voice")


def run_story_memory_gate() -> None:
    """Hard gate: run story_memory/07_tools/check.py before packaging any episode."""
    if not STORY_CHECK_PY.is_file():
        raise SystemExit(f"[BLOCKED] 缺少故事记忆一致性门禁脚本：{STORY_CHECK_PY}")
    print("==> [Gate 1/2] Running story_memory/07_tools/check.py ...")
    proc = subprocess.run(
        [sys.executable, str(STORY_CHECK_PY)],
        cwd=str(PROJECT_ROOT),
        check=False,
    )
    if proc.returncode != 0:
        raise SystemExit(
            f"[BLOCKED] story_memory/07_tools/check.py 未通过（exit={proc.returncode}），拒绝打包发布！请先修复上述 FAIL 项。"
        )
    print("==> [Gate 1/2] PASSED (0 FAIL)\n")


def read_apk_version() -> str:
    if ANDROID_JSON.is_file():
        cfg = json.loads(ANDROID_JSON.read_text(encoding="utf-8"))
        return str(cfg.get("version") or "1.0.1")
    return "1.0.1"


def ensure_stable_step_ids(data: dict) -> bool:
    """Ensure every say and choice step has a stable unique 'id' for resilient OTA resume."""
    changed = False
    say_seq = 0
    choice_seq = 0
    used_ids: set[str] = set()

    def _walk(steps: list, prefix: str = "") -> None:
        nonlocal changed, say_seq, choice_seq
        local_say = 0
        for step in steps:
            if not isinstance(step, dict):
                continue
            op = step.get("op")
            if op == "say":
                if not prefix:
                    say_seq += 1
                    candidate = f"s{say_seq:03d}"
                else:
                    local_say += 1
                    candidate = f"{prefix}_s{local_say:02d}"
                cur = str(step.get("id") or "").strip()
                if not cur or cur in used_ids:
                    while candidate in used_ids:
                        candidate += "x"
                    step["id"] = candidate
                    used_ids.add(candidate)
                    changed = True
                else:
                    used_ids.add(cur)
            elif op == "choice":
                choice_seq += 1
                candidate = f"c{choice_seq:03d}"
                cur = str(step.get("id") or "").strip()
                if not cur or cur in used_ids:
                    while candidate in used_ids:
                        candidate += "x"
                    step["id"] = candidate
                    used_ids.add(candidate)
                    changed = True
                else:
                    used_ids.add(cur)
                cid = step["id"]
                for oidx, opt in enumerate(step.get("options") or [], start=1):
                    if isinstance(opt, dict) and opt.get("steps"):
                        _walk(opt["steps"], prefix=f"{cid}_o{oidx}")

    _walk(data.get("script") or [])
    return changed


def validate_episode_json(data: dict, src_path: Path) -> None:
    required = ("id", "season", "episode", "title", "version", "script")
    for k in required:
        if k not in data:
            raise ValueError(f"{src_path.name}: 缺少必填字段 '{k}'")
    if not isinstance(data["script"], list) or not data["script"]:
        raise ValueError(f"{src_path.name}: script 必须是非空数组")
    if data.get("month") is not None:
        m_val = str(data["month"]).strip()
        if not MONTH_RE.fullmatch(m_val):
            raise ValueError(f"{src_path.name}: month 格式非法（应为 YYYY-MM）: {m_val!r}")
    if data.get("story_date") is not None:
        sd_val = str(data["story_date"]).strip()
        if not STORY_DATE_RE.fullmatch(sd_val):
            raise ValueError(f"{src_path.name}: story_date 格式非法（应为如 '9月2日' 或 '09.02'）: {sd_val!r}")
    if data.get("tags") is not None and not isinstance(data["tags"], list):
        raise ValueError(f"{src_path.name}: tags 必须是字符串数组")
    if data.get("recap_lines") is not None:
        if not isinstance(data["recap_lines"], list) or not all(isinstance(x, str) for x in data["recap_lines"]):
            raise ValueError(f"{src_path.name}: recap_lines 必须是字符串数组")

    labels = {
        s.get("name")
        for s in data["script"]
        if isinstance(s, dict) and s.get("op") == "label" and s.get("name")
    }

    def _check_list(steps: list, ctx: str) -> int:
        say_count = 0
        for idx, step in enumerate(steps):
            if not isinstance(step, dict):
                raise ValueError(f"{src_path.name} ({ctx}[{idx}]): 指令必须是对象")
            op = step.get("op")
            if op not in VALID_OPS:
                raise ValueError(f"{src_path.name} ({ctx}[{idx}]): 未知 op '{op}'")
            if op == "say":
                if not str(step.get("text") or "").strip():
                    raise ValueError(f"{src_path.name} ({ctx}[{idx}]): say 缺少 text")
                say_count += 1
            elif op == "goto":
                if step.get("target") not in labels:
                    raise ValueError(f"{src_path.name} ({ctx}[{idx}]): goto 目标 '{step.get('target')}' 未定义")
            elif op == "choice":
                opts = step.get("options")
                if not isinstance(opts, list) or not opts:
                    raise ValueError(f"{src_path.name} ({ctx}[{idx}]): choice 缺少 options")
                for oidx, opt in enumerate(opts):
                    if opt.get("goto") and opt["goto"] not in labels:
                        raise ValueError(f"{src_path.name} ({ctx}[{idx}].options[{oidx}]): goto 目标未定义")
                    if opt.get("steps"):
                        say_count += _check_list(opt["steps"], f"{ctx}[{idx}].options[{oidx}].steps")
        return say_count

    total_says = _check_list(data["script"], "script")
    print(f"    Validated {src_path.name}: {len(data['script'])} top steps, {total_says} dialogue lines")


def write_deterministic_zip(ep_id: str, src_json: Path, out_zip: Path) -> tuple[str, int, int]:
    EPISODES_DIR.mkdir(parents=True, exist_ok=True)
    assets_dir = SOURCE_DIR / f"{ep_id}_assets"
    file_count = 0

    with zipfile.ZipFile(out_zip, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        raw_json = json.dumps(
            json.loads(src_json.read_text(encoding="utf-8")),
            ensure_ascii=False,
            indent=2,
        ).encode("utf-8")
        zi = zipfile.ZipInfo("episode.json", date_time=(2026, 9, 2, 16, 0, 0))
        zi.compress_type = zipfile.ZIP_DEFLATED
        zf.writestr(zi, raw_json)
        file_count += 1

        if assets_dir.is_dir():
            for sub in ASSET_SUBDIRS:
                sub_dir = assets_dir / sub
                if not sub_dir.is_dir():
                    continue
                for fpath in sorted(sub_dir.rglob("*")):
                    if fpath.is_file():
                        arc = fpath.relative_to(assets_dir).as_posix()
                        zi = zipfile.ZipInfo(arc, date_time=(2026, 9, 2, 16, 0, 0))
                        zi.compress_type = zipfile.ZIP_DEFLATED
                        zf.writestr(zi, fpath.read_bytes())
                        file_count += 1

    data_bytes = out_zip.read_bytes()
    sha256 = hashlib.sha256(data_bytes).hexdigest()
    return sha256, len(data_bytes), file_count


def update_manifest(entries_by_id: dict[str, dict]) -> None:
    if MANIFEST_PATH.is_file():
        manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    else:
        manifest = {}

    existing = {e["id"]: e for e in manifest.get("episodes", []) if isinstance(e, dict) and e.get("id")}
    for ep_id, incoming in entries_by_id.items():
        prev = existing.get(ep_id) or {}
        merged = dict(incoming)
        for passthrough_key in ("month", "month_label", "story_date", "tags", "recap_lines"):
            if not merged.get(passthrough_key) and prev.get(passthrough_key) is not None:
                merged[passthrough_key] = prev[passthrough_key]
        existing[ep_id] = merged
    sorted_eps = sorted(
        existing.values(),
        key=lambda e: (int(e.get("season", 0)), int(e.get("episode", 0)), str(e.get("id", ""))),
    )

    apk_ver = read_apk_version()
    default_apk_url = f"https://github.com/{REPO_OWNER}/{REPO_NAME}/releases/download/v{apk_ver}/seabreeze_windchime_v{apk_ver}.apk"
    default_mirrors = [
        f"https://ghfast.top/{default_apk_url}",
        f"https://gh-proxy.com/{default_apk_url}",
    ]
    new_manifest = {
        "schema_version": int(manifest.get("schema_version") or 1),
        "repo": f"{REPO_OWNER}/{REPO_NAME}",
        "latest_apk_version": apk_ver,
        "latest_apk_size_mb": manifest.get("latest_apk_size_mb") if manifest.get("latest_apk_size_mb") is not None else 150.43,
        "latest_apk_sha256": manifest.get("latest_apk_sha256") or "",
        "latest_apk_url": manifest.get("latest_apk_url") or default_apk_url,
        "latest_apk_mirrors": manifest.get("latest_apk_mirrors") or default_mirrors,
        "latest_apk_notes": manifest.get("latest_apk_notes") or "全面屏适配、4档字体可调、纯中文界面、可视化进度更新、自动检查点保护与本体升级支持",
        "updated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "episodes": sorted_eps,
        "voice_packs": manifest.get("voice_packs") if isinstance(manifest.get("voice_packs"), list) else [],
        "asset_packs": manifest.get("asset_packs") if isinstance(manifest.get("asset_packs"), list) else [],
        "month_indexes": manifest.get("month_indexes") if isinstance(manifest.get("month_indexes"), list) else [],
        "ui_hotpatch": manifest.get("ui_hotpatch") if "ui_hotpatch" in manifest else None,
    }
    MANIFEST_PATH.write_text(json.dumps(new_manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def publish_one(ep_id: str) -> dict:
    src_json = SOURCE_DIR / f"{ep_id}.json"
    if not src_json.is_file():
        raise FileNotFoundError(f"找不到剧集源文件：{src_json}")

    data = json.loads(src_json.read_text(encoding="utf-8"))
    if ensure_stable_step_ids(data):
        src_json.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"    Assigned stable step IDs -> {src_json.relative_to(PROJECT_ROOT)}")
    validate_episode_json(data, src_json)

    real_id = str(data["id"]).strip()
    out_zip = EPISODES_DIR / f"{real_id}.zip"
    sha256, size_bytes, file_count = write_deterministic_zip(real_id, src_json, out_zip)

    # 剧集包分发主线固定走 GitHub Release Assets，仅配合支持 Release 加速的镜像，不走 jsDelivr
    tag_slug = f"ota-{real_id.replace('_', '-')}"
    primary_url = f"https://github.com/{REPO_OWNER}/{REPO_NAME}/releases/download/{tag_slug}/{real_id}.zip"
    fallback_urls = [
        f"https://ghfast.top/{primary_url}",
        f"https://gh-proxy.com/{primary_url}",
    ]

    entry = {
        "id": real_id,
        "season": int(data["season"]),
        "episode": int(data["episode"]),
        "code": str(data.get("code") or f"S{data['season']} · EP.{int(data['episode']):02d}"),
        "title": str(data["title"]),
        "subtitle": str(data.get("subtitle") or ""),
        "month": str(data.get("month") or "").strip(),
        "month_label": str(data.get("month_label") or "").strip(),
        "story_date": str(data.get("story_date") or "").strip(),
        "tags": [str(t).strip() for t in (data.get("tags") or []) if str(t).strip()],
        "synopsis": str(data.get("synopsis") or ""),
        "recap_lines": [str(x).strip() for x in (data.get("recap_lines") or []) if str(x).strip()],
        "version": str(data["version"]),
        "release_date": str(data.get("release_date") or time.strftime("%Y-%m-%d")),
        "size_bytes": size_bytes,
        "sha256": sha256,
        "revoked": bool(data.get("revoked", False)),
        "url": primary_url,
        "fallback_urls": fallback_urls,
    }
    # 若源 JSON 未显式填写可选元数据，移除空值以便 update_manifest 自动保留 manifest 既有字段
    for opt_k in ("month", "month_label", "story_date", "tags", "recap_lines"):
        if not entry[opt_k]:
            entry.pop(opt_k, None)
    print(f"    Packaged -> {out_zip.relative_to(PROJECT_ROOT)} ({size_bytes} B, {file_count} files)")
    print(f"    SHA-256  : {sha256}")
    return entry


def main() -> None:
    ap = argparse.ArgumentParser(description="Package Ren'Py OTA episode zip and refresh ota/manifest.json")
    ap.add_argument("episodes", nargs="*", help="Episode IDs matching ota/source/<id>.json (e.g. s2_ep01)")
    ap.add_argument("--all", action="store_true", help="Package all ota/source/*.json files")
    args = ap.parse_args()

    targets = list(args.episodes)
    if args.all:
        targets = sorted(p.stem for p in SOURCE_DIR.glob("*.json"))
    if not targets:
        raise SystemExit("请指定剧集 ID（例如：python tools/publish_episode.py s2_ep01）或传入 --all")

    run_story_memory_gate()

    updated: dict[str, dict] = {}
    for ep_id in targets:
        print(f"\n==> [Gate 2/2] Publishing episode: {ep_id}")
        entry = publish_one(ep_id)
        updated[entry["id"]] = entry

    update_manifest(updated)
    print(f"\n[OK] Updated {MANIFEST_PATH.relative_to(PROJECT_ROOT)} with {len(updated)} episode(s).")


if __name__ == "__main__":
    main()
