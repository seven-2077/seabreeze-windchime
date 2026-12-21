#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""One-click Layer-2 UI/code hotpatch packager & manifest updater for 《汐见风铃与盛夏微光》.

Usage:
  python tools/publish_hotpatch.py --version 1.0.4 --notes "优化手账按月筛选与设置页" game/screens.rpyc game/ota_updater.rpyc game/gui/*.png
  python tools/publish_hotpatch.py --version 1.0.4 --dry-run game/screens.rpyc
  python tools/publish_hotpatch.py --clear
"""

from __future__ import annotations

import argparse
import glob
import hashlib
import json
import re
import sys
import time
import zipfile
from pathlib import Path
from typing import List, Tuple

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

PROJECT_ROOT = Path(__file__).resolve().parent.parent
GAME_DIR = (PROJECT_ROOT / "game").resolve()
OTA_DIR = PROJECT_ROOT / "ota"
HOTPATCHES_DIR = OTA_DIR / "hotpatches"
MANIFEST_PATH = OTA_DIR / "manifest.json"

REPO_OWNER = "seven-2077"
REPO_NAME = "seabreeze-windchime"

VERSION_RE = re.compile(r"^[0-9]+(?:\.[0-9]+){1,3}(?:[-+][0-9A-Za-z.-]+)?$")
FORBIDDEN_TOP_DIRS = {"saves", "cache", "_hotpatch"}


def resolve_target_files(patterns: List[str]) -> List[Tuple[Path, str]]:
    """Expand globs/paths and validate every file sits safely inside game/."""
    collected: dict[str, Path] = {}
    for raw in patterns:
        raw_path = Path(raw)
        if raw_path.is_absolute():
            matches = [Path(p) for p in glob.glob(str(raw_path), recursive=True)]
        else:
            matches = [Path(p) for p in glob.glob(str(PROJECT_ROOT / raw), recursive=True)]
            if not matches:
                # 也允许直接传相对于 game/ 的路径，例如 screens.rpyc 或 gui/*.png
                matches = [Path(p) for p in glob.glob(str(GAME_DIR / raw), recursive=True)]

        if not matches:
            raise FileNotFoundError(f"未匹配到任何文件：{raw}")

        for m in matches:
            resolved = m.resolve()
            if not resolved.is_file():
                continue
            try:
                rel = resolved.relative_to(GAME_DIR)
            except ValueError as exc:
                raise ValueError(f"热补丁仅允许打包 game/ 目录内的文件，拒绝越界文件：{resolved}") from exc

            if rel.parts and rel.parts[0] in FORBIDDEN_TOP_DIRS:
                raise ValueError(f"禁止将运行态/缓存目录打入热补丁：game/{rel.as_posix()}")

            arc_name = rel.as_posix()
            collected[arc_name] = resolved

    if not collected:
        raise ValueError("未收集到任何可打包的文件。")
    return [(collected[k], k) for k in sorted(collected.keys())]


def build_deterministic_hotpatch_zip(files: List[Tuple[Path, str]], out_zip: Path) -> Tuple[str, int]:
    out_zip.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out_zip, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        for src_path, arc_name in files:
            zi = zipfile.ZipInfo(arc_name, date_time=(2026, 9, 2, 16, 0, 0))
            zi.compress_type = zipfile.ZIP_DEFLATED
            zf.writestr(zi, src_path.read_bytes())

    raw_bytes = out_zip.read_bytes()
    sha256 = hashlib.sha256(raw_bytes).hexdigest()
    return sha256, len(raw_bytes)


def update_manifest_hotpatch(hp_obj: dict | None) -> None:
    if not MANIFEST_PATH.is_file():
        raise FileNotFoundError(f"找不到清单文件：{MANIFEST_PATH}")
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    manifest["ui_hotpatch"] = hp_obj
    manifest["updated_at"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    MANIFEST_PATH.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(
        description="打包第 2 层 UI/代码热补丁（ota/hotpatches/ui_patch_{version}.zip）并写入 ota/manifest.json"
    )
    parser.add_argument("--version", help="热补丁版本号（须高于当前 APK 版本以便客户端识别，例如 1.0.4）")
    parser.add_argument("--notes", default="界面与交互体验热更新优化", help="更新说明文案")
    parser.add_argument("--tag", default="", help="自定义 GitHub Release Tag（默认 ui-patch-v{version}）")
    parser.add_argument("--dry-run", action="store_true", help="仅校验文件清单并预演，不落盘 zip 也不修改 manifest.json")
    parser.add_argument("--clear", action="store_true", help="将 ota/manifest.json 中的 ui_hotpatch 重置为 null")
    parser.add_argument("files", nargs="*", help="要打包的 game/ 内文件或通配符（如 game/screens.rpyc game/gui/*.png）")
    args = parser.parse_args()

    if args.clear:
        if args.dry_run:
            print("[DRY-RUN] 将把 ota/manifest.json 中的 ui_hotpatch 重置为 null。")
            return 0
        update_manifest_hotpatch(None)
        print(f"[OK] 已将 {MANIFEST_PATH.relative_to(PROJECT_ROOT)} 的 ui_hotpatch 重置为 null。")
        return 0

    if not args.version:
        raise SystemExit("请通过 --version 指定热补丁版本号（例如：--version 1.0.4），或使用 --clear 重置。")
    version = str(args.version).strip()
    if not VERSION_RE.fullmatch(version):
        raise SystemExit(f"热补丁版本号格式非法：{version!r}（示例：1.0.4 或 1.0.4-p1）")
    if not args.files:
        raise SystemExit("请至少指定一个 game/ 目录下的文件或通配符（例如：game/screens.rpyc game/gui/*.png）。")

    resolved_files = resolve_target_files(args.files)
    zip_name = f"ui_patch_{version}.zip"
    out_zip = HOTPATCHES_DIR / zip_name
    release_tag = args.tag.strip() or f"ui-patch-v{version}"
    primary_url = f"https://github.com/{REPO_OWNER}/{REPO_NAME}/releases/download/{release_tag}/{zip_name}"
    mirrors = [
        f"https://gcore.jsdelivr.net/gh/{REPO_OWNER}/{REPO_NAME}@ota-cdn/hotpatches/{zip_name}",
        f"https://fastly.jsdelivr.net/gh/{REPO_OWNER}/{REPO_NAME}@ota-cdn/hotpatches/{zip_name}",
        f"https://gh-proxy.org/{primary_url}",
        f"https://v6.gh-proxy.com/{primary_url}",
    ]

    print(f"==> Layer-2 UI Hotpatch v{version} ({len(resolved_files)} files)")
    for _, arc_name in resolved_files:
        print(f"    + {arc_name}")

    if args.dry_run:
        print(f"[DRY-RUN] 目标压缩包：{out_zip.relative_to(PROJECT_ROOT)}")
        print(f"[DRY-RUN] 主下载链接：{primary_url}")
        return 0

    sha256, size_bytes = build_deterministic_hotpatch_zip(resolved_files, out_zip)
    hp_obj = {
        "version": version,
        "notes": str(args.notes).strip(),
        "size_bytes": size_bytes,
        "sha256": sha256,
        "url": primary_url,
        "mirrors": mirrors,
        "files": [arc for _, arc in resolved_files],
        "updated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    }
    update_manifest_hotpatch(hp_obj)

    print(f"[OK] Packaged -> {out_zip.relative_to(PROJECT_ROOT)} ({size_bytes:,} B)")
    print(f"[OK] SHA-256  : {sha256}")
    print(f"[OK] Updated  -> {MANIFEST_PATH.relative_to(PROJECT_ROOT)} (ui_hotpatch = v{version})")
    print(f"\n下一步：将 {out_zip.relative_to(PROJECT_ROOT)} 上传至 GitHub Release Tag `{release_tag}` 即可 2 秒推送生效。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
