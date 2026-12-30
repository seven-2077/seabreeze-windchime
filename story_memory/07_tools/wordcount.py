#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
《汐见风铃与盛夏微光》字数统计工具（支持第一部 game/script_*.rpy 与连载 ota/source/*.json）
统计口径：玩家可见中文正文字数（剔除日文侧、JSON/Ren'Py 语法键与空白），同步输出句数、每卷达成率与全年 60 万字进度。
用法:
  python story_memory/07_tools/wordcount.py
  python story_memory/07_tools/wordcount.py --json
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any, Dict, List

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

# 复用同目录 check.py 中的抽取器与零依赖 YAML 解析器
sys.path.insert(0, str(Path(__file__).resolve().parent))
import check as checker  # noqa: E402


VOLUME_TARGET_CHARS = 150_000
ANNUAL_TARGET_CHARS = 600_000
EP_TARGET_CHARS = 5_800
EP_LOW, EP_HIGH = 4_930, 6_670


def count_ja_chars(text: str) -> int:
    if "||" not in text:
        return 0
    ja = text.split("||", 1)[0]
    return len(re.sub(r"\s+", "", ja))


def main() -> int:
    parser = argparse.ArgumentParser(description="按卷/按集统计玩家可见中文字数与句数")
    parser.add_argument("--json", action="store_true", help="以 JSON 格式输出统计结果")
    args = parser.parse_args()

    script_dir = Path(__file__).resolve().parent
    memory_root = script_dir.parent
    project_root = memory_root.parent
    timeline_path = memory_root / "02_state" / "timeline.yaml"
    game_dir = project_root / "game"
    ota_dir = project_root / "ota" / "source"

    timeline: Dict[str, Any] = {}
    if timeline_path.exists():
        loaded, _ = checker.load_yaml(timeline_path)
        if isinstance(loaded, dict):
            timeline = loaded

    ep_meta_index: Dict[str, Dict[str, Any]] = {}
    for item in timeline.get("published_episodes", []) or []:
        if isinstance(item, dict) and item.get("id"):
            ep_meta_index[str(item["id"])] = item

    # 1. 统计 S1 第一部 Ren'Py 脚本
    s1_rows: List[Dict[str, Any]] = []
    for rf in sorted(game_dir.glob("script_*.rpy")) if game_dir.exists() else []:
        dlgs, chs = checker.extract_from_rpy(rf)
        zh_chars = sum(checker.count_visible_zh_chars(d["text"]) for d in dlgs)
        ja_chars = sum(count_ja_chars(d["text"]) for d in dlgs)
        choice_zh = sum(checker.count_visible_zh_chars(c["label"]) for c in chs)
        s1_rows.append(
            {
                "file": rf.name,
                "lines": len(dlgs),
                "choices": len(chs),
                "zh_chars": zh_chars + choice_zh,
                "ja_chars": ja_chars,
            }
        )

    # 2. 统计 S2+ 连载 OTA JSON（按卷汇总）
    ota_rows: List[Dict[str, Any]] = []
    by_volume: Dict[int, Dict[str, int]] = {1: {"eps": 0, "lines": 0, "zh_chars": 0}, 2: {"eps": 0, "lines": 0, "zh_chars": 0}, 3: {"eps": 0, "lines": 0, "zh_chars": 0}, 4: {"eps": 0, "lines": 0, "zh_chars": 0}}
    for of in sorted(ota_dir.glob("*.json")) if ota_dir.exists() else []:
        meta, dlgs, chs = checker.extract_from_ota_json(of)
        ep_id = str(meta.get("id", of.stem))
        tmeta = ep_meta_index.get(ep_id, {})
        vol = int(tmeta.get("volume", 1))
        pack_type = str(tmeta.get("pack_type") or meta.get("pack_type") or "formal")
        zh_chars = sum(checker.count_visible_zh_chars(d["text"]) for d in dlgs)
        choice_zh = sum(checker.count_visible_zh_chars(c["label"]) for c in chs)
        total_zh = zh_chars + choice_zh
        ja_chars = sum(count_ja_chars(d["text"]) for d in dlgs)

        if pack_type in ("pilot_short", "test_short"):
            status = f"试点短包 ({pack_type})"
        elif pack_type == "expanded_long" and 10_500 <= total_zh <= 14_000:
            status = "达标 (加长特辑)"
        elif EP_LOW <= total_zh <= EP_HIGH:
            status = "达标 (5,800±15%)"
        elif total_zh < EP_LOW:
            status = f"偏短 (<{EP_LOW})"
        else:
            status = f"偏长 (>{EP_HIGH})"

        ota_rows.append(
            {
                "id": ep_id,
                "volume": vol,
                "code": str(meta.get("code", ep_id)),
                "title": str(meta.get("title", "")),
                "file": of.name,
                "pack_type": pack_type,
                "lines": len(dlgs),
                "choices": len(chs),
                "zh_chars": total_zh,
                "ja_chars": ja_chars,
                "status": status,
            }
        )
        by_volume.setdefault(vol, {"eps": 0, "lines": 0, "zh_chars": 0})
        by_volume[vol]["eps"] += 1
        by_volume[vol]["lines"] += len(dlgs)
        by_volume[vol]["zh_chars"] += total_zh

    s1_total_lines = sum(r["lines"] for r in s1_rows)
    s1_total_zh = sum(r["zh_chars"] for r in s1_rows)
    ota_total_lines = sum(r["lines"] for r in ota_rows)
    ota_total_zh = sum(r["zh_chars"] for r in ota_rows)

    summary = {
        "s1_renpy": {"files": s1_rows, "total_lines": s1_total_lines, "total_zh_chars": s1_total_zh},
        "serialized_ota": {
            "episodes": ota_rows,
            "by_volume": by_volume,
            "total_lines": ota_total_lines,
            "total_zh_chars": ota_total_zh,
            "annual_target_zh_chars": ANNUAL_TARGET_CHARS,
            "annual_progress_pct": round(ota_total_zh / ANNUAL_TARGET_CHARS * 100, 2),
        },
        "grand_total_zh_chars": s1_total_zh + ota_total_zh,
    }

    if args.json:
        print(json.dumps(summary, ensure_ascii=False, indent=2))
        return 0

    print("=" * 78)
    print("  《汐见风铃与盛夏微光》玩家可见字数统计报告（.rpy + OTA JSON）")
    print("=" * 78)

    print("\n【一、第一部正篇（game/script_*.rpy）】")
    print(f"  {'脚本文件名':<28} {'句数':>6} {'选项':>5} {'可见中文字数':>12} {'日文字数':>10}")
    print("  " + "-" * 67)
    for r in s1_rows:
        print(f"  {r['file']:<28} {r['lines']:>6} {r['choices']:>5} {r['zh_chars']:>12,} {r['ja_chars']:>10,}")
    print("  " + "-" * 67)
    print(f"  {'第一部合计':<26} {s1_total_lines:>6} {sum(r['choices'] for r in s1_rows):>5} {s1_total_zh:>12,} {sum(r['ja_chars'] for r in s1_rows):>10,}")

    print("\n【二、一年长线连载（ota/source/*.json · 正式单集目标 ~5,800 字）】")
    print(f"  {'集号':<10} {'卷':>3} {'标题':<18} {'句数':>5} {'可见中文字':>10}  {'区间判定'}")
    print("  " + "-" * 72)
    for r in ota_rows:
        title_short = r["title"][:16]
        print(f"  {r['code']:<10} V{r['volume']:<2} {title_short:<16} {r['lines']:>5} {r['zh_chars']:>10,}  {r['status']}")
    print("  " + "-" * 72)
    print(f"  {'连载累计':<28} {ota_total_lines:>5} {ota_total_zh:>10,}  （全年目标 {ANNUAL_TARGET_CHARS:,} 字 · {summary['serialized_ota']['annual_progress_pct']:.2f}%）")

    print("\n【三、四卷年度进度看板（每卷目标 150,000 字 / 26 集）】")
    for vol in (1, 2, 3, 4):
        v = by_volume[vol]
        pct = v["zh_chars"] / VOLUME_TARGET_CHARS * 100
        print(f"  Vol.{vol} : 已发 {v['eps']:>2}/26 集 ｜ {v['lines']:>5} 句 ｜ {v['zh_chars']:>8,} / {VOLUME_TARGET_CHARS:,} 字 ({pct:5.2f}%)")

    print("\n" + "=" * 78)
    print(f"  全项目玩家可见中文字数总计：{s1_total_zh + ota_total_zh:,} 字（S1 {s1_total_zh:,} + 连载 {ota_total_zh:,}）")
    print("=" * 78)
    return 0


if __name__ == "__main__":
    sys.exit(main())
