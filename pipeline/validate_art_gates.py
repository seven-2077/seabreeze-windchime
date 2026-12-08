#!/usr/bin/env python3
"""Run asset-pipeline gate2d validation across all 57 art assets (20 BG + 24 Sprites + 13 CG)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

from asset_pipeline_mcp import gate2d
from asset_pipeline_mcp.style_bible import StyleBible

PROJECT_ROOT = Path(r"D:\Work\09-flagship--大型制作项目\seabreeze-windchime--视觉小说")


def main() -> int:
    raw = json.loads((PROJECT_ROOT / "STYLE_BIBLE.json").read_text(encoding="utf-8"))
    bible_sprite = StyleBible(path=PROJECT_ROOT / "STYLE_BIBLE.json", raw=raw)

    bg_raw = json.loads(json.dumps(raw))
    bg_raw["visual"]["sprite_spec"] = {"width": 1920, "height": 1080, "require_alpha": False}
    bible_bg = StyleBible(path=PROJECT_ROOT / "STYLE_BIBLE.json", raw=bg_raw)

    bgs = sorted((PROJECT_ROOT / "game/images/bg").glob("*.png"))
    sps = sorted((PROJECT_ROOT / "game/images/sprites").glob("*.png"))
    cgs = sorted((PROJECT_ROOT / "game/images/cg").glob("*.png"))

    report: dict = {"bg": [], "sprites": [], "cg": [], "fails": []}

    for p in bgs:
        r = gate2d.gate_background(p, bible_bg).to_dict()
        entry = {
            "file": p.name,
            "kb": round(p.stat().st_size / 1024, 1),
            "verdict": r["verdict"],
            "fails": [f for f in r["findings"] if f["level"] == "FAIL"],
        }
        report["bg"].append(entry)
        if r["verdict"] != "PASS":
            report["fails"].append({"file": p.name, "kind": "bg", "fails": entry["fails"]})

    for p in sps:
        r = gate2d.gate_sprite(p, bible_sprite).to_dict()
        fringe = next(
            (f["detail"].get("hard_white_ratio") for f in r["findings"] if f["code"] in ("fringe_ok", "white_fringe_suspect", "white_fringe")),
            None,
        )
        fringe_level = next(
            (f["level"] for f in r["findings"] if f["code"] in ("fringe_ok", "white_fringe_suspect", "white_fringe")),
            None,
        )
        crop = next(
            (f["detail"].get("edge_occupancy") for f in r["findings"] if f["code"] in ("crop_ok", "subject_cropped")),
            None,
        )
        entry = {
            "file": p.name,
            "kb": round(p.stat().st_size / 1024, 1),
            "verdict": r["verdict"],
            "hard_white_ratio": fringe,
            "fringe_level": fringe_level,
            "edge_occupancy": crop,
            "fails": [f for f in r["findings"] if f["level"] == "FAIL"],
        }
        report["sprites"].append(entry)
        if r["verdict"] != "PASS":
            report["fails"].append({"file": p.name, "kind": "sprite", "fails": entry["fails"]})

    for p in cgs:
        r = gate2d.gate_background(p, bible_bg).to_dict()
        entry = {
            "file": p.name,
            "kb": round(p.stat().st_size / 1024, 1),
            "verdict": r["verdict"],
            "fails": [f for f in r["findings"] if f["level"] == "FAIL"],
        }
        report["cg"].append(entry)
        if r["verdict"] != "PASS":
            report["fails"].append({"file": p.name, "kind": "cg", "fails": entry["fails"]})

    out_path = PROJECT_ROOT / "pipeline/reports/gate2d_57_assets_report.json"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")

    bg_pass = sum(1 for x in report["bg"] if x["verdict"] == "PASS")
    sp_pass = sum(1 for x in report["sprites"] if x["verdict"] == "PASS")
    cg_pass = sum(1 for x in report["cg"] if x["verdict"] == "PASS")
    total = len(bgs) + len(sps) + len(cgs)
    total_pass = bg_pass + sp_pass + cg_pass

    print(f"BG PASS:     {bg_pass}/{len(bgs)}")
    print(f"SPRITE PASS: {sp_pass}/{len(sps)}")
    print(f"CG PASS:     {cg_pass}/{len(cgs)}")
    print(f"TOTAL PASS:  {total_pass}/{total}")
    print("--- SPRITE FRINGE METRICS ---")
    for x in report["sprites"]:
        print(
            f"  {x['file']:22s} | {x['verdict']:4s} | fringe={x['fringe_level']:4s} "
            f"hard_white={x['hard_white_ratio']:.4f} | {x['kb']:6.1f} KB"
        )
    if report["fails"]:
        print("=== FAILS ===")
        print(json.dumps(report["fails"], ensure_ascii=False, indent=2))
        return 1
    print(f"Report saved to: {out_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
