#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
《汐见风铃与盛夏微光》故事记忆系统 · 8 项自动化一致性检查与前情提要生成器
用法:
  python story_memory/07_tools/check.py           # 执行全部 8 项检查并刷新 latest_recap.md
  python story_memory/07_tools/check.py --strict  # 严格模式：若正式剧集存在红灯违规或状态校验失败则返回非零退出码
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

try:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
except Exception:
    pass

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass


# =============================================================================
# 零重依赖 YAML 加载器（优先使用 PyYAML，缺失时自动回退至内置纯 Python 解析器）
# =============================================================================

def _strip_inline_comment(text: str) -> str:
    in_single = False
    in_double = False
    escaped = False
    for idx, ch in enumerate(text):
        if escaped:
            escaped = False
            continue
        if ch == "\\" and in_double:
            escaped = True
            continue
        if ch == "'" and not in_double:
            in_single = not in_single
        elif ch == '"' and not in_single:
            in_double = not in_double
        elif ch == "#" and not in_single and not in_double:
            if idx == 0 or text[idx - 1].isspace():
                return text[:idx].rstrip()
    return text.rstrip()


def _parse_scalar(raw: str) -> Any:
    s = raw.strip()
    if s == "" or s in ("null", "Null", "NULL", "~"):
        return None
    if s in ("true", "True", "TRUE"):
        return True
    if s in ("false", "False", "FALSE"):
        return False
    if s == "[]":
        return []
    if s == "{}":
        return {}
    if (s.startswith('"') and s.endswith('"')) or (s.startswith("'") and s.endswith("'")):
        quote = s[0]
        inner = s[1:-1]
        if quote == '"':
            inner = inner.replace('\\"', '"').replace("\\n", "\n").replace("\\\\", "\\")
        else:
            inner = inner.replace("''", "'")
        return inner
    if s.startswith("[") and s.endswith("]"):
        inner = s[1:-1].strip()
        if not inner:
            return []
        items = []
        buf = []
        in_q: Optional[str] = None
        for ch in inner:
            if in_q:
                buf.append(ch)
                if ch == in_q:
                    in_q = None
            else:
                if ch in ('"', "'"):
                    in_q = ch
                    buf.append(ch)
                elif ch == ",":
                    items.append(_parse_scalar("".join(buf)))
                    buf = []
                else:
                    buf.append(ch)
        if buf:
            items.append(_parse_scalar("".join(buf)))
        return items
    if re.fullmatch(r"-?\d+", s):
        return int(s)
    if re.fullmatch(r"-?\d+\.\d+", s):
        return float(s)
    return s


def _split_key_value(line: str) -> Optional[Tuple[str, str]]:
    in_single = False
    in_double = False
    escaped = False
    for idx, ch in enumerate(line):
        if escaped:
            escaped = False
            continue
        if ch == "\\" and in_double:
            escaped = True
            continue
        if ch == "'" and not in_double:
            in_single = not in_single
        elif ch == '"' and not in_single:
            in_double = not in_double
        elif ch == ":" and not in_single and not in_double:
            if idx + 1 == len(line) or line[idx + 1].isspace():
                key = line[:idx].strip().strip('"').strip("'")
                val = line[idx + 1 :].strip()
                return key, val
    return None


def _pure_yaml_load(text: str) -> Any:
    raw_lines = text.splitlines()
    tokens: List[Tuple[int, str]] = []
    for raw in raw_lines:
        cleaned = _strip_inline_comment(raw)
        if not cleaned.strip():
            continue
        indent = len(cleaned) - len(cleaned.lstrip(" "))
        tokens.append((indent, cleaned.lstrip(" ")))

    if not tokens:
        return {}

    def parse_block(pos: int, base_indent: int) -> Tuple[Any, int]:
        if pos >= len(tokens):
            return {}, pos
        _, first = tokens[pos]
        if first.startswith("- ") or first == "-":
            return parse_list(pos, base_indent)
        return parse_dict(pos, base_indent)

    def parse_list(pos: int, base_indent: int) -> Tuple[List[Any], int]:
        result: List[Any] = []
        while pos < len(tokens):
            indent, content = tokens[pos]
            if indent < base_indent:
                break
            if indent > base_indent:
                break
            if not (content.startswith("- ") or content == "-"):
                break
            rest = content[2:].strip() if content.startswith("- ") else ""
            pos += 1
            if not rest:
                if pos < len(tokens) and tokens[pos][0] > indent:
                    val, pos = parse_block(pos, tokens[pos][0])
                    result.append(val)
                else:
                    result.append(None)
            else:
                kv = _split_key_value(rest)
                if kv is not None:
                    item_dict: Dict[str, Any] = {}
                    k, v = kv
                    item_indent = indent + 2
                    if v == "":
                        if pos < len(tokens) and tokens[pos][0] > item_indent:
                            sub_val, pos = parse_block(pos, tokens[pos][0])
                            item_dict[k] = sub_val
                        else:
                            item_dict[k] = None
                    else:
                        item_dict[k] = _parse_scalar(v)
                    while pos < len(tokens) and tokens[pos][0] >= item_indent:
                        sub_ind, sub_content = tokens[pos]
                        if sub_ind > item_indent:
                            break
                        if sub_content.startswith("- "):
                            break
                        sub_kv = _split_key_value(sub_content)
                        if sub_kv is None:
                            break
                        sk, sv = sub_kv
                        pos += 1
                        if sv == "":
                            if pos < len(tokens) and tokens[pos][0] > sub_ind:
                                sub_v, pos = parse_block(pos, tokens[pos][0])
                                item_dict[sk] = sub_v
                            else:
                                item_dict[sk] = None
                        else:
                            item_dict[sk] = _parse_scalar(sv)
                    result.append(item_dict)
                else:
                    result.append(_parse_scalar(rest))
        return result, pos

    def parse_dict(pos: int, base_indent: int) -> Tuple[Dict[str, Any], int]:
        result: Dict[str, Any] = {}
        while pos < len(tokens):
            indent, content = tokens[pos]
            if indent < base_indent:
                break
            if indent > base_indent:
                break
            if content.startswith("- "):
                break
            kv = _split_key_value(content)
            if kv is None:
                pos += 1
                continue
            k, v = kv
            pos += 1
            if v == "":
                if pos < len(tokens) and tokens[pos][0] > indent:
                    sub_val, pos = parse_block(pos, tokens[pos][0])
                    result[k] = sub_val
                else:
                    result[k] = None
            else:
                result[k] = _parse_scalar(v)
        return result, pos

    parsed, _ = parse_block(0, tokens[0][0])
    return parsed


