#!/usr/bin/env python3
"""一键校验、打包并推送/覆盖替换单集 OTA Release（零外部依赖）。

用法：
  python tools/ship_ep.py s2_ep05           # 转换(若有.vns) -> 门禁 -> 打包 -> 发布/覆盖 Release
  python tools/ship_ep.py s2_ep05 --bump    # 修改旧集：自动 version 次版本号 +1（如 1.0.0 -> 1.1.0）
  python tools/ship_ep.py s2_ep05 --dry-run # 仅本地转换、校验、打包，不推送 GitHub Release
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
except Exception:
    pass

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_RENPY_SDK = Path(r"C:\Users\Seven\.gemini\antigravity\brain\ed72ecd7-1bc2-4409-a103-5dad68cb8250\scratch\renpy_clean\renpy-8.5.3-sdk")


def resolve_intact_renpy_sdk() -> str | None:
    candidates = []
    if os.environ.get("RENPY_SDK"):
        candidates.append(Path(os.environ["RENPY_SDK"]))
    candidates.extend([
        DEFAULT_RENPY_SDK,
        Path(r"D:\Project Software\Renpy_SDK\renpy-8.5.3-sdk"),
    ])
    for c in candidates:
        enc_dir = c / "lib" / "python3.12" / "encodings"
        if (c / "renpy.py").is_file() and (
            not enc_dir.exists() or (enc_dir / "utf_8.pyc").is_file() or (enc_dir / "__init__.py").is_file()
        ):
            return str(c)
    return None


def run(cmd: list[str], *, check: bool = True, env: dict[str, str] | None = None) -> subprocess.CompletedProcess:
    print(f"$ {' '.join(cmd)}")
    return subprocess.run(cmd, cwd=str(ROOT), check=check, env=env)


def find_vns(ep_id: str) -> Path | None:
    scripts_dir = ROOT / "story_memory" / "04_scripts"
    id_pat = re.compile(rf"^\s*@id\s+{re.escape(ep_id)}\s*$", flags=re.M)
    for p in sorted(scripts_dir.rglob("*.vns")):
        if "_inbox" in p.parts:
            continue
        head = p.read_text(encoding="utf-8", errors="replace")[:1200]
        if id_pat.search(head):
            return p
    return None


def bump_minor(ver: str) -> str:
    parts = [int(x) for x in re.findall(r"\d+", ver or "1.0.0")[:3]]
    while len(parts) < 3:
        parts.append(0)
    return f"{parts[0]}.{parts[1] + 1}.0"


def main() -> int:
    ap = argparse.ArgumentParser(description="一键发布或覆盖替换单集 OTA")
    ap.add_argument("ep_id", help="剧集 ID，如 s2_ep05")
    ap.add_argument("--bump", action="store_true", help="次版本号 +1（1.0.0 -> 1.1.0），触发手机端自动更新")
    ap.add_argument("--dry-run", action="store_true", help="仅本地打包校验，不推送 GitHub Release")
    ap.add_argument("--reader", action="store_true", help="准备 1.1 剧情目录，始终只在本地运行")
    ap.add_argument("--extra", action="store_true", help="登记番外，配合 --reader")
    args = ap.parse_args()
    if args.extra and not args.reader:
        ap.error("登记番外需要 --reader")
    if args.reader and args.bump:
        ap.error("新版按内容自动修订，不需要 --bump")

    ep_id = args.ep_id.removesuffix(".json").strip()
    if not re.fullmatch(r"[a-zA-Z0-9_-]{1,100}", ep_id):
        ap.error("无效剧集 ID")
    src_json = ROOT / "ota" / "source" / f"{ep_id}.json"
    vns = find_vns(ep_id)

    if args.reader and args.dry_run:
        print("仅校验现有 JSON，不转换原稿，不写入目录。")
        if not src_json.is_file():
            raise SystemExit("首次校验请先转换原稿生成 JSON")
    elif vns:
        print(f"==> [1/4] 发现剧本 {vns.relative_to(ROOT)}，先转换 JSON...")
        run([sys.executable, "tools/script_to_episode.py", str(vns), "--out", str(src_json)])
    elif not src_json.is_file():
        raise SystemExit(f"[ERROR] 找不到 {src_json}")

    data = json.loads(src_json.read_text(encoding="utf-8"))
    if args.bump:
        old_v, new_v = str(data.get("version") or "1.0.0"), bump_minor(str(data.get("version") or "1.0.0"))
        data["version"] = new_v
        src_json.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        if vns:
            txt = vns.read_text(encoding="utf-8")
            vns.write_text(re.sub(r"^@version\s+.+$", f"@version {new_v}", txt, count=1, flags=re.M), encoding="utf-8")
        print(f"==> [--bump] {ep_id} version: {old_v} -> {new_v}")

    print("==> [2/4] 运行门禁检查 (check.py --strict + test_long_lines.py)...")
    run([sys.executable, "story_memory/07_tools/check.py", "--strict"])
    env = os.environ.copy()
    intact_sdk = resolve_intact_renpy_sdk()
    if intact_sdk:
        env["RENPY_SDK"] = intact_sdk
    run([sys.executable, "tools/test_long_lines.py"], env=env)

    if args.reader:
        cmd = [sys.executable, "tools/publish_episode.py", ep_id, "--reader"]
        if args.extra:
            cmd.append("--extra")
        if args.dry_run:
            cmd.append("--dry-run")
        run(cmd)
        return 0

    print("==> [3/4] 打包 ZIP 并刷新 ota/manifest.json...")
    run([sys.executable, "tools/publish_episode.py", ep_id])

    tag = f"ota-{ep_id.replace('_', '-')}"
    zip_path = ROOT / "ota" / "episodes" / f"{ep_id}.zip"
    if args.dry_run:
        print(f"\n[DRY-RUN OK] 本地打包与门禁全部通过：{zip_path.relative_to(ROOT)}（目标 Release: {tag}）")
        return 0

    print(f"==> [4/4] 推送 GitHub Release ({tag})...")
    exists = subprocess.run(["gh", "release", "view", tag], cwd=str(ROOT), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode == 0
    if exists:
        run(["gh", "release", "upload", tag, str(zip_path), "--clobber"])
    else:
        title = f"{data.get('code', ep_id)} {data.get('title', '')}".strip()
        notes = f"OTA episode {ep_id} v{data.get('version', '1.0.0')}"
        run(["gh", "release", "create", tag, str(zip_path), "--title", title, "--notes", notes])
    print(f"\n[SHIPPED] {ep_id} v{data.get('version')} 已上线 -> Release {tag}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
