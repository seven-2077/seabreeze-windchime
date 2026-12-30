"""独立于存档格式的连载身份、历史位置转换及目录检查。"""
import hashlib
import re
import math
from copy import deepcopy


def label_key(option):
    text = str(option.get("label") or option.get("text") or "").strip()
    return "lbl:" + hashlib.sha1(text.encode("utf8")).hexdigest()[:12] if text else ""


def fingerprint(option):
    return "id:" + str(option["id"]) if option.get("id") else label_key(option)


def match(options, fp):
    if not fp:
        return -1
    hits = [i for i, item in enumerate(options)
            if fp == fingerprint(item) or fp == label_key(item) or fp in (item.get("legacy_fps") or [])]
    return hits[0] if len(hits) == 1 else -1


def walk(steps, path=()):
    for step in steps:
        yield step, path
        if step.get("op") == "choice":
            for opt in step.get("options", ()):
                yield from walk(opt.get("steps") or (), path + ((step, opt),))


def branch_sentence(episode, frames):
    """按稳定 ID 找到分支，只数对白，避免立绘切换等演出步骤干扰位置比较。"""
    if not frames or not episode or not frames[-1].get("sub_step_id"):
        return None
    key = frames[-1]["sub_step_id"]
    for step, parents in walk(episode["script"]):
        if step.get("id") != key or step.get("op") != "say" or len(parents) != len(frames):
            continue
        path = []
        for frame, (choice, option) in zip(frames, parents):
            if frame.get("choice_key") != choice.get("id"):
                return None
            path.append(str(choice["options"].index(option) + 1))
        count = 0
        for child in parents[-1][1]["steps"]:
            if child.get("op") == "say":
                count += 1
            if child.get("id") == key:
                return ".".join(path), count
    return None


def rebind(saved, episode):
    """迁移旧选项和嵌套路径。需要回到选择前时只重建可信前缀的分数。"""
    row = deepcopy(dict(saved))
    if row.get("completed"):
        return row, ""
    steps = episode["script"]
    all_steps = {s["id"]: (s, path) for s, path in walk(steps) if s.get("id")}
    history = row.get("choice_history") or {}
    options = row.get("option_ids") or {}
    fps = row.get("choice_fps") or {}
    frames = row.get("branch_path") or []
    order = {k: n for n, k in enumerate(all_steps)}
    mapped, ids, mapped_fps, events = {}, {}, {}, {}
    for sid, (step, _) in all_steps.items():
        if step.get("op") == "affection" and step.get("legacy_event"):
            events[step["legacy_event"]] = sid
    issue = None
    for key in sorted(set(history) | set(options), key=lambda x: order.get(x, -1)):
        node, _ = all_steps.get(key, ({}, ()))
        opts = node.get("options") or []
        index = match(opts, "id:" + options[key] if options.get(key) else fps.get(key))
        if index < 0:
            issue = key
            break
        opt = opts[index]
        mapped[key], mapped_fps[key] = index, fingerprint(opt)
        if opt.get("id"):
            ids[key] = opt["id"]
            events["choice_aff@{}:{}".format(key, history.get(key))] = "choice_aff@{}:{}".format(key, opt["id"])

    def stop_at(key):
        # 无法确定旧步骤时退到本集开头。嵌套选择以外层入口为安全边界。
        node, parents = all_steps.get(key, ({}, ()))
        if parents:
            node = parents[0][0]
        target = node.get("id", "")
        limit = order.get(target, -1)
        keep = {k for k in mapped if order.get(k, -1) < limit}
        row.update(step_id=target, idx=1, branch_path=[], completed=False,
                   choice_history={k: mapped[k] for k in keep},
                   choice_fps={k: mapped_fps[k] for k in keep},
                   option_ids={k: ids[k] for k in keep if k in ids},
                   applied_affection_ids=[], affection_applied={})
        def add_event(event_id, entry):
            if not entry:
                return
            if isinstance(entry, dict):
                who, delta = entry.get("who"), entry.get("delta", 1)
            else:
                who, delta = entry[:2]
            if who and event_id not in row["applied_affection_ids"]:
                row["applied_affection_ids"].append(event_id)
                current = row["affection_applied"]
                current[who] = current.get(who, 0) + int(delta)
        for step, path in walk(steps):
            if not target or step is node:
                break
            if any(s["id"] not in keep or s["options"][mapped[s["id"]]] is not o for s, o in path):
                continue
            sid = step.get("id")
            if step.get("op") == "choice" and sid in keep:
                selected = step["options"][mapped[sid]]
                add_event("choice_aff@{}:{}".format(sid, selected.get("id", mapped[sid])), selected.get("affection"))
            elif step.get("op") == "affection" and sid:
                add_event(sid, step)
        return row, "故事内容已调整，已回到可确认的选择前。" if target else "原位置已变动，已保留旧记录，请从本集开头确认。"

    if issue is not None:
        return stop_at(issue)
    root = row.get("step_id")
    if root and root not in {s.get("id") for s in steps}:
        return stop_at("")
    current = root
    for frame in frames:
        key = frame.get("choice_key") or current
        if current != key or key not in mapped:
            return stop_at(key)
        frame["option_idx"], frame["option_fp"] = mapped[key], mapped_fps[key]
        subs = all_steps[key][0]["options"][mapped[key]].get("steps") or []
        current = frame.get("sub_step_id")
        if current and current not in {s.get("id") for s in subs}:
            return stop_at(key)
        if not current and frame.get("sub_pc", 0):
            return stop_at(key)
    row.update(option_ids=ids, choice_history=mapped, choice_fps=mapped_fps, branch_path=frames,
               applied_affection_ids=[events.get(k, k) for k in row.get("applied_affection_ids", ())])
    return row, ""