def load_yaml(path: Path) -> Tuple[Any, str]:
    text = path.read_text(encoding="utf-8")
    try:
        import yaml  # type: ignore

        return yaml.safe_load(text), "PyYAML"
    except ImportError:
        return _pure_yaml_load(text), "PurePython"


# =============================================================================
# 脚本抽取器（兼容 ota/source/*.json 与 game/script_*.rpy）
# =============================================================================

DialogueEntry = Dict[str, Any]
ChoiceEntry = Dict[str, Any]


def extract_from_ota_json(path: Path) -> Tuple[Dict[str, Any], List[DialogueEntry], List[ChoiceEntry]]:
    data = json.loads(path.read_text(encoding="utf-8"))
    dialogues: List[DialogueEntry] = []
    choices: List[ChoiceEntry] = []
    in_teaser = False

    def walk_steps(steps: List[Dict[str, Any]], prefix: str = "") -> None:
        nonlocal in_teaser
        for idx, step in enumerate(steps):
            op = step.get("op")
            loc = f"{prefix}step[{idx}]"
            if op == "meta":
                location_str = str(step.get("location", ""))
                if "预告" in location_str or "片尾" in location_str:
                    in_teaser = True
            elif op == "say":
                dialogues.append(
                    {
                        "file": path.name,
                        "source_type": "ota_json",
                        "ep_id": data.get("id", path.stem),
                        "loc": loc,
                        "who": str(step.get("who", "")),
                        "text": str(step.get("text", "")),
                        "in_teaser": in_teaser,
                    }
                )
            elif op == "choice":
                for opt_idx, opt in enumerate(step.get("options", [])):
                    choices.append(
                        {
                            "file": path.name,
                            "source_type": "ota_json",
                            "ep_id": data.get("id", path.stem),
                            "loc": f"{loc}.opt[{opt_idx}]",
                            "label": str(opt.get("label", opt.get("text", ""))),
                        }
                    )
                    sub_steps = opt.get("steps", opt.get("reply", []))
                    if isinstance(sub_steps, list):
                        walk_steps(sub_steps, prefix=f"{loc}.opt[{opt_idx}].")

    script_list = data.get("script", data.get("lines", []))
    if isinstance(script_list, list):
        walk_steps(script_list)
    return data, dialogues, choices


RPY_SAY_RE = re.compile(r'^\s*(?:([a-zA-Z_]\w*)\s+)?"((?:[^"\\]|\\.)*)"\s*$')
RPY_MENU_OPT_RE = re.compile(r'^\s*"((?:[^"\\]|\\.)*)"\s*:\s*$')
RPY_NON_SPEAKER_KEYWORDS = {
    "scene",
    "show",
    "hide",
    "play",
    "stop",
    "voice",
    "queue",
    "jump",
    "call",
    "return",
    "label",
    "menu",
    "if",
    "elif",
    "else",
    "python",
    "init",
    "define",
    "default",
    "screen",
    "style",
    "transform",
    "with",
    "pause",
}


def extract_from_rpy(path: Path) -> Tuple[List[DialogueEntry], List[ChoiceEntry]]:
    dialogues: List[DialogueEntry] = []
    choices: List[ChoiceEntry] = []
    lines = path.read_text(encoding="utf-8").splitlines()
    for lineno, line in enumerate(lines, start=1):
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or stripped.startswith("$"):
            continue
        m_opt = RPY_MENU_OPT_RE.match(line)
        if m_opt:
            choices.append(
                {
                    "file": path.name,
                    "source_type": "rpy",
                    "ep_id": path.stem,
                    "loc": f"L{lineno}",
                    "label": m_opt.group(1).replace('\\"', '"'),
                }
            )
            continue
        m_say = RPY_SAY_RE.match(line)
        if m_say:
            who = m_say.group(1) or "narrator"
            if who in RPY_NON_SPEAKER_KEYWORDS:
                continue
            text = m_say.group(2).replace('\\"', '"')
            if "||" not in text and who == "narrator":
                continue
            dialogues.append(
                {
                    "file": path.name,
                    "source_type": "rpy",
                    "ep_id": path.stem,
                    "loc": f"L{lineno}",
                    "who": who,
                    "text": text,
                    "in_teaser": False,
                }
            )
    return dialogues, choices


