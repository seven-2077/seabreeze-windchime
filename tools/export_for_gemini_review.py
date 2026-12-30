"""将剧集 JSON / VNS 导出为适合直接喂给 Gemini 客户端审稿的干净可读 Markdown 文本。

用法：
  python tools/export_for_gemini_review.py          # 导出全部已有 S2 剧集
  python tools/export_for_gemini_review.py s2_ep05  # 导出指定剧集
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
except Exception:
    pass

ROOT = Path(__file__).resolve().parent.parent
SOURCE_DIR = ROOT / "ota" / "source"
EXPORT_DIR = ROOT / "gemini_review_exports"
DONE_DIR = EXPORT_DIR / "已改完定稿"

SPEAKER_NAMES = {
    "haruma": "夏川晴真",
    "hina": "日向阳菜",
    "shiori": "白露栞",
    "honoka": "浅羽穗花",
    "rion": "星野凛音",
    "takumi": "藤堂拓海",
    "kotoha": "橘琴叶",
    "sosuke": "海原宗介",
    "ramune": "波子（白猫）",
    "saku": "雾岛朔",
    "saku_unknown": "青年",
    "nagisa": "神崎凪纱",
    "misaki": "日向美咲",
    "ayano": "望月绫乃",
    "mei": "黑川芽衣",
    "yuzuki": "朝仓柚希",
    "iroha": "白川彩叶",
    "reina": "相泽玲奈",
    "ren": "黑木莲",
    "sumiko": "朝雾澄子",
    "aoi": "水濑葵",
    "suzuran": "风见铃兰",
    "mashiro": "月岛真白",
    "yui": "樱庭结衣",
    "track_junior": "田径部学妹",
    "track_boy": "田径部男生",
    "photo_boy": "摄影部男生",
    "art_girl": "美术部女生",
    "cafe_staff": "咖啡店店员",
    "vendor": "商店街摊主",
    "lit_boy": "文学社男生",
    "music_girl": "吹奏乐部女生",
    "office_clerk": "窗口职员",
    "teacher_staff": "教务处老师",
    "classmate_a": "邻座男生",
    "classmate_b": "隔壁班女生",
    "c_boy": "C班排球男生",
    "neighbor_girl_a": "隔壁班女生甲",
    "neighbor_girl_b": "隔壁班女生乙",
    "referee": "体育老师裁判",
    "narrator": "旁白",
    "": "旁白",
    None: "旁白",
}


def split_bilingual(raw: str) -> tuple[str, str]:
    s = (raw or "").strip()
    if "||" in s:
        ja, zh = s.split("||", 1)
        return ja.strip(), zh.strip()
    return "", s


def _format_affection_item(who_raw: str | None, delta: int | str) -> str:
    who = SPEAKER_NAMES.get(who_raw, str(who_raw or ""))
    return f"{who} `+{delta}`"


def format_steps(steps: list[dict], indent: str = "") -> list[str]:
    lines: list[str] = []
    pending_affs: list[str] = []

    def flush_affs() -> None:
        if pending_affs:
            lines.append(f"{indent}【好感变化】" + "、".join(pending_affs))
            pending_affs.clear()

    for st in steps:
        op = st.get("op")
        if op == "affection":
            pending_affs.append(_format_affection_item(st.get("who"), st.get("delta", 1)))
            continue
        if op in ("meta", "bg", "bgm", "show", "say", "choice"):
            flush_affs()
        if op == "meta":
            lines.append(
                f"\n{indent}> **时间/地点/天气**：{st.get('date', '')} · {st.get('location', '')}（{st.get('weather', '')}）"
            )
        elif op == "bg":
            lines.append(f"\n{indent}---")
            lines.append(f"{indent}【场景切换】`{st.get('name', '')}`")
        elif op == "bgm":
            lines.append(f"{indent}【BGM】`{st.get('name', '')}`")
        elif op == "show":
            who = SPEAKER_NAMES.get(st.get("who"), st.get("who", ""))
            lines.append(f"{indent}【立绘】{who}（`{st.get('expr', '')}` / `{st.get('pos', 'center')}`）")
        elif op == "say":
            who_raw = st.get("who")
            who = SPEAKER_NAMES.get(who_raw, str(who_raw or "旁白"))
            sid = st.get("id", "")
            ja = (st.get("ja") or "").strip()
            zh = (st.get("zh") or "").strip()
            if not zh and st.get("text"):
                ja2, zh2 = split_bilingual(st.get("text"))
                ja = ja or ja2
                zh = zh2
            if who == "旁白":
                lines.append(f"{indent}- `[{sid}]` （旁白）{zh}")
            else:
                lines.append(f"{indent}- `[{sid}]` **{who}**：{zh}")
            if ja:
                lines.append(f"{indent}  > JP: {ja}")
        elif op == "choice":
            cid = st.get("id", "")
            lines.append(f"\n{indent}### 【分支选择 `{cid}`】")
            for idx, opt in enumerate(st.get("options") or [], 1):
                ja_lbl, zh_lbl = split_bilingual(opt.get("label") or "")
                zh_lbl = opt.get("zh") or zh_lbl
                ja_lbl = opt.get("ja") or ja_lbl
                lines.append(f"{indent}#### 选项 {idx}：{zh_lbl}" + (f"（{ja_lbl}）" if ja_lbl else ""))
                opt_indent = indent + "  "
                opt_lines = format_steps(opt.get("steps") or [], indent=opt_indent)
                aff = opt.get("affection")
                if isinstance(aff, list) and len(aff) >= 2:
                    primary = _format_affection_item(aff[0], aff[1])
                    aff_prefix = f"{opt_indent}【好感变化】"
                    if opt_lines and opt_lines[-1].startswith(aff_prefix):
                        trailing = opt_lines.pop()[len(aff_prefix):]
                        opt_lines.append(f"{aff_prefix}{primary}、{trailing}")
                    else:
                        opt_lines.append(f"{aff_prefix}{primary}")
                lines.extend(opt_lines)
            lines.append(f"{indent}（分支汇回主线）\n")
    flush_affs()
    return lines


def export_one(json_path: Path, done: bool = False) -> Path:
    data = json.loads(json_path.read_text(encoding="utf-8"))
    ep_id = data.get("id") or json_path.stem
    code = data.get("code") or ep_id.upper()
    title = data.get("title") or ""
    story_date = data.get("story_date") or ""
    month_label = data.get("month_label") or ""
    synopsis = data.get("synopsis") or ""

    out_lines = [
        f"# {code}《{title}》— Gemini 审稿用可读剧本",
        "",
        f"- **剧集 ID**：`{ep_id}`",
        f"- **故事内日期**：{story_date}（{month_label}）",
        f"- **剧情简介**：{synopsis}",
        "",
        "## 正文文本（含场景、表情与双语台词）",
    ]
    out_lines.extend(format_steps(data.get("script") or data.get("steps") or []))

    target_dir = DONE_DIR if done else EXPORT_DIR
    target_dir.mkdir(parents=True, exist_ok=True)
    out_path = target_dir / f"{ep_id}_可读剧本.md"
    out_path.write_text("\n".join(out_lines) + "\n", encoding="utf-8")
    if done:
        pending_file = EXPORT_DIR / f"{ep_id}_可读剧本.md"
        if pending_file.exists():
            pending_file.unlink()
    return out_path


def _ep_sort_key(p: Path) -> tuple[int, int, str]:
    stem = p.stem.lower()
    m_s = re.match(r"^s2_ep0*(\d+)$", stem)
    if m_s:
        return (1, int(m_s.group(1)), stem)
    m_w = re.match(r"^w0*(\d+)_ep0*(\d+)$", stem)
    if m_w:
        return (int(m_w.group(1)), int(m_w.group(2)), stem)
    return (999, 999, stem)


def main() -> int:
    raw_args = sys.argv[1:]
    done = "--done" in raw_args
    targets = [a for a in raw_args if a != "--done"]
    if targets:
        paths = [SOURCE_DIR / f"{t.removesuffix('.json')}.json" for t in targets]
    else:
        paths = sorted(SOURCE_DIR.glob("*.json"), key=_ep_sort_key)
    for p in paths:
        if not p.exists():
            print(f"[SKIP] 不存在: {p}")
            continue
        out = export_one(p, done=done)
        print(f"[OK] {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