ID = re.compile(r"[a-zA-Z0-9_-]{1,100}\Z")
READER = 2
OPERATIONS = {
    "bg", "show", "hide", "cg", "bgm", "sfx", "meta", "pause", "say", "choice",
    "affection", "ending", "label", "goto", "voice",
}


def require_id(value):
    if not isinstance(value, str) or not ID.fullmatch(value):
        raise ValueError("缺少永久 ID 或含不支持的字符")
    return value


def validate_episode(episode):
    if not isinstance(episode, dict):
        raise ValueError("单集内容类型错误")
    require_id(episode.get("id"))
    steps = episode.get("script")
    if not isinstance(steps, list) or not steps:
        raise ValueError("没有可阅读的正文")
    labels = {}
    for index, step in enumerate(steps):
        if not isinstance(step, dict):
            raise ValueError("剧情步骤格式不正确")
        if step.get("op") == "label":
            name = require_id(step.get("name"))
            if name in labels:
                raise ValueError("跳转目标重复")
            labels[name] = index
    seen = set()
    index = -1
    for step, path in walk(steps):
        if not isinstance(step, dict):
            raise ValueError("分支步骤格式不正确")
        if not path:
            index += 1
        op = step.get("op")
        if op not in OPERATIONS or len(path) > 12:
            raise ValueError("内容指令或嵌套层级超出当前版本支持范围")
        required = {"say": "text", "bg": "name", "cg": "name", "sfx": "name", "bgm": "name",
                    "show": "who", "hide": "who", "voice": "file", "affection": "who"}.get(op)
        if required and (not isinstance(step.get(required), str) or not step[required].strip()):
            raise ValueError("指令缺少有效内容 " + op)
        if op == "meta" and any(not isinstance(step.get(k, ""), str) for k in ("date", "location", "weather")):
            raise ValueError("场景信息必须是文字")
        for field in ("sec", "fadein", "fadeout"):
            if field in step:
                value = step[field]
                if type(value) not in (float, int) or not math.isfinite(value) or value < 0:
                    raise ValueError("演出时长无效")
        if op == "affection" and type(step.get("delta")) is not int:
            raise ValueError("好感变化值必须为整数")
        if op == "goto" and (path or labels.get(step.get("target"), -1) <= index):
            raise ValueError("仅允许向后文已知位置跳转")
        if path and op == "label":
            raise ValueError("分支内部不支持标签")
        if step.get("id") or op in ("say", "choice", "affection"):
            sid = require_id(step.get("id"))
            if sid in seen:
                raise ValueError("本集存在重复步骤 " + sid)
            seen.add(sid)
        if op == "choice":
            opts = step.get("options")
            if not isinstance(opts, list) or not opts:
                raise ValueError("选择缺少选项")
            if not all(isinstance(opt, dict) for opt in opts):
                raise ValueError("选项格式不正确")
            if len({require_id(opt.get("id")) for opt in opts}) != len(opts):
                raise ValueError("选项 ID 重复")
            for opt in opts:
                if opt.get("goto") and (path or labels.get(opt["goto"], -1) <= index):
                    raise ValueError("选项跳转目标不存在或会导致循环")
                if not isinstance(opt.get("label"), str) or not opt["label"].strip() or not isinstance(opt.get("steps", []), list):
                    raise ValueError("选项信息不完整")
    return episode


def validate_pack(meta):
    if not isinstance(meta, dict):
        raise ValueError("资源条目无效")
    key = require_id(meta.get("id"))
    status = meta.get("status")
    if meta.get("mirrors") or meta.get("fallback_urls"):
        raise ValueError("资源下载线路由程序统一选择")
    if status == "coming_soon":
        if meta.get("url") or meta.get("size_bytes") or meta.get("sha256"):
            raise ValueError("预告资源不能下载")
        return
    prefix = "https://github.com/seven-2077/seabreeze-windchime/releases/download/"
    if (status != "ready" or not isinstance(meta.get("url"), str)
            or not re.fullmatch(re.escape(prefix) + r"[\w.-]+/[\w.-]+\.zip", meta["url"])
            or not re.fullmatch(r"[a-f0-9]{64}", str(meta.get("sha256") or ""))
            or type(meta.get("size_bytes")) is not int or not 0 < meta["size_bytes"] <= 1024 ** 3):
        raise ValueError("资源来源、摘要或体积无效 " + key)
    return key


