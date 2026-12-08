"""One-click OTA episode packager & manifest updater for 《汐见风铃与盛夏微光》.

Usage:
  python tools/publish_episode.py s2_ep01
  python tools/publish_episode.py --all
"""

from __future__ import annotations

import argparse
import hashlib
import json
import time
import zipfile
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
OTA_DIR = PROJECT_ROOT / "ota"
SOURCE_DIR = OTA_DIR / "source"
EPISODES_DIR = OTA_DIR / "episodes"
MANIFEST_PATH = OTA_DIR / "manifest.json"
ANDROID_JSON = PROJECT_ROOT / "android.json"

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


def read_apk_version() -> str:
    if ANDROID_JSON.is_file():
        cfg = json.loads(ANDROID_JSON.read_text(encoding="utf-8"))
        return str(cfg.get("version") or "1.0.1")
    return "1.0.1"


def validate_episode_json(data: dict, src_path: Path) -> None:
    required = ("id", "season", "episode", "title", "version", "script")
    for k in required:
        if k not in data:
            raise ValueError(f"{src_path.name}: 缺少必填字段 '{k}'")
    if not isinstance(data["script"], list) or not data["script"]:
        raise ValueError(f"{src_path.name}: script 必须是非空数组")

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
    existing.update(entries_by_id)
    sorted_eps = sorted(
        existing.values(),
        key=lambda e: (int(e.get("season", 0)), int(e.get("episode", 0)), str(e.get("id", ""))),
    )

    apk_ver = read_apk_version()
    new_manifest = {
        "schema_version": 1,
        "repo": f"{REPO_OWNER}/{REPO_NAME}",
        "latest_apk_version": apk_ver,
        "latest_apk_url": f"https://github.com/{REPO_OWNER}/{REPO_NAME}/releases/latest",
        "latest_apk_notes": "v1.0.1 修复 Android 启动崩溃，升级 4 幕剧场版开屏动画，新增游戏内追更剧场与考研陪伴日签",
        "updated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "episodes": sorted_eps,
    }
    MANIFEST_PATH.write_text(json.dumps(new_manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def publish_one(ep_id: str) -> dict:
    src_json = SOURCE_DIR / f"{ep_id}.json"
    if not src_json.is_file():
        raise FileNotFoundError(f"找不到剧集源文件：{src_json}")

    data = json.loads(src_json.read_text(encoding="utf-8"))
    validate_episode_json(data, src_json)

    real_id = str(data["id"]).strip()
    out_zip = EPISODES_DIR / f"{real_id}.zip"
    sha256, size_bytes, file_count = write_deterministic_zip(real_id, src_json, out_zip)

    tag_slug = f"ota-{real_id.replace('_', '-')}"
    primary_url = f"https://github.com/{REPO_OWNER}/{REPO_NAME}/releases/download/{tag_slug}/{real_id}.zip"
    raw_repo_url = f"https://raw.githubusercontent.com/{REPO_OWNER}/{REPO_NAME}/{REPO_BRANCH}/ota/episodes/{real_id}.zip"
    fallback_urls = [
        raw_repo_url,
        f"https://ghfast.top/{raw_repo_url}",
        f"https://cdn.jsdelivr.net/gh/{REPO_OWNER}/{REPO_NAME}@{REPO_BRANCH}/ota/episodes/{real_id}.zip",
    ]

    entry = {
        "id": real_id,
        "season": int(data["season"]),
        "episode": int(data["episode"]),
        "code": str(data.get("code") or f"S{data['season']} · EP.{int(data['episode']):02d}"),
        "title": str(data["title"]),
        "subtitle": str(data.get("subtitle") or ""),
        "synopsis": str(data.get("synopsis") or ""),
        "version": str(data["version"]),
        "release_date": str(data.get("release_date") or time.strftime("%Y-%m-%d")),
        "size_bytes": size_bytes,
        "sha256": sha256,
        "url": primary_url,
        "fallback_urls": fallback_urls,
    }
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

    updated: dict[str, dict] = {}
    for ep_id in targets:
        print(f"\n==> Publishing episode: {ep_id}")
        entry = publish_one(ep_id)
        updated[entry["id"]] = entry

    update_manifest(updated)
    print(f"\n[OK] Updated {MANIFEST_PATH.relative_to(PROJECT_ROOT)} with {len(updated)} episode(s).")


if __name__ == "__main__":
    main()
