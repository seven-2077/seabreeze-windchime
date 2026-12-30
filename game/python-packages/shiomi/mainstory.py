"""本篇只从已知章节恢复。旧版只记录总好感时，按当时的结算规则核对。"""
import hashlib

HEROES = {"hina": "阳菜线", "shiori": "栞线", "honoka": "穗花线", "rion": "凛音线"}
ROUTES = {"main": "共通篇", **HEROES, "true_epilogue": "盛夏微光"}
ANCHORS = {"main": ["common_ch%02d" % i for i in range(1, 11)],
           "true_epilogue": ["true_epilogue_start"]}
for key in HEROES:
    ANCHORS[key] = ["route_" + key + "_start"] + ["reader_%s_%d" % (key, i) for i in range(2, 5)]
# 只读 1.0 的章节前缀，不从自定义存档标题或当时的场景猜测。
LEGACY = {"第%d章" % n: ("main", n - 1, delta)
          for n, delta in enumerate((0, 1, 0, 1, 1, 1, 0, 0, 2, 0), 1)}
for key, title in HEROES.items():
    for n, suffix in enumerate(("Ch.1", "Ch.2", "Ch.3", "Epilogue")):
        LEGACY[title + " " + suffix] = (key, n, int(n < 2))
LEGACY["True Epilogue"] = ("true_epilogue", 0, 0)


def identity(program, nodes):
    """源码相同但重新生成过 rpyc 的包可能拥有不同的匿名语句编号。"""
    digest = hashlib.sha256(program.encode("utf8"))
    names = sorted(repr(node.name) for node in nodes if isinstance(node.name, tuple))
    for name in names:
        digest.update(name.encode("utf8"))
        digest.update(b"\n")
    return program + "-" + digest.hexdigest()[:20]


def native_allowed(info, build):
    return (bool(build) and info.get("reader_build") == build
            and not info.get("reader_preview") and info.get("shiomi_kind") == "main"
            and info.get("reader_anchor") in ANCHORS.get(info.get("reader_route"), ()))


def legacy_chapter(data):
    chapter = str(data.get("current_chapter") or "")
    title = chapter.split("·", 1)[0].strip()
    route = data.get("active_route") or "main"
    if data.get("ota_in_episode") or title not in LEGACY or LEGACY[title][0] != route:
        raise ValueError("未能确定旧档的本篇章节")
    _, index, delta = LEGACY[title]
    values = data.get("affection")
    if not isinstance(values, dict) or set(values) != set(HEROES) or any(
            type(v) is not int or v < 0 for v in values.values()):
        raise ValueError("旧档好感信息不完整")
    total = sum(values.values())
    before = (0, 0, 1, 1, 2, 3, 4, 4, 4, 6)[index] if route == "main" else 6 + min(index, 2)
    if route != "true_epilogue" and total not in (before, before + delta):
        raise ValueError("无法核对旧档的选择结果")
    return route, {"chapter": chapter, "anchor": ANCHORS[route][index],
                   "variables": {"affection": dict(values), "credited": bool(delta and total > before)}}