def validate_packs(data, previous):
    ready = set()
    for field in ("asset_packs", "voice_packs"):
        items = data.get(field, [])
        if not isinstance(items, list):
            raise ValueError("资源目录不完整")
        current = {}
        for meta in items:
            key = validate_pack(meta)
            if meta["id"].casefold() in current:
                raise ValueError("资源包编号重复")
            current[meta["id"].casefold()] = meta
            if key and field == "asset_packs":
                ready.add(key)
        for old in (previous or {}).get(field, ()):
            if old.get("status") != "ready":
                continue
            row = current.get(old["id"].casefold(), {})
            if any(row.get(k) != old[k] for k in ("id", "sha256", "size_bytes")):
                raise ValueError("请为新资源另设编号，已发布的资源不能替换或删除")
    return ready


def validate_manifest(data, previous=None):
    """接受一份完整静态目录。无论包大小与上线时间，必须能解释每一个已发布集。"""
    if (not isinstance(data, dict) or data.get("schema_version") != 2 or data.get("month_indexes")
            or data.get("ui_hotpatch") or type(data.get("revision")) is not int or data["revision"] <= 0):
        raise ValueError("目录版本不受支持或目录不完整")
    if any(k.startswith("latest_apk_") for k in data):
        version = data.get("latest_apk_version")
        prefix = "https://github.com/seven-2077/seabreeze-windchime/releases/download/v"
        url = data.get("latest_apk_url")
        size = data.get("latest_apk_size_bytes")
        if (not isinstance(version, str) or not re.fullmatch(r"[0-9]+(?:\.[0-9]+){2,3}", version)
                or not isinstance(url, str) or not re.fullmatch(re.escape(prefix + version + "/") + r"[a-zA-Z0-9_.-]+\.apk", url)
                or type(size) is not int or size <= 0 or data.get("latest_apk_mirrors")
                or not re.fullmatch(r"[a-f0-9]{64}", str(data.get("latest_apk_sha256") or ""))
                or type(data.get("latest_apk_size_mb", 0)) is not int
                or not isinstance(data.get("latest_apk_notes", ""), str)):
            raise ValueError("程序更新必须指向本项目对应版本的正式安装包，并附完整大小和摘要")
    order, entries = data.get("story_order"), data.get("episodes")
    if not isinstance(order, list) or not order or not isinstance(entries, list):
        raise ValueError("缺少完整的正篇目录")
    items = {}
    ready = validate_packs(data, previous)
    for ep in entries:
        if not isinstance(ep, dict):
            raise ValueError("剧集条目无效")
        key = require_id(ep.get("id"))
        if key in items or ep.get("kind") not in ("story", "extra"):
            raise ValueError("剧集身份不唯一")
        if type(ep.get("min_reader", 1)) is not int or ep.get("min_reader", 1) < 1:
            raise ValueError("阅读器版本不明确")
        if type(ep.get("revoked", False)) is not bool or ep.get("parts"):
            raise ValueError("剧集状态无效或不支持分卷")
        if not ep.get("revoked"):
            deps = ep.get("depends", [])
            if not isinstance(deps, list) or any(not isinstance(x, str) or x not in ready for x in deps):
                raise ValueError("所需资源未就绪")
            if not re.fullmatch(r"[a-f0-9]{64}", ep.get("script_sha256", "")):
                raise ValueError("正文缺少摘要")
            url = ep.get("url") or ""
            if not re.fullmatch(r"[a-f0-9]{64}", ep.get("sha256", "")) or not (
                    type(ep.get("size_bytes")) is int and 0 < ep["size_bytes"] <= 64 * 1024 * 1024):
                raise ValueError("剧集缺少摘要或体积无效")
            if ep.get("fallback_urls") or not url.startswith(("https://raw.githubusercontent.com/seven-2077/seabreeze-windchime/",
                                   "https://github.com/seven-2077/seabreeze-windchime/releases/")):
                raise ValueError("剧集来源未获认可")
        items[key] = ep
    if len(order) != len(set(order)) or set(order) != {k for k, e in items.items() if e["kind"] == "story"}:
        raise ValueError("正篇序列缺失或重复")
    if previous:
        rev = previous["revision"]
        if data["revision"] < rev or (data["revision"] == rev and data != previous):
            raise ValueError("更新目录过旧或同号内容不一致")
        old_order = previous["story_order"]
        if order[:len(old_order)] != old_order:
            raise ValueError("既有正篇顺序改变")
        for old in previous["episodes"]:
            new = items.get(old["id"])
            if not new or new["kind"] != old["kind"] or (old.get("revoked") and not new.get("revoked")):
                raise ValueError("目录缺集或重新启用了撤回内容")
    return data
