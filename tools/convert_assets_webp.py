"""Convert game/images/{bg,cg,sprites}/*.png to high-quality WebP and verify integrity.

Policy:
  - bg/*.png      -> .webp (quality=90, method=6)
  - cg/*.png      -> .webp (quality=90, method=6)
  - sprites/*.png -> .webp (quality=92, exact=True, method=6, preserving clean RGBA alpha)

After verifying all converted .webp files (dimensions, mode, alpha channel, full pixel decode),
removes the redundant source .png files to slim down the repository and APK.
"""

from __future__ import annotations

import argparse
from pathlib import Path
from PIL import Image

PROJECT_ROOT = Path(r"D:\Work\09-flagship--大型制作项目\seabreeze-windchime--视觉小说")
IMAGES_ROOT = PROJECT_ROOT / "game" / "images"

TARGETS = [
    ("bg", {"quality": 90, "method": 6}, False),
    ("cg", {"quality": 90, "method": 6}, False),
    ("sprites", {"quality": 92, "exact": True, "method": 6}, True),
]


def has_alpha(mode: str) -> bool:
    return mode in ("RGBA", "LA") or "A" in mode


def convert_all(keep_png: bool = False) -> None:
    total_png_bytes = 0
    total_webp_bytes = 0
    converted: list[tuple[Path, Path, int, int]] = []

    for sub, save_kwargs, require_alpha in TARGETS:
        folder = IMAGES_ROOT / sub
        if not folder.is_dir():
            raise SystemExit(f"[FAIL] Missing directory: {folder}")

        png_files = sorted(folder.glob("*.png"))
        if not png_files:
            webp_files = sorted(folder.glob("*.webp"))
            print(f"[SKIP] {sub}: 0 .png files found ({len(webp_files)} .webp already present)")
            continue

        sub_png = 0
        sub_webp = 0
        for png_path in png_files:
            webp_path = png_path.with_suffix(".webp")
            png_size = png_path.stat().st_size

            with Image.open(png_path) as src_im:
                src_im.load()
                orig_size = src_im.size
                orig_mode = src_im.mode

                if require_alpha:
                    if not has_alpha(orig_mode):
                        raise SystemExit(f"[FAIL] Sprite {png_path.name} missing alpha channel (mode={orig_mode})")
                    out_im = src_im.convert("RGBA")
                else:
                    out_im = src_im.convert("RGBA") if has_alpha(orig_mode) else src_im.convert("RGB")

                out_im.save(webp_path, format="WEBP", **save_kwargs)

            # Strict post-write verification
            with Image.open(webp_path) as chk_im:
                chk_im.load()
                if chk_im.size != orig_size:
                    raise SystemExit(
                        f"[FAIL] Size mismatch for {webp_path.name}: {chk_im.size} != {orig_size}"
                    )
                if require_alpha:
                    if not has_alpha(chk_im.mode):
                        raise SystemExit(
                            f"[FAIL] Alpha lost for sprite {webp_path.name}: mode={chk_im.mode}"
                        )
                    # Verify alpha channel is non-degenerate (contains both transparent and opaque pixels)
                    a_min, a_max = chk_im.getchannel("A").getextrema()
                    if a_max == 0:
                        raise SystemExit(f"[FAIL] Sprite {webp_path.name} is completely transparent!")
                    if a_min == 255:
                        print(f"[WARN] Sprite {webp_path.name} has opaque alpha extrema ({a_min}, {a_max})")

            webp_size = webp_path.stat().st_size
            sub_png += png_size
            sub_webp += webp_size
            converted.append((png_path, webp_path, png_size, webp_size))

        total_png_bytes += sub_png
        total_webp_bytes += sub_webp
        ratio = (1.0 - sub_webp / sub_png) * 100.0 if sub_png else 0.0
        print(
            f"[OK] {sub:7s}: {len(png_files):2d} files | "
            f"{sub_png / 1048576:6.2f} MB -> {sub_webp / 1048576:6.2f} MB (-{ratio:.1f}%)"
        )

    if not converted:
        print("No PNG files needed conversion.")
        return

    if not keep_png:
        for png_path, _, _, _ in converted:
            png_path.unlink()
        print(f"[CLEAN] Removed {len(converted)} redundant source .png files.")

    overall_ratio = (1.0 - total_webp_bytes / total_png_bytes) * 100.0 if total_png_bytes else 0.0
    print(
        f"[TOTAL] {len(converted)} files | "
        f"{total_png_bytes / 1048576:.2f} MB -> {total_webp_bytes / 1048576:.2f} MB "
        f"(saved {(total_png_bytes - total_webp_bytes) / 1048576:.2f} MB, -{overall_ratio:.1f}%)"
    )


def main() -> None:
    ap = argparse.ArgumentParser(description="Convert game/images/{bg,cg,sprites}/*.png to verified WebP.")
    ap.add_argument("--keep-png", action="store_true", help="Keep original .png files after conversion.")
    args = ap.parse_args()
    convert_all(keep_png=args.keep_png)


if __name__ == "__main__":
    main()