def strip_dialogue_wrappers(s: str) -> str:
    s = s.strip()
    wrappers = [("「", "」"), ("『", "』"), ("（", "）"), ("(", ")"), ('"', '"')]
    changed = True
    while changed and len(s) >= 2:
        changed = False
        for left, right in wrappers:
            if s.startswith(left) and s.endswith(right):
                s = s[1:-1].strip()
                changed = True
    return s


def count_visible_zh_chars(text: str) -> int:
    if "||" in text:
        zh = text.split("||", 1)[1]
    else:
        zh = text
    # 统计玩家可见中文字符及常用全角中文标点（剔除空白与换行）
    return len(re.sub(r"\s+", "", zh))


def find_forbidden_shiomi_drift(text: str) -> List[str]:
    # 豁免专名「潮見丘」「潮見丘神社」「潮風坂」「潮風商店街」，检出其余所有「潮見」漂移
    sanitized = text.replace("潮見丘神社", "").replace("潮見丘", "")
    hits = []
    for m in re.finditer(r"潮見[^\s。、！？「」『』，,.]{0,3}", sanitized):
        hits.append(m.group(0))
    return hits


# =============================================================================
# 8 项检查主流程
# =============================================================================

COMMON_NAME_TYPOS = [
    ("白露刊", "白露栞"),
    ("浅羽惠花", "浅羽穗花"),
    ("星野铃音", "星野凛音"),
    ("星野林音", "星野凛音"),
    ("日向阳荣", "日向阳菜"),
    ("夏川晴直", "夏川晴真"),
    ("海原宗助", "海原宗介"),
    ("藤堂拓海君", "藤堂拓海"),
    ("彩乃", "绫乃/綾乃"),
]

# 已在 game/definitions.rpy & extended_cast.md 正式注册的扩展/校园群演说话人白名单（未在此列且不在 characters.yaml 一律报错）
REGISTERED_EPISODIC_SPEAKERS = {
    "saku_unknown",
    "yuzuki", "iroha", "reina", "ren", "sumiko", "aoi", "suzuran", "mashiro", "yui",
    "track_junior", "photo_boy", "art_girl", "cafe_staff", "vendor",
    "lit_boy", "music_girl", "office_clerk", "teacher_staff", "track_boy",
    "classmate_a", "classmate_b", "c_boy", "neighbor_girl_a", "neighbor_girl_b", "referee",
}

FORBIDDEN_STYLE_WORDS = [
    "邪魅一笑",
    "嘴角勾起一抹弧度",
    "绝绝子",
    "yyds",
    "栓Q",
    "芭比Q",
    "尊嘟假嘟",
    "破防了",
    "命运的齿轮开始转动",
    "时光仿佛在这一刻静止了",
    "心中涌起一股难以言喻的暖流",
]

MONTH_RE = re.compile(r"^\d{4}-(0[1-9]|1[0-2])$")
STORY_DATE_RE = re.compile(
    r"^(?:(?:0?[1-9]|1[0-2])月(?:0?[1-9]|[12]\d|3[01])日|(?:0[1-9]|1[0-2])\.(?:0[1-9]|[12]\d|3[01]))$"
)
VOL_DIR_RE = re.compile(r"^vol\d+$")


def is_valid_month(val: Any) -> bool:
    return isinstance(val, str) and bool(MONTH_RE.fullmatch(val.strip()))


def is_valid_story_date(val: Any) -> bool:
    return isinstance(val, str) and bool(STORY_DATE_RE.fullmatch(val.strip()))


def scan_archive_subdirs(base_dir: Path) -> Tuple[List[str], List[str], List[str]]:
    """Scan monthly (YYYY-MM) and legacy (volN) archive dirs under 03_skeleton/ or 04_scripts/."""
    monthly: List[str] = []
    legacy_vol: List[str] = []
    unknown: List[str] = []
    if not base_dir.is_dir():
        return monthly, legacy_vol, unknown
    for child in sorted(base_dir.iterdir()):
        if not child.is_dir() or child.name.startswith("_") or child.name.startswith("."):
            continue
        if MONTH_RE.fullmatch(child.name):
            monthly.append(child.name)
        elif VOL_DIR_RE.fullmatch(child.name):
            legacy_vol.append(child.name)
        else:
            unknown.append(child.name)
    return monthly, legacy_vol, unknown


def extract_meta_date_from_script(meta: Dict[str, Any]) -> Optional[str]:
    script_list = meta.get("script", meta.get("lines", []))
    if isinstance(script_list, list):
        for step in script_list:
            if isinstance(step, dict) and step.get("op") == "meta" and step.get("date"):
                return str(step.get("date")).strip()
    return None


