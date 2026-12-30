#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Natural bilingual VN script (.vns / .txt) -> OTA episode.json converter.

Supports clean Ren'Py-like markup with immutable stable step_id preservation:
  Header metadata:
    @id s2_ep02
    @season 2
    @episode 2
    @code S2 · EP.02
    @title 斜阳自习室与偷渡的草莓奶冻
    @subtitle 《汐见书签与秋樱微光》第 2 集
    @synopsis ...
    @version 1.0.0
    @release_date 2026-12-09
    @pack_type formal

  Scene / stage directives:
    @meta date="09.03" location="海风学园 2 年 B 班 · 午休窗边" weather="晴"
    @bg classroom_day transition=sunlight_fade particles=bokeh
    @cg honoka_dessert transition=dream_fade particles=both
    @show rion blush right anim=shy
    @hide rion
    @bgm bgm_classroom_noon fadein=1.0
    @sfx sfx_page_turn
    @voice v_001
    @pause 0.5
    @affection rion 1 "风铃轻响 · 星野 凛音 +1" "「……描述」"
    @label lbl_name
    @goto lbl_name
    @ending title="..." subtitle="..." teaser="..."

  Dialogue:
    haruma: 「……」||「……」
    narrator: ……||……
    (or bare line containing || -> narrator)

  Choice block:
    @choice
      - 「日文选项」||「中文选项」
        @affection rion 1 "风铃轻响 · 星野 凛音 +1" "「……」"
        @show rion blush center anim=shy
        rion: 「……」||「……」
      - 「日文选项2」||「中文选项2」
        @affection honoka 1 "风铃轻响 · 浅羽 穗花 +1" "「……」"
        honoka: 「……」||「……」
    @endchoice

Usage:
  python tools/script_to_episode.py story_memory/04_scripts/vol1/E02.vns --out ota/source/s2_ep02.json
