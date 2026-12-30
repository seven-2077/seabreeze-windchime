"""玩家主动选择的跨安装阅读文件。只接受数据，不调用引擎读档或反序列化。"""
import json
import math
import re
import tempfile
from . import content, ledger, mainstory, runtime

LIMIT = 4 * 1024 * 1024
FORMAT = "shiomi-reading-1"


def check(condition):
    if not condition:
        raise ValueError("阅读文件内容不完整或版本不兼容")


def number(value, low=0):
    check(type(value) is int and low <= value <= 2**53 - 1)
    return value


def label(value):
    check(isinstance(value, str) and len(value) < 512 and not any(c in value for c in "{}[]\x00\r\n"))
    return value


def mapping(values, convert):
    check(isinstance(values, dict))
    return {content.require_id(key):convert(value) for key, value in values.items()}


def episode(row, replay=False):
    check(isinstance(row, dict))
    item = {"id":content.require_id(row["id"])}
    for k in ("title", "step_id", "updated_at", "scene_location", "scene_date", "scene_weather", "content_revision"):
        if row.get(k):
            item[k] = label(row[k])
    if item.get("step_id"):
        content.require_id(item["step_id"])
    if item.get("content_revision"):
        check(re.fullmatch("[a-f0-9]{64}", item["content_revision"]))
    for k in ("idx", "total", "scene_idx", "scene_total"):
        if k in row:
            item[k] = number(row[k])
    if "ts" in row:
        check(type(row["ts"]) in (float, int) and math.isfinite(row["ts"]) and row["ts"] >= 0)
        item["ts"] = row["ts"]
    check(type(row.get("completed", False)) is bool)
    item["completed"] = row.get("completed", False)
    item["choice_history"] = mapping(row.get("choice_history", {}), number)
    item["choice_fps"] = mapping(row.get("choice_fps", {}), label)
    item["option_ids"] = mapping(row.get("option_ids", {}), content.require_id)
    item["affection_applied"] = mapping(row.get("affection_applied", {}), lambda v: number(v, -1000000))
    events = row.get("applied_affection_ids", [])
    check(isinstance(events, list))
    item["applied_affection_ids"] = [label(s) for s in events]
    item["branch_path"] = []
    for src in row.get("branch_path", []):
        check(isinstance(src, dict))
        frame = {"choice_key":content.require_id(src["choice_key"]),
                 "option_idx":number(src["option_idx"]), "sub_pc":number(src.get("sub_pc", 0))}
        if src.get("sub_step_id"):
            frame["sub_step_id"] = content.require_id(src["sub_step_id"])
        if src.get("option_fp"):
            frame["option_fp"] = label(src["option_fp"])
        item["branch_path"].append(frame)
    if not replay and row.get("legacy_replay"):
        item["legacy_replay"] = episode(row["legacy_replay"], True)
        check(item["legacy_replay"]["id"] == item["id"])
    return item


def project(source, unlocks):
    ledger.validate(source)
    check(source["route"] in mainstory.ROUTES and isinstance(unlocks, dict))
    state = ledger.from_legacy({}, {})
    for k in ("focus", "route", "serial", "revision"):
        state[k] = source[k]
    number(state["revision"])
    state["episodes"] = mapping(source["episodes"], episode)
    check(not state["serial"] or state["serial"] in state["episodes"])
    for name, row in source["routes"].items():
        if row.get("anchor") not in mainstory.ANCHORS.get(name, ()):
            raise ledger.Damaged("请先确认本篇的旧章节位置，再另存阅读记录。")
        meta = row.get("variables", {})
        check(isinstance(meta, dict))
        scores = mapping(meta.get("affection", {}), lambda v: number(v, -1000000))
        # 导入时绝不匹配另一安装的原生槽位，避免同修订号或同名手动档串线。
        state["routes"][name] = {"anchor":row["anchor"], "chapter":label(row.get("chapter", "")),
            "revision":-1, "finished":bool(row.get("finished")),
            "variables":{"affection":scores, "credited":bool(meta.get("credited")), "hud":True}}
    check(state["focus"] not in ("main", "ending") or state["route"] in state["routes"])
    for key in runtime.SET_FIELDS:
        items = unlocks.get(key, [])
        check(isinstance(items, list))
        state["unlocks"][key] = sorted({label(item) for item in items})
    for key in runtime.ENDINGS:
        if unlocks.get(key) is True:
            state["unlocks"][key] = True
    return ledger.validate(state)


def dump(book, unlocks):
    data = project(book, unlocks)
    raw = json.dumps({"format":FORMAT, "book":data, "checksum":ledger.digest(ledger.encode(data))},
                     separators=(",", ":"), ensure_ascii=True, allow_nan=False)
    check(len(raw) <= LIMIT)
    return raw


def load(raw):
    check(isinstance(raw, str) and 0 < len(raw) <= LIMIT and raw.isascii())
    try:
        doc = json.loads(raw)
        check(isinstance(doc, dict) and doc.get("format") == FORMAT)
        book = doc["book"]
        check(doc["checksum"] == ledger.digest(ledger.encode(book)))
        clean = project(book, book["unlocks"])
        check(clean == book)
        return clean
    except (KeyError, TypeError, RecursionError, OverflowError) as exc:
        raise ValueError("阅读文件结构异常") from exc


def apply(root, current, incoming, unlocks, expected):
    """点击确认时再次检查本机位置，保留历史副本并一次切换两代记录。"""
    if current.data["revision"] != expected or ledger.Ledger(root).data != current.data:
        raise ledger.Conflict("本机进度发生变化，请重新选择文件。")
    data = project(incoming, incoming["unlocks"])
    merged = data["unlocks"]
    for other in (current.data.get("unlocks", {}), unlocks):
        for key in runtime.SET_FIELDS:
            merged[key] = sorted(set(merged[key]) | set(other.get(key, [])))
        for key in runtime.ENDINGS:
            if other.get(key):
                merged[key] = True
    with tempfile.TemporaryDirectory(dir=root, prefix=".reading-file-") as folder:
        staging = ledger.Ledger(folder)
        staging.commit(_after=expected, **data)
        ledger.install_backup(root, folder)
    return ledger.Ledger(root)