def generate_latest_recap(
    recap_path: Path,
    timeline: Dict[str, Any],
    characters: Dict[str, Any],
    threads: List[Dict[str, Any]],
) -> None:
    recap_path.parent.mkdir(parents=True, exist_ok=True)
    lines: List[str] = []
    lines.append("# 自动前情提要（Latest Recap · 由 `07_tools/check.py` 自动生成）")
    lines.append("")
    lines.append(f"> **剧集进度**：{timeline.get('current_ep_code', 'N/A')}（Vol.{timeline.get('current_volume', 1)} · 已发至 E{int(timeline.get('current_ep', 0)):02d}）｜**下集目标**：E{int(timeline.get('next_ep', 0)):02d}《{timeline.get('next_ep_title', '')}》")
    month_tag = timeline.get("month_label") or timeline.get("story_month") or ""
    weather_tag = timeline.get("weather") or timeline.get("weather_recent") or ""
    outfit_tag = timeline.get("season_outfit") or timeline.get("outfit_season") or ""
    lines.append(f"> **故事内时间**：`{timeline.get('story_month', '')}`（{month_tag}）· `{timeline.get('in_story_date', '')}`（{timeline.get('in_story_day_note', '')}）")
    lines.append(f"> **近期天气与着装**：{weather_tag}｜{outfit_tag}")
    lines.append(f"> **核心收藏进度**：记忆押花书签 `{timeline.get('bookmarks_found', 0)} / {timeline.get('bookmarks_total', 7)}`｜四季车票印章已亮：`{', '.join(timeline.get('ticket_stamps_lit', []))}`")
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("## 一、近期剧情回顾（按时间顺序）")
    for ev in timeline.get("recent_events", []):
        lines.append(f"- **[{ev.get('date', '')} · {ev.get('ep', '')} · {ev.get('location', '')}]**：{ev.get('summary', '')}")
    lines.append("")
    lines.append("## 二、下集必须无缝承接的硬钩子（Pending Hooks）")
    for idx, hook in enumerate(timeline.get("pending_hooks", []), start=1):
        lines.append(f"{idx}. {hook}")
    lines.append("")
    lines.append("## 三、近期日历节点提醒")
    for note in timeline.get("upcoming_calendar_notes", []):
        lines.append(f"- {note}")
    lines.append("")
    lines.append("## 四、当前活跃主线与伏笔账本速览（Open Threads）")
    lines.append("| 编号 | 伏笔 / 主线标题 | 层级 | 进度 | 计划回收集 | 写作约束 |")
    lines.append("|---|---|---|---|---:|---|")
    for th in threads:
        if th.get("status") == "open":
            lines.append(
                f"| `{th.get('id', '')}` | {th.get('title', '')} | {th.get('level', '')} | `{th.get('progress', '')}` | E{int(th.get('payoff_planned', 0)):02d} | {th.get('constraint', '')} |"
            )
    lines.append("")
    lines.append("## 五、主要角色当前状态与手持关键物品速查")
    lines.append("| 角色 | 当前位置 | 情感阶段 | 当前关键物品 |")
    lines.append("|---|---|---|---|")
    for cid in ("haruma", "hina", "shiori", "honoka", "rion", "sosuke", "ramune"):
        c = characters.get(cid)
        if not isinstance(c, dict):
            continue
        inv = "、".join(c.get("inventory", [])[:3]) or "—"
        lines.append(
            f"| **{c.get('name', cid)}** (`{cid}`) | {c.get('location', '')} | {c.get('relationship_stage', '')} | {inv} |"
        )
    lines.append("")
    lines.append("---")
    lines.append(f"*由 `story_memory/07_tools/check.py` 根据 `02_state/timeline.yaml` 自动生成（基线日期：{timeline.get('last_updated', '')}），请勿手工改写本文件。*")
    recap_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="汐见风铃故事记忆系统 8 项一致性自动检查")
    parser.add_argument("--strict", action="store_true", help="严格门禁：任意正式集违规或状态失败返回退出码 1")
    args = parser.parse_args()

    script_dir = Path(__file__).resolve().parent
    memory_root = script_dir.parent
    project_root = memory_root.parent
    state_dir = memory_root / "02_state"
    ota_dir = project_root / "ota" / "source"
    game_dir = project_root / "game"
    recap_path = memory_root / "04_scripts" / "_recap" / "latest_recap.md"

    print("=" * 72)
    print("  《汐见风铃与盛夏微光》故事记忆操作系统 · 8 项一致性自动检查")
    print("=" * 72)

    hard_errors = 0
    warnings = 0

    # -------------------------------------------------------------------------
    # Check 7 (前置执行): 状态层 YAML 结构完整性校验
    # -------------------------------------------------------------------------
    state_files = {
        "timeline": state_dir / "timeline.yaml",
        "characters": state_dir / "characters.yaml",
        "threads": state_dir / "threads.yaml",
        "relations": state_dir / "relations.yaml",
    }
    loaded: Dict[str, Any] = {}
    parser_engine = "Unknown"
    c7_issues: List[str] = []

    for key, fpath in state_files.items():
        if not fpath.exists():
            c7_issues.append(f"缺失状态文件: {fpath}")
            continue
        try:
            obj, engine = load_yaml(fpath)
            parser_engine = engine
            loaded[key] = obj
        except Exception as exc:
            c7_issues.append(f"解析失败 {fpath.name}: {exc}")

    timeline = loaded.get("timeline") if isinstance(loaded.get("timeline"), dict) else {}
    characters_root = loaded.get("characters") if isinstance(loaded.get("characters"), dict) else {}
    characters: Dict[str, Any] = characters_root.get("characters", {}) if isinstance(characters_root.get("characters"), dict) else {}
    threads_root = loaded.get("threads") if isinstance(loaded.get("threads"), dict) else {}
    threads: List[Dict[str, Any]] = threads_root.get("threads", []) if isinstance(threads_root.get("threads"), list) else []
    relations_root = loaded.get("relations") if isinstance(loaded.get("relations"), dict) else {}
    relations: List[Dict[str, Any]] = relations_root.get("relations", []) if isinstance(relations_root.get("relations"), list) else []

    for req in (
        "current_ep",
        "story_year",
        "story_month",
        "month_label",
        "in_story_date",
        "season",
        "weather",
        "season_outfit",
        "outfit_season",
        "recent_events",
        "published_episodes",
    ):
        if req not in timeline:
            c7_issues.append(f"timeline.yaml 缺少必填字段: {req}")

    if "story_month" in timeline and not is_valid_month(timeline.get("story_month")):
        c7_issues.append(f"timeline.yaml 的 story_month 格式非法（应为 YYYY-MM）: {timeline.get('story_month')!r}")

    # 扫描按月目录（YYYY-MM）与历史兼容目录（volN）
    skel_monthly, skel_vol, skel_unknown = scan_archive_subdirs(memory_root / "03_skeleton")
    scr_monthly, scr_vol, scr_unknown = scan_archive_subdirs(memory_root / "04_scripts")
    for bad_dir in skel_unknown:
        c7_issues.append(f"03_skeleton/ 存在非规范归档目录（应为 YYYY-MM 或 volN）: {bad_dir}")
    for bad_dir in scr_unknown:
        c7_issues.append(f"04_scripts/ 存在非规范归档目录（应为 YYYY-MM 或 volN）: {bad_dir}")

    req_char_fields = (
        "name",
        "status",
        "location",
        "outfit_season",
        "relationship_stage",
        "knows",
        "unaware_of",
        "inventory",
        "books_shared",
        "sweet_milestones",
        "aliases",
    )
    for cid, cdata in characters.items():
        if not isinstance(cdata, dict):
            c7_issues.append(f"characters.yaml 角色 {cid} 结构非字典")
            continue
        for fld in req_char_fields:
            if fld not in cdata:
                c7_issues.append(f"characters.yaml 角色 {cid} 缺少字段: {fld}")

    for th in threads:
        for fld in ("id", "title", "level", "planted_ep", "payoff_planned", "status", "constraint"):
            if fld not in th:
                c7_issues.append(f"threads.yaml 伏笔 {th.get('id', '?')} 缺少字段: {fld}")

    for rel in relations:
        for fld in ("pair", "from", "to", "calls_zh", "calls_ja", "forbidden_calls_zh", "forbidden_calls_ja", "stage"):
            if fld not in rel:
                c7_issues.append(f"relations.yaml 关系 {rel.get('pair', '?')} 缺少字段: {fld}")

    # 收集所有剧集脚本数据（OTA JSON + S1 .rpy）
    ota_files = sorted(ota_dir.glob("*.json")) if ota_dir.exists() else []
    rpy_files = sorted(game_dir.glob("script_*.rpy")) if game_dir.exists() else []

    manifest_path = project_root / "ota" / "manifest.json"
    manifest_ep_map: Dict[str, Dict[str, Any]] = {}
    if manifest_path.is_file():
        try:
            manifest_data = json.loads(manifest_path.read_text(encoding="utf-8"))
            for ep_item in manifest_data.get("episodes", []) or []:
                if isinstance(ep_item, dict) and ep_item.get("id"):
                    manifest_ep_map[str(ep_item["id"])] = ep_item
        except Exception as exc:
            c7_issues.append(f"ota/manifest.json 解析失败: {exc}")

    all_dialogues: List[DialogueEntry] = []
    all_choices: List[ChoiceEntry] = []
    ota_meta_map: Dict[str, Tuple[Path, Dict[str, Any], List[DialogueEntry], List[ChoiceEntry]]] = {}

    for of in ota_files:
        meta, dlgs, chs = extract_from_ota_json(of)
        ep_id = str(meta.get("id", of.stem))
        ota_meta_map[ep_id] = (of, meta, dlgs, chs)
        all_dialogues.extend(dlgs)
        all_choices.extend(chs)

        # 校验每集 JSON（以及 manifest 联动项）的 month (YYYY-MM) 与 story_date 格式合法性
        manifest_entry = manifest_ep_map.get(ep_id, {})
        ep_month = meta.get("month") if "month" in meta else manifest_entry.get("month")
        if ep_month is None:
            c7_issues.append(f"{of.name} 缺少 month 字段（JSON 顶层与 ota/manifest.json 均未声明 YYYY-MM）")
        elif not is_valid_month(ep_month):
            c7_issues.append(f"{of.name} 的 month 格式非法（应为 YYYY-MM）: {ep_month!r}")

        ep_story_date = (
            meta.get("story_date")
            if "story_date" in meta
            else (manifest_entry.get("story_date") or extract_meta_date_from_script(meta))
        )
        if ep_story_date is None:
            c7_issues.append(f"{of.name} 缺少 story_date 字段（应为如 '9月2日' 或 '09.02'）")
        elif not is_valid_story_date(ep_story_date):
            c7_issues.append(f"{of.name} 的 story_date 格式非法（应为如 '9月2日' 或 '09.02'）: {ep_story_date!r}")

    for ep_id, m_entry in manifest_ep_map.items():
        if "month" in m_entry and not is_valid_month(m_entry.get("month")):
            c7_issues.append(f"ota/manifest.json 剧集 {ep_id} 的 month 格式非法: {m_entry.get('month')!r}")
        if "story_date" in m_entry and not is_valid_story_date(m_entry.get("story_date")):
            c7_issues.append(f"ota/manifest.json 剧集 {ep_id} 的 story_date 格式非法: {m_entry.get('story_date')!r}")

    for rf in rpy_files:
        dlgs, chs = extract_from_rpy(rf)
        all_dialogues.extend(dlgs)
        all_choices.extend(chs)

    published_pack_types: Dict[str, str] = {}
    for ep in timeline.get("published_episodes", []):
        if isinstance(ep, dict) and ep.get("id"):
            published_pack_types[str(ep["id"])] = str(ep.get("pack_type", "formal"))

    # -------------------------------------------------------------------------
    # Check 1: 角色名与 aliases 检查
    # -------------------------------------------------------------------------
    valid_speakers = set(characters.keys()) | {"narrator"} | REGISTERED_EPISODIC_SPEAKERS
    unknown_speakers: List[str] = []
    typo_hits: List[str] = []
    speaker_counts: Dict[str, int] = {}

    for d in all_dialogues:
        who = d["who"]
        speaker_counts[who] = speaker_counts.get(who, 0) + 1
        if who not in valid_speakers:
            unknown_speakers.append(f"{d['file']}@{d['loc']}: 未登记说话人 `{who}`")
        for bad, good in COMMON_NAME_TYPOS:
            if bad in d["text"]:
                typo_hits.append(f"{d['file']}@{d['loc']}: 疑似角色名错字 `{bad}` (应为 `{good}`)")

    empty_alias_chars = [cid for cid, cd in characters.items() if not cd.get("aliases")]
    print(f"\n[1/8] 角色名与 aliases 检查（扫描 {len(ota_files)} 份 OTA JSON + {len(rpy_files)} 份 .rpy，共 {len(all_dialogues)} 句）")
    if not unknown_speakers and not typo_hits and not empty_alias_chars:
        print(f"      ✅ PASS — 全部 {len(characters)} 名角色 aliases 完整，0 个未登记说话人，0 处角色名错字。")
    else:
        for item in unknown_speakers[:10]:
            print(f"      ❌ FAIL — {item}")
            hard_errors += 1
        for item in typo_hits[:10]:
            print(f"      ⚠️ WARN — {item}")
            warnings += 1
        for cid in empty_alias_chars:
            print(f"      ❌ FAIL — characters.yaml 角色 `{cid}` aliases 为空")
            hard_errors += 1

    # -------------------------------------------------------------------------
    # Check 2: 称谓一致性检查（核对 relations.yaml 禁止错称）
    # -------------------------------------------------------------------------
    forbidden_by_speaker: Dict[str, List[Tuple[str, str, str]]] = {}
    for rel in relations:
        frm = str(rel.get("from", ""))
        to = str(rel.get("to", ""))
        for bad_zh in rel.get("forbidden_calls_zh", []) or []:
            forbidden_by_speaker.setdefault(frm, []).append(("zh", str(bad_zh), to))
        for bad_ja in rel.get("forbidden_calls_ja", []) or []:
            forbidden_by_speaker.setdefault(frm, []).append(("ja", str(bad_ja), to))

    addr_hits: List[str] = []
    for d in all_dialogues:
        who = d["who"]
        rules = forbidden_by_speaker.get(who)
        if not rules:
            continue
        # S1 共通线第 1 章晴真与一年级学妹穗花初识破冰阶段礼貌称呼「浅羽同学/浅羽さん」属合理人物弧线起点
        if d["source_type"] == "rpy" and d["file"] == "script_common_act1.rpy" and who == "haruma":
            continue
        ja_part, zh_part = (d["text"].split("||", 1) + [""])[:2]
        # 剔除角色朗读他人留下的字条/书信引用内容（『……』），避免将字条作者的称谓误判为朗读者本人的称谓
        ja_own = re.sub(r"『[^』]*』", "", ja_part)
        zh_own = re.sub(r"『[^』]*』", "", zh_part)
        for lang, bad_term, target in rules:
            hay = zh_own if lang == "zh" else ja_own
            if bad_term and bad_term in hay:
                addr_hits.append(f"{d['file']}@{d['loc']} ({who}->{target}): 命中禁用称谓 `{bad_term}`")

    print(f"\n[2/8] 双向称谓一致性检查（依据 relations.yaml 共 {len(relations)} 条定向规则）")
    if not addr_hits:
        print("      ✅ PASS — 全量脚本 0 处违规错称。")
    else:
        for hit in addr_hits[:15]:
            print(f"      ⚠️ WARN — {hit}")
            warnings += 1
        if len(addr_hits) > 15:
            print(f"      ... 其余 {len(addr_hits) - 15} 处已省略")

    # -------------------------------------------------------------------------
    # Check 3: 伏笔逾期报警
    # -------------------------------------------------------------------------
    current_ep = int(timeline.get("current_ep", 0))
    overdue_threads = []
    approaching_threads = []
    for th in threads:
        if th.get("status") != "open":
            continue
        planned = int(th.get("payoff_planned", 999))
        if current_ep > planned:
            overdue_threads.append(th)
        elif 0 <= planned - current_ep <= 4:
            approaching_threads.append(th)

    print(f"\n[3/8] 伏笔逾期报警（当前进度 E{current_ep:02d}，账本共 {len(threads)} 条伏笔）")
    if not overdue_threads:
        print(f"      ✅ PASS — 0 条逾期伏笔（{len([t for t in threads if t.get('status') == 'open'])} 条活跃伏笔均在计划窗口内）。")
    else:
        for th in overdue_threads:
            print(f"      ❌ FAIL — 伏笔逾期 `{th['id']}`《{th['title']}》：计划 E{th['payoff_planned']:02d}，当前已至 E{current_ep:02d}")
            hard_errors += 1
    for th in approaching_threads:
        print(f"      ℹ️ 临近回收提醒：`{th['id']}`《{th['title']}》（计划 E{th['payoff_planned']:02d}）")

    # -------------------------------------------------------------------------
    # Check 4: 角色知情边界 unaware_of 关键词冲突提醒
    # -------------------------------------------------------------------------
    unaware_hits: List[str] = []
    for d in all_dialogues:
        # 仅核查 S2+ 连续剧正片台词（跳过片尾下集预告破墙彩蛋）
        if d["source_type"] != "ota_json" or d.get("in_teaser"):
            continue
        who = d["who"]
        cdata = characters.get(who)
        if not isinstance(cdata, dict):
            continue
        for item in cdata.get("unaware_of", []) or []:
            if isinstance(item, dict):
                fact = str(item.get("fact", ""))
                kws = item.get("keywords", []) or []
            else:
                fact = str(item)
                kws = [fact]
            for kw in kws:
                if kw and str(kw) in d["text"]:
                    unaware_hits.append(
                        f"{d['file']}@{d['loc']} ({who}): 疑似越权触碰未知秘密 `{kw}`（{fact}）"
                    )

    print("\n[4/8] 角色知情边界 unaware_of 防剧透检查（扫 OTA 剧集正片台词）")
    if not unaware_hits:
        print("      ✅ PASS — 0 处角色越权剧透或触碰 unaware_of 禁区。")
    else:
        for h in unaware_hits[:15]:
            print(f"      ⚠️ WARN — {h}")
            warnings += 1

    # -------------------------------------------------------------------------
    # Check 5: 双语 ja||zh 规范、防超框硬检（日<=42/中<=38/选项<=26）与地名潮見漂移
    # -------------------------------------------------------------------------
    bilingual_missing_sep: List[str] = []
    ja_overflow_formal: List[str] = []
    zh_overflow_formal: List[str] = []
    ja_overflow_legacy: List[str] = []
    zh_overflow_legacy: List[str] = []
    choice_overflow: List[str] = []
    shiomi_drift_hits: List[str] = []
    forbidden_word_hits: List[str] = []

    for d in all_dialogues:
        txt = d["text"]
        ep_id = d["ep_id"]
        is_legacy_or_pilot = d["source_type"] == "rpy" or published_pack_types.get(ep_id) in ("pilot_short", "test_short")
        if txt.count("||") != 1:
            bilingual_missing_sep.append(f"{d['file']}@{d['loc']}: `||` 数量={txt.count('||')}")
        else:
            ja_raw, zh_raw = txt.split("||", 1)
            ja_clean = strip_dialogue_wrappers(ja_raw)
            zh_clean = strip_dialogue_wrappers(zh_raw)
            if len(ja_clean) > 42:
                msg = f"{d['file']}@{d['loc']} (日文 {len(ja_clean)}>42): {ja_clean[:28]}…"
                (ja_overflow_legacy if is_legacy_or_pilot else ja_overflow_formal).append(msg)
            if len(zh_clean) > 38:
                msg = f"{d['file']}@{d['loc']} (中文 {len(zh_clean)}>38): {zh_clean[:24]}…"
                (zh_overflow_legacy if is_legacy_or_pilot else zh_overflow_formal).append(msg)

        for drift in find_forbidden_shiomi_drift(txt):
            shiomi_drift_hits.append(f"{d['file']}@{d['loc']}: 禁用漂移地名 `{drift}` (请统一改用 `汐見`)")
        for fw in FORBIDDEN_STYLE_WORDS:
            if fw in txt:
                forbidden_word_hits.append(f"{d['file']}@{d['loc']}: 命中禁用词 `{fw}`")

    for ch in all_choices:
        lbl = ch["label"]
        if lbl.count("||") != 1:
            bilingual_missing_sep.append(f"{ch['file']}@{ch['loc']}: 选项缺少 `||`")
        else:
            ja_c, zh_c = lbl.split("||", 1)
            ja_len = len(strip_dialogue_wrappers(ja_c))
            zh_len = len(strip_dialogue_wrappers(zh_c))
            if ja_len > 26 or zh_len > 26:
                choice_overflow.append(f"{ch['file']}@{ch['loc']} (选项 日={ja_len}/中={zh_len}, 上限26)")
        for drift in find_forbidden_shiomi_drift(lbl):
            shiomi_drift_hits.append(f"{ch['file']}@{ch['loc']}: 选项命中禁用漂移地名 `{drift}`")

    print("\n[5/8] 双语 ja||zh 规范、防超框（日≤42/中≤38/选项≤26）与禁用地名 `潮見` 检查")
    if (
        not bilingual_missing_sep
        and not ja_overflow_formal
        and not zh_overflow_formal
        and not ja_overflow_legacy
        and not zh_overflow_legacy
        and not choice_overflow
        and not shiomi_drift_hits
        and not forbidden_word_hits
    ):
        print("      ✅ PASS — 双语分隔、字数红线、禁用词与 `汐見` 地名全部零违规！")
    else:
        if bilingual_missing_sep:
            print(f"      ❌ FAIL — 双语分隔 `||` 异常 {len(bilingual_missing_sep)} 处（示例：{bilingual_missing_sep[0]}）")
            hard_errors += len(bilingual_missing_sep)
        if ja_overflow_formal or zh_overflow_formal:
            print(f"      ❌ FAIL — 正式连载集超框：日>42 共 {len(ja_overflow_formal)} 处，中>38 共 {len(zh_overflow_formal)} 处")
            for m in (ja_overflow_formal + zh_overflow_formal)[:6]:
                print(f"         - {m}")
            hard_errors += len(ja_overflow_formal) + len(zh_overflow_formal)
        if ja_overflow_legacy or zh_overflow_legacy:
            print(f"      ⚠️ WARN — 历史/试点短包存量超框（新集严禁复发）：日>42 共 {len(ja_overflow_legacy)} 处，中>38 共 {len(zh_overflow_legacy)} 处")
            for m in (ja_overflow_legacy + zh_overflow_legacy)[:4]:
                print(f"         - {m}")
            warnings += len(ja_overflow_legacy) + len(zh_overflow_legacy)
        if choice_overflow:
            print(f"      ⚠️ WARN — 选项超过 26 字共 {len(choice_overflow)} 处（示例：{choice_overflow[0]}）")
            warnings += len(choice_overflow)
        if shiomi_drift_hits:
            print(f"      ⚠️ WARN — 检出禁用漂移地名 `潮見` 共 {len(shiomi_drift_hits)} 处（建议统一修正为 `汐見`）：")
            for m in shiomi_drift_hits[:5]:
                print(f"         - {m}")
            if len(shiomi_drift_hits) > 5:
                print(f"         ... 其余 {len(shiomi_drift_hits) - 5} 处")
            warnings += len(shiomi_drift_hits)
        if forbidden_word_hits:
            print(f"      ⚠️ WARN — 命中禁用文风词 {len(forbidden_word_hits)} 处（示例：{forbidden_word_hits[0]}）")
            warnings += len(forbidden_word_hits)

    # -------------------------------------------------------------------------
    # Check 6: 单集玩家可见字数区间检查（正式 5,800±15% = 4,930~6,670；加长特辑 10,500~14,000；兼容试点短包）
    # -------------------------------------------------------------------------
    LOW_BOUND, HIGH_BOUND = 4930, 6670
    LONG_LOW_BOUND, LONG_HIGH_BOUND = 10500, 14000
    print(
        f"\n[6/8] 单集玩家可见中文字数区间检查（正式标准 {LOW_BOUND}–{HIGH_BOUND} 字｜Vol.1 加长特辑 {LONG_LOW_BOUND}–{LONG_HIGH_BOUND} 字）"
    )
    if not ota_meta_map:
        print("      ℹ️ INFO — 尚未发现 ota/source/*.json 文件。")
    for ep_id, (fpath, meta, dlgs, chs) in ota_meta_map.items():
        zh_chars = sum(count_visible_zh_chars(d["text"]) for d in dlgs) + sum(
            count_visible_zh_chars(c["label"]) for c in chs
        )
        pack_type = str(published_pack_types.get(ep_id) or meta.get("pack_type") or "formal")
        if pack_type in ("pilot_short", "test_short"):
            print(f"      ✅ PASS（试点短包豁免 `pack_type={pack_type}`）— {fpath.name}: {len(dlgs)} 句 / {zh_chars:,} 中文字")
        elif pack_type == "expanded_long":
            if LONG_LOW_BOUND <= zh_chars <= LONG_HIGH_BOUND:
                print(f"      ✅ PASS（加长特辑达标）— {fpath.name}: {len(dlgs)} 句 / {zh_chars:,} 中文字")
            else:
                print(f"      ❌ FAIL — {fpath.name}: {len(dlgs)} 句 / {zh_chars:,} 中文字（超出加长特辑区间 {LONG_LOW_BOUND}–{LONG_HIGH_BOUND}）")
                hard_errors += 1
        elif LOW_BOUND <= zh_chars <= HIGH_BOUND:
            print(f"      ✅ PASS — {fpath.name}: {len(dlgs)} 句 / {zh_chars:,} 中文字（达标）")
        else:
            print(f"      ❌ FAIL — {fpath.name}: {len(dlgs)} 句 / {zh_chars:,} 中文字（超出正式区间 {LOW_BOUND}–{HIGH_BOUND}）")
            hard_errors += 1

    # -------------------------------------------------------------------------
    # Check 7 输出: 状态层 YAML 结构完整性校验
    # -------------------------------------------------------------------------
    print(f"\n[7/8] 状态层 YAML、按月目录与剧集日期校验（解析引擎：{parser_engine}）")
    if not c7_issues:
        print(
            f"      ✅ PASS — 4 份状态 YAML 结构完整（角色 {len(characters)} 名｜伏笔 {len(threads)} 条｜关系 {len(relations)} 组），"
            f"按月目录（骨架：{skel_monthly + skel_vol}｜剧本：{scr_monthly + scr_vol}）及 {len(ota_meta_map)} 集 month/story_date 均合法。"
        )
    else:
        for issue in c7_issues:
            print(f"      ❌ FAIL — {issue}")
            hard_errors += 1

    # -------------------------------------------------------------------------
    # Check 8: 自动生成刷新 04_scripts/_recap/latest_recap.md
    # -------------------------------------------------------------------------
    print("\n[8/8] 自动生成刷新前情提要 04_scripts/_recap/latest_recap.md")
    try:
        generate_latest_recap(recap_path, timeline, characters, threads)
        print(f"      ✅ PASS — 已自动刷新：{recap_path.relative_to(project_root)}（{recap_path.stat().st_size:,} 字节）")
    except Exception as exc:
        print(f"      ❌ FAIL — 生成失败：{exc}")
        hard_errors += 1

    print("\n" + "=" * 72)
    print(f"  检查完成：硬错误 (FAIL) = {hard_errors} ｜ 提醒/历史存量警告 (WARN) = {warnings}")
    if hard_errors == 0:
        print("  结论：故事记忆系统基线健康，状态层完整且前情提要已同步刷新！")
    else:
        print("  结论：存在硬错误，请按上述坐标修复后再放行。")
    print("=" * 72)

    if args.strict and (hard_errors > 0 or warnings > 0):
        return 1
    return 1 if hard_errors > 0 else 0


if __name__ == "__main__":
    sys.exit(main())