"""

from __future__ import annotations

import argparse
import json
import re
import shlex
import sys
import time
from collections import defaultdict, deque
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass


HEADER_KEYS = {
    "id",
    "season",
    "episode",
    "code",
    "title",
    "subtitle",
    "synopsis",
    "version",
    "release_date",
    "pack_type",
}

INT_HEADER_KEYS = {"season", "episode"}

SPEAKER_LINE_RE = re.compile(r"^([a-zA-Z_][a-zA-Z0-9_]*)\s*:\s*(.+)$")


def _parse_kv_args(arg_str: str) -> Tuple[List[str], Dict[str, str]]:
    """Parse positional tokens and key=value tokens using shlex (respecting quotes)."""
    tokens = shlex.split(arg_str)
    pos: List[str] = []
    kw: Dict[str, str] = {}
    for tok in tokens:
        if "=" in tok and not tok.startswith("="):
            k, v = tok.split("=", 1)
            if re.fullmatch(r"[a-zA-Z_][a-zA-Z0-9_]*", k):
                kw[k] = v
                continue
        pos.append(tok)
    return pos, kw


def _to_number(val: str) -> Any:
    if re.fullmatch(r"-?\d+", val):
        return int(val)
    if re.fullmatch(r"-?\d+\.\d+", val):
        return float(val)
    return val


def _parse_directive(cmd: str, rest: str, lineno: int) -> Dict[str, Any]:
    if cmd == "meta":
        _, kw = _parse_kv_args(rest)
        step: Dict[str, Any] = {"op": "meta"}
        for k in ("date", "location", "weather"):
            if k in kw:
                step[k] = kw[k]
        return step

    if cmd in ("bg", "cg"):
        pos, kw = _parse_kv_args(rest)
        name = kw.get("name") or (pos[0] if pos else "")
        if not name:
            raise ValueError(f"Line {lineno}: @{cmd} missing asset name")
        step = {"op": cmd, "name": name}
        if "transition" in kw:
            step["transition"] = kw["transition"]
        elif len(pos) >= 2:
            step["transition"] = pos[1]
        if "particles" in kw:
            step["particles"] = kw["particles"]
        elif len(pos) >= 3:
            step["particles"] = pos[2]
        return step

    if cmd == "show":
        pos, kw = _parse_kv_args(rest)
        who = kw.get("who") or (pos[0] if len(pos) >= 1 else "")
        expr = kw.get("expr") or (pos[1] if len(pos) >= 2 else "neutral")
        if not who:
            raise ValueError(f"Line {lineno}: @show missing character id")
        step = {"op": "show", "who": who, "expr": expr}
        pos_val = kw.get("pos") or (pos[2] if len(pos) >= 3 else "")
        anim_val = kw.get("anim") or (pos[3] if len(pos) >= 4 else "")
        if pos_val:
            step["pos"] = pos_val
        if anim_val:
            step["anim"] = anim_val
        return step

    if cmd == "hide":
        pos, kw = _parse_kv_args(rest)
        who = kw.get("who") or (pos[0] if pos else "")
        if not who:
            raise ValueError(f"Line {lineno}: @hide missing character id")
        return {"op": "hide", "who": who}

    if cmd == "bgm":
        pos, kw = _parse_kv_args(rest)
        name = kw.get("name") or (pos[0] if pos else "")
        if not name:
            raise ValueError(f"Line {lineno}: @bgm missing track name")
        step = {"op": "bgm", "name": name}
        if "fadein" in kw:
            step["fadein"] = _to_number(kw["fadein"])
        elif len(pos) >= 2:
            step["fadein"] = _to_number(pos[1])
        return step

    if cmd in ("sfx", "voice"):
        pos, kw = _parse_kv_args(rest)
        name = kw.get("name") or (pos[0] if pos else "")
        if not name:
            raise ValueError(f"Line {lineno}: @{cmd} missing asset name")
        return {"op": cmd, "name": name}

    if cmd == "pause":
        pos, kw = _parse_kv_args(rest)
        sec_str = kw.get("sec") or (pos[0] if pos else "0.5")
        return {"op": "pause", "sec": _to_number(sec_str)}

    if cmd == "affection":
        pos, kw = _parse_kv_args(rest)
        who = kw.get("who") or (pos[0] if len(pos) >= 1 else "")
        delta_s = kw.get("delta") or (pos[1] if len(pos) >= 2 else "1")
        title = kw.get("title") or (pos[2] if len(pos) >= 3 else "")
        desc = kw.get("desc") or (pos[3] if len(pos) >= 4 else "")
        if not who:
            raise ValueError(f"Line {lineno}: @affection missing character id")
        step = {"op": "affection", "who": who, "delta": int(delta_s)}
        if title:
            step["title"] = title
        if desc:
            step["desc"] = desc
            step["subtitle"] = desc
        return step

    if cmd == "label":
        pos, kw = _parse_kv_args(rest)
        name = kw.get("name") or (pos[0] if pos else "")
        if not name:
            raise ValueError(f"Line {lineno}: @label missing name")
        return {"op": "label", "name": name}

    if cmd == "goto":
        pos, kw = _parse_kv_args(rest)
        target = kw.get("target") or (pos[0] if pos else "")
        if not target:
            raise ValueError(f"Line {lineno}: @goto missing target")
        return {"op": "goto", "target": target}

    if cmd == "ending":
        _, kw = _parse_kv_args(rest)
        return {
            "op": "ending",
            "title": kw.get("title", ""),
            "subtitle": kw.get("subtitle", ""),
            "teaser": kw.get("teaser", ""),
        }

    raise ValueError(f"Line {lineno}: unknown directive '@{cmd}'")


def parse_vns(text: str) -> Dict[str, Any]:
    header: Dict[str, Any] = {}
    script: List[Dict[str, Any]] = []

    in_choice = False
    cur_choice: Optional[Dict[str, Any]] = None
    cur_option: Optional[Dict[str, Any]] = None

    for lineno, raw_line in enumerate(text.splitlines(), start=1):
        stripped = raw_line.strip()
        if not stripped or stripped.startswith("#") or stripped.startswith("//"):
            continue

        # Choice block handling
        if in_choice:
            if stripped == "@endchoice":
                if cur_choice is not None:
                    script.append(cur_choice)
                in_choice = False
                cur_choice = None
                cur_option = None
                continue

            if stripped.startswith("- "):
                label_text = stripped[2:].strip()
                cur_option = {"label": label_text, "steps": []}
                assert cur_choice is not None
                cur_choice["options"].append(cur_option)
                continue

            if cur_option is None:
                raise ValueError(f"Line {lineno}: content inside @choice before any '- ' option")

            if stripped.startswith("@"):
                parts = stripped[1:].split(None, 1)
                cmd = parts[0].lower()
                rest = parts[1] if len(parts) > 1 else ""
                if cmd == "affection":
                    if "affection" not in cur_option:
                        pos, kw = _parse_kv_args(rest)
                        who = kw.get("who") or (pos[0] if len(pos) >= 1 else "")
                        delta = int(kw.get("delta") or (pos[1] if len(pos) >= 2 else "1"))
                        title = kw.get("title") or (pos[2] if len(pos) >= 3 else "")
                        desc = kw.get("desc") or (pos[3] if len(pos) >= 4 else "")
                        cur_option["affection"] = [who, delta, title, desc]
                    else:
                        cur_option["steps"].append(_parse_directive(cmd, rest, lineno))
                    continue
                if cmd == "goto":
                    pos, kw = _parse_kv_args(rest)
                    cur_option["goto"] = kw.get("target") or (pos[0] if pos else "")
                    continue
                cur_option["steps"].append(_parse_directive(cmd, rest, lineno))
                continue

            # Dialogue inside option
            m_say = SPEAKER_LINE_RE.match(stripped)
            if m_say:
                cur_option["steps"].append(
                    {"op": "say", "who": m_say.group(1), "text": m_say.group(2).strip()}
                )
            elif "||" in stripped:
                cur_option["steps"].append({"op": "say", "who": "narrator", "text": stripped})
            else:
                raise ValueError(f"Line {lineno}: unrecognized line inside @choice: {stripped}")
            continue

        # Outside choice block
        if stripped.startswith("@"):
            parts = stripped[1:].split(None, 1)
            cmd = parts[0].lower()
            rest = parts[1].strip() if len(parts) > 1 else ""

            if cmd in HEADER_KEYS:
                val: Any = rest
                if (len(rest) >= 2) and ((rest[0] == '"' and rest[-1] == '"') or (rest[0] == "'" and rest[-1] == "'")):
                    val = rest[1:-1]
                if cmd in INT_HEADER_KEYS:
                    val = int(val)
                header[cmd] = val
                continue

            if cmd == "choice":
                in_choice = True
                cur_choice = {"op": "choice", "options": []}
                cur_option = None
                continue

            script.append(_parse_directive(cmd, rest, lineno))
            continue

        # Dialogue line
        m_say = SPEAKER_LINE_RE.match(stripped)
        if m_say:
            script.append({"op": "say", "who": m_say.group(1), "text": m_say.group(2).strip()})
        elif "||" in stripped:
            script.append({"op": "say", "who": "narrator", "text": stripped})
        else:
            raise ValueError(f"Line {lineno}: unrecognized line: {stripped}")

    if in_choice:
        raise ValueError("Unclosed @choice block (missing @endchoice)")

    # Build top-level episode object in canonical key order
    ep_id = str(header.get("id") or "").strip()
    if not ep_id:
        raise ValueError("Missing required header '@id'")
    season = int(header.get("season", 2))
    episode = int(header.get("episode", 1))
    code = str(header.get("code") or f"S{season} · EP.{episode:02d}")
    title = str(header.get("title") or "").strip()
    if not title:
        raise ValueError("Missing required header '@title'")

    out: Dict[str, Any] = {
        "id": ep_id,
        "season": season,
        "episode": episode,
        "code": code,
        "title": title,
        "subtitle": str(header.get("subtitle") or ""),
        "synopsis": str(header.get("synopsis") or ""),
        "version": str(header.get("version") or "1.0.0"),
        "release_date": str(header.get("release_date") or time.strftime("%Y-%m-%d")),
    }
    if header.get("pack_type"):
        out["pack_type"] = str(header["pack_type"])
    out["script"] = script
    return out


def assign_immutable_step_ids(data: Dict[str, Any], prev_data: Optional[Dict[str, Any]] = None) -> Tuple[int, int]:
    """Assign stable step IDs (s001.., c001.., c001_o1_s01..).

    If prev_data is provided, existing step IDs matched by content are strictly preserved
    and never renumbered; newly inserted steps receive fresh unused IDs.
    Returns (preserved_count, newly_assigned_count).
    """
    prev_say_ids: Dict[Tuple[str, str], deque] = defaultdict(deque)
    prev_choice_ids: Dict[Tuple[str, ...], deque] = defaultdict(deque)
    prev_opt_say_ids: Dict[Tuple[str, str, str, str], deque] = defaultdict(deque)
    previous_options = {}

    def choice_key(step):
        labels = tuple(str(o.get("label", "")).strip() for o in (step.get("options") or []) if isinstance(o, dict))
        if not all(labels) or len(set(labels)) != len(labels):
            raise ValueError("选项文字重复或为空，无法确定旧分支对应关系")
        return tuple(sorted(labels))
    reserved_ids: set[str] = set()
    max_say = 0
    max_choice = 0

    if prev_data and isinstance(prev_data.get("script"), list):
        for step in prev_data["script"]:
            if not isinstance(step, dict):
                continue
            op = step.get("op")
            sid = str(step.get("id") or "").strip()
            if sid:
                reserved_ids.add(sid)
            if op == "say" and sid:
                prev_say_ids[(str(step.get("who", "")), str(step.get("text", "")))].append(sid)
                m = re.fullmatch(r"s(\d+)", sid)
                if m:
                    max_say = max(max_say, int(m.group(1)))
            elif op == "choice" and sid:
                opt_labels = choice_key(step)
                prev_choice_ids[opt_labels].append(sid)
                m = re.fullmatch(r"c(\d+)", sid)
                if m:
                    max_choice = max(max_choice, int(m.group(1)))
                for oidx, opt in enumerate(step.get("options") or [], start=1):
                    if not isinstance(opt, dict):
                        continue
                    label = str(opt.get("label", "")).strip()
                    if opt.get("id"):
                        previous_options[sid, label] = opt["id"]
                    for sub in opt.get("steps") or []:
                        if isinstance(sub, dict) and sub.get("op") == "say":
                            sub_id = str(sub.get("id") or "").strip()
                            if sub_id:
                                reserved_ids.add(sub_id)
                                prev_opt_say_ids[(sid, label, str(sub.get("who", "")), str(sub.get("text", "")))].append(
                                    sub_id
                                )

    used_ids: set[str] = set()
    preserved = 0
    created = 0
    next_say = max_say if prev_data else 0
    next_choice = max_choice if prev_data else 0

    for step in data.get("script") or []:
        if not isinstance(step, dict):
            continue
        op = step.get("op")
        if op == "say":
            key = (str(step.get("who", "")), str(step.get("text", "")))
            if prev_say_ids[key]:
                sid = prev_say_ids[key].popleft()
                step["id"] = sid
                used_ids.add(sid)
                preserved += 1
            else:
                while True:
                    next_say += 1
                    cand = f"s{next_say:03d}"
                    if cand not in used_ids and cand not in reserved_ids:
                        break
                step["id"] = cand
                used_ids.add(cand)
                created += 1
        elif op == "choice":
            opt_labels = choice_key(step)
            if prev_choice_ids[opt_labels]:
                cid = prev_choice_ids[opt_labels].popleft()
                step["id"] = cid
                used_ids.add(cid)
                preserved += 1
            else:
                while True:
                    next_choice += 1
                    cand = f"c{next_choice:03d}"
                    if cand not in used_ids and cand not in reserved_ids:
                        break
                step["id"] = cand
                used_ids.add(cand)
                created += 1
            cid = step["id"]
            for oidx, opt in enumerate(step.get("options") or [], start=1):
                if not isinstance(opt, dict):
                    continue
                label = str(opt.get("label", "")).strip()
                if (cid, label) in previous_options:
                    opt["id"] = previous_options[cid, label]
                local_seq = 0
                for sub in opt.get("steps") or []:
                    if isinstance(sub, dict) and sub.get("op") == "say":
                        skey = (cid, label, str(sub.get("who", "")), str(sub.get("text", "")))
                        if prev_opt_say_ids[skey]:
                            sub_id = prev_opt_say_ids[skey].popleft()
                            sub["id"] = sub_id
                            used_ids.add(sub_id)
                            preserved += 1
                        else:
                            while True:
                                local_seq += 1
                                cand = f"{cid}_o{oidx}_s{local_seq:02d}"
                                if cand not in used_ids and cand not in reserved_ids:
                                    break
                            sub["id"] = cand
                            used_ids.add(cand)
                            created += 1

    return preserved, created


def main() -> int:
    ap = argparse.ArgumentParser(description="Convert bilingual .vns/.txt script to OTA episode.json with immutable step IDs")
    ap.add_argument("input", help="Path to source script (.vns or .txt)")
    ap.add_argument("--out", "-o", help="Output JSON path (default: ota/source/<id>.json)")
    args = ap.parse_args()

    src_path = Path(args.input).resolve()
    if not src_path.is_file():
        raise SystemExit(f"[ERROR] 找不到剧本文件：{src_path}")

    data = parse_vns(src_path.read_text(encoding="utf-8"))

    if args.out:
        out_path = Path(args.out).resolve()
    else:
        project_root = Path(__file__).resolve().parent.parent
        out_path = project_root / "ota" / "source" / f"{data['id']}.json"

    prev_data = None
    if out_path.is_file():
        try:
            prev_data = json.loads(out_path.read_text(encoding="utf-8"))
        except Exception:
            prev_data = None

    preserved, created = assign_immutable_step_ids(data, prev_data)

    if isinstance(prev_data, dict):
        for meta_k in ("month", "month_label", "story_date", "tags", "recap_lines"):
            if meta_k not in data and prev_data.get(meta_k) is not None:
                data[meta_k] = prev_data[meta_k]

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # Quick summary
    say_total = sum(1 for s in data["script"] if s.get("op") == "say")
    choice_total = sum(1 for s in data["script"] if s.get("op") == "choice")
    opt_says = sum(
        sum(1 for sub in (opt.get("steps") or []) if sub.get("op") == "say")
        for s in data["script"]
        if s.get("op") == "choice"
        for opt in (s.get("options") or [])
    )
    print(f"[OK] Converted {src_path.name} -> {out_path}")
    print(f"     Episode : {data['id']} ({data['code']} · {data['title']})")
    print(f"     Steps   : {len(data['script'])} top ops | {say_total + opt_says} say lines ({choice_total} choices)")
    print(f"     Step IDs: preserved={preserved}, newly_assigned={created}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
