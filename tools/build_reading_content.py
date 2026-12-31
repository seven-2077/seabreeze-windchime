"""构建 v2 离线底本与同源的不可变剧集包。只生成本地文件，不联网发布。"""
from __future__ import annotations
import argparse
import io
import json
from pathlib import Path
import re
import sys
import zipfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "game/python-packages"))
from shiomi import content, library
from shiomi.ledger import atomic, digest, encode

OTA = ROOT / "ota"
CONTRACT = OTA / "reading_contract.json"
URL = "https://raw.githubusercontent.com/seven-2077/seabreeze-windchime/main/ota/v2/"


def read(path):
    return json.loads(path.read_text("utf8"))


def register_episode(reg, eid):
    """仅为首次增加的剧集分配旧选项映射，已发布剧集不按下标重新分配。"""
    src = read(OTA / "source" / (eid + ".json"))
    for step, _ in content.walk(src["script"]):
        if step["op"] == "choice":
            lookup = {}
            for n, opt in enumerate(step["options"], 1):
                key = content.label_key(opt)
                if not key or key in lookup:
                    raise ValueError("旧选项文案无法唯一识别 " + eid)
                lookup[key] = opt.get("id") or f"o{n:02d}"
            reg["choices"][eid + "/" + step["id"]] = lookup
        if step["op"] == "affection" and not step.get("id"):
            key = eid + "/" + digest(encode(step))[:18]
            values = reg["events"].setdefault(key, [])
            values.append(f"bond_{len(reg['events'])+1}_{len(values)}")


def seed_contract():
    """仅首版冻结映射一次。后续新增的选项由作者提供明确 ID。"""
    data = read(OTA / "manifest.json")
    reg = {"revision": 1, "story_order": [], "choices": {}, "events": {}}
    for meta in data["episodes"]:
        eid = meta["id"]
        reg["story_order"].append(eid)
        register_episode(reg, eid)
    with CONTRACT.open("x", encoding="utf8", newline="\n") as out:
        json.dump(reg, out, ensure_ascii=False, indent=2)
        out.write("\n")


def freeze_legacy_events():
    """一次性绑定 1.0.6 按序号生成的好感事件。今后修订稿件不重新编号。"""
    reg = read(CONTRACT)
    if "legacy_events" in reg:
        raise ValueError("历史事件已经冻结")
    ids = {}
    for eid in reg["story_order"]:
        src = read(OTA / "source" / (eid + ".json"))
        attach_ids(src, reg)
        for step, path in content.walk(src["script"]):
            if step["op"] != "affection":
                continue
            owner = src["script"]
            prefix = ""
            if path:
                choice, option = path[-1]
                prefix = f"{choice['id']}:{choice['options'].index(option)}/"
                owner = option["steps"]
            ids[eid + "/" + step["id"]] = prefix + "aff@" + str(owner.index(step))
    reg["legacy_events"] = ids
    atomic(CONTRACT, (json.dumps(reg, ensure_ascii=False, indent=2) + "\n").encode("utf8"))


def attach_ids(data, reg):
    used = {}
    eid = data["id"]
    for step, path in content.walk(data["script"]):
        if step["op"] == "choice":
            lookup = reg["choices"].get(eid + "/" + step["id"], {})
            for opt in step["options"]:
                fp = content.label_key(opt)
                oid = opt.get("id") or lookup.get(fp)
                if not oid or (fp in lookup and oid != lookup[fp]):
                    raise ValueError(f"{eid} 的选择 {step['id']} 需要确认永久选项 ID")
                opt["id"] = oid
                opt["legacy_fps"] = [k for k, val in lookup.items() if val == oid]
        if step["op"] == "affection" and not step.get("id"):
            key = eid + "/" + digest(encode(step))[:18]
            n = used.get(key, 0)
            if n >= len(reg["events"].get(key, [])):
                raise ValueError(eid + " 缺少好感事件 ID")
            step["id"] = reg["events"][key][n]
            used[key] = n + 1
        if step["op"] == "affection":
            previous = reg.get("legacy_events", {}).get(eid + "/" + step["id"])
            if previous:
                step["legacy_event"] = previous
    content.validate_episode(data)


# 旧稿一条 meta 有时描述整集行程。仅拆开跨场景的地点，不覆盖作者逐场指定的名称。
SCENE_PLACES = {
    "tram_interior":"汐见线电车", "tram_dusk":"汐见线电车", "slope_day":"碧海坡道", "slope_dusk":"碧海坡道",
    "classroom_day":"海风学园 · 教室", "corridor_sea_day":"海风学园 · 海景走廊",
    "library_day":"汐见书阁", "library_dusk":"汐见书阁", "library_rain":"汐见书阁",
    "cafe_day":"白帆咖啡屋", "cafe_dusk":"白帆咖啡屋", "cosmos_path_dusk":"秋樱坡道",
    "station_mall_day":"汐见站前商场", "station_platform_dusk":"汐见车站 · 站台",
    "station_rain":"临海无人站", "photo_shop_street_day":"潮音老照相馆", "shopping_street_day":"汐见海岸商店街",
    "school_gate_morning":"海风学园 · 校门", "school_gate_day":"海风学园 · 校门",
    "flower_terrace":"海风学园 · 玻璃花房", "slope_frost_morning":"碧海坡道",
    "library_sunbeam_1615":"汐见书阁", "library_late_autumn_warm":"汐见书阁",
    "station_first_snow":"汐见车站 · 站台", "library_winter_hearth":"汐见书阁",
    "slope_snow_evening":"碧海坡道", "cafe_winter_cocoa":"白帆咖啡屋",
    "music_room_winter_sun":"海风学园 · 音乐室",
    "arcade_gacha_corner":"站前商场 · 扭蛋角",
}


def attach_scene_locations(steps):
    group = []
    for step in [*steps, {"op":"meta"}]:
        if step["op"] == "meta":
            if len({x["name"] for x in group}) > 1:
                for scene in group:
                    if scene["name"] in SCENE_PLACES:
                        scene.setdefault("location", SCENE_PLACES[scene["name"]])
            group = []
        elif step["op"] == "bg":
            group.append(step)
        elif step["op"] == "choice":
            for opt in step.get("options", []):
                attach_scene_locations(opt.get("steps", []))


def make_package(raw):
    with io.BytesIO() as buf:
        with zipfile.ZipFile(buf, "w") as zipf:
            item = zipfile.ZipInfo("episode.json", (2026, 1, 1, 0, 0, 0))
            item.create_system = 0
            zipf.writestr(item, raw, compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
        return buf.getvalue()


def materialize(reg=None):
    classic = read(OTA / "manifest.json")
    if reg is None:
        reg = read(CONTRACT)
    data = {k: classic[k] for k in ("repo", "asset_packs", "voice_packs") if k in classic}
    for field in ("asset_packs", "voice_packs"):
        for item in data.get(field, ()):
            item.pop("mirrors", None)
            item.pop("fallback_urls", None)
    program = reg.get("program", {})
    data.update({k: v for k, v in program.items() if k.startswith("latest_apk_")})
    data.update(schema_version=2, revision=reg["revision"], story_order=reg["story_order"], episodes=[])
    original = {e["id"]: e for e in classic["episodes"]}
    files = {}
    for key in list(reg["story_order"]) + list(reg.get("extras", [])):
        eid = content.require_id(key)
        meta = {"id":eid, "kind":"story" if eid in reg["story_order"] else "extra",
                "min_reader":reg.get("minimums", {}).get(eid, 2),
                "depends":reg.get("dependencies", {}).get(eid, [])}
        data["episodes"].append(meta)
        if eid in reg.get("withdrawn", ()) or original.get(eid, {}).get("revoked"):
            meta.update(revoked=True, title=original.get(eid, {}).get("title", eid))
            continue
        episode = read(OTA / "source" / (eid + ".json"))
        for field in ("title", "episode", "season", "week", "version", "story_date", "month", "month_label",
                      "subtitle", "release_date", "synopsis", "recap_lines", "code", "tags"):
            value = episode.get(field) or original.get(eid, {}).get(field)
            if value is not None:
                meta[field] = value
        if not meta.get("title") or not meta.get("version"):
            raise ValueError("缺少剧集标题或版本 " + eid)
        if episode["id"] != eid:
            raise ValueError("源稿集号与清单不同 " + eid)
        attach_ids(episode, reg)
        attach_scene_locations(episode["script"])
        raw = encode(episode)
        payload = make_package(raw)
        sha = digest(payload)
        filename = f"{eid}-{sha[:20]}.zip"
        meta.update(sha256=sha, script_sha256=digest(raw), size_bytes=len(payload),
                    url=URL + "episodes/" + filename, fallback_urls=[])
        files[eid] = (raw, filename, payload)
    content.validate_manifest(data)
    return data, files


def code_identity(game):
    # Windows 和安卓采用同一份脚本摘要。换程序后旧现场降级至可重建的章节位置。
    sources = sorted(list(game.glob("*.rpy")) + list((game / "python-packages" / "shiomi").glob("*.py")))
    index = {p.relative_to(game).as_posix(): digest(p.read_bytes().replace(b"\r\n", b"\n")) for p in sources}
    return digest(encode(index))[:24]


def stamp_core(game):
    # 只给临时构建副本加标记。早期执行时逐一登记，装错脚本不能继续写正式档。
    if game.resolve() == (ROOT / "game").resolve():
        raise ValueError("不得向开发目录注入包体标记")
    core = {}
    for key in ("options", "definitions", "episode_player", "ota_updater", "screens"):
        path = game / (key + ".rpy")
        raw = path.read_bytes().replace(b"\r\n", b"\n")
        if b"_reader_marker.register_script(" in raw:
            raise ValueError("构建副本已注入过标记")
        marker = digest(raw)[:24]
        core[key] = marker
        with path.open("a", encoding="utf8", newline="\n") as out:
            out.write("\n\npython early:\n    import shiomi.runtime as _reader_marker\n"
                      f'    _reader_marker.register_script("{key}", "{marker}")\n')
    return core


def stage_base(dest, *, package=False, channel="source"):
    data, files = materialize()
    # 美术写入可由 renpy.file 访问的逻辑资源，首启无需解压复制。
    asset_map = {}
    for meta in data.get("asset_packs", ()):
        if meta.get("status") != "ready":
            continue
        key = content.require_id(meta["id"])
        raw = (OTA / "asset_packs" / (key + ".zip")).read_bytes()
        if digest(raw) != meta["sha256"] or len(raw) != meta["size_bytes"]:
            raise ValueError("美术包校验失败 " + key)
        paths = {}
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            for entry in library.pack_entries(z, "art"):
                name = entry.filename
                if any(name.casefold() in group for group in asset_map.values()):
                    raise ValueError("内置资源重名 " + name)
                target = dest / "art" / key / name
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(z.read(name))
                paths[name.lower()] = "reading_base/art/" + key + "/" + name
        asset_map[key] = paths
    for eid, (raw, _, _) in files.items():
        atomic(dest / "episodes" / (eid + ".json"), raw)
    atomic(dest / "assets.json", encode(asset_map))
    owner = dest.parent if (dest.parent / "options.rpy").is_file() else ROOT / "game"
    build = {"code_id":code_identity(owner), "channel":channel}
    if package:
        build["core"] = stamp_core(owner)
    atomic(dest / "build.json", encode(build))
    atomic(dest / "manifest.json", encode(data))
    return data


def verify_payload(archive, base, channel):
    """在最终成品上逐件核对目录、脚本和内置文件。桌面图像由 Ren'Py 归入 archive.rpa。"""
    android = channel.startswith("android")
    prefix = "assets/x-game/x-" if android else archive.namelist()[0].split("/")[0] + "/game/"
    build = read(base / "build.json")
    if (build.get("channel") != channel or set(build.get("core", ())) !=
            {"options", "definitions", "episode_player", "ota_updater", "screens"}):
        raise ValueError("渠道或核心脚本标记不符")
    files = {}
    for item in archive.infolist():
        if item.is_dir() or not item.filename.startswith(prefix):
            continue
        key = item.filename[len(prefix):]
        if android:
            key = key.replace("/x-", "/")
        if key in files:
            raise ValueError("成品有重名文件 " + key)
        files[key] = item
    for name in build["core"]:
        if name + ".rpyc" not in files:
            raise ValueError("成品缺少核心脚本 " + name)
    expected = {"reading_base/" + p.relative_to(base).as_posix(): p for p in base.rglob("*")
                if p.is_file() and (android or p.suffix == ".json")}
    if {name for name in files if name.startswith("reading_base/")} != set(expected):
        raise ValueError("离线底本出现遗漏或多余文件")
    for key, path in expected.items():
        if archive.read(files[key]) != path.read_bytes():
            raise ValueError("离线底本与构建副本不一致 " + key)
    print("成品与构建副本逐文件一致", channel, len(expected), "份，核心脚本齐全")


def prepare_program(fields, dest, *, dry_run=False):
    """单独更新程序发行信息。禁止把编辑中的剧集或资源变化混进程序修复。"""
    from check_android_upgrade import version_tuple
    if not fields or any(not k.startswith("latest_apk_") for k in fields):
        raise ValueError("程序字段无效")
    reg = read(CONTRACT)
    previous = read(dest / "manifest.json")
    current = {k: v for k, v in previous.items() if k.startswith("latest_apk_")}
    if current and fields != current:
        if version_tuple(fields.get("latest_apk_version", "")) <= version_tuple(current["latest_apk_version"]):
            raise ValueError("程序版本未递增，不能覆盖旧版安装包")
    reg["program"] = fields
    reg["revision"] = previous["revision"] + int(fields != current)
    data, files = materialize(reg)
    def content_only(obj):
        return {k: v for k, v in obj.items() if k != "revision" and not k.startswith("latest_apk_")}
    if content_only(data) != content_only(previous) or read(CONTRACT)["revision"] > reg["revision"]:
        raise ValueError("有尚未单独核验的内容变化，请先处理剧集或资源")
    return publish(dest, prepared=(data, files), reg=reg, dry_run=dry_run)


def prepare(targets, dest, *, extra=False, withdraw=False, dry_run=False):
    """将 v2 内容准备到本地。未选剧集如意外变化，阻止整批发布。"""
    keys = [content.require_id(e) for e in targets]
    if not keys or len(keys) != len(set(keys)) or (extra and withdraw):
        raise ValueError("发集目标无效")
    reg = read(CONTRACT)
    before = encode(reg)
    existing = set(reg["story_order"] + reg.get("extras", []))
    for eid in keys:
        if withdraw:
            if eid not in existing:
                raise ValueError("无法撤回未发布集 " + eid)
            if eid not in reg.setdefault("withdrawn", []):
                reg["withdrawn"].append(eid)
        elif eid not in existing:
            if extra:
                reg.setdefault("extras", []).append(eid)
            else:
                reg["story_order"].append(eid)
            register_episode(reg, eid)
        elif extra and eid not in reg.get("extras", ()):
            raise ValueError("正篇不能改为番外")
    data, files = materialize(reg)
    old_path = dest / "manifest.json"
    if old_path.exists():
        previous = read(old_path)
        latest = {x["id"]: x for x in data["episodes"]}
        for item in previous["episodes"]:
            if item["id"] not in keys and latest.get(item["id"]) != item:
                raise ValueError("存在未选中的剧集变化 " + item["id"])
        if data != previous:
            reg["revision"] = max(reg["revision"], previous["revision"] + 1)
            data["revision"] = reg["revision"]
    elif before != encode(reg):
        reg["revision"] += 1
        data["revision"] = reg["revision"]
    return publish(dest, prepared=(data, files), reg=reg, dry_run=dry_run)


def publish(dest, *, prepared=None, reg=None, dry_run=False):
    from shiomi.library import unpack
    data, files = prepared or materialize()
    path = dest / "manifest.json"
    if path.exists():
        previous = read(path)
        content.validate_manifest(data, previous)
        # 有历史来源时，阻止未说明的步骤和选项消失。
        aliases = (reg or read(CONTRACT)).get("retired", {})
        for meta in previous["episodes"]:
            eid = meta["id"]
            if eid not in files or meta.get("revoked"):
                continue
            old_path = dest / "episodes" / meta["url"].split("/")[-1]
            _, old = unpack(meta, old_path.read_bytes())
            def ids(ep):
                found = set()
                for step, _ in content.walk(ep["script"]):
                    if step.get("id"):
                        found.add(step["id"])
                        found.update(step["id"] + "/" + opt["id"] for opt in step.get("options", []))
                return found
            retired = ids(old) - ids(json.loads(files[eid][0]))
            if retired - set(aliases.get(eid, [])):
                raise ValueError("已发布的身份消失，需要标记回退到安全入口 " + eid)
    for row in data["episodes"]:
        if not row.get("revoked"):
            unpack(row, files[row["id"]][2])
    for _, filename, payload in files.values():
        out = dest / "episodes" / filename
        if out.exists() and out.read_bytes() != payload:
            raise ValueError("不可变剧集包内容冲突 " + filename)
        if dry_run:
            continue
        if not out.exists():
            atomic(out, payload)
        if out.read_bytes() != payload:
            raise ValueError("剧集包写入失败")
    if not dry_run:
        if reg is not None and reg != read(CONTRACT):
            atomic(CONTRACT, (json.dumps(reg, ensure_ascii=False, indent=2) + "\n").encode("utf8"))
        atomic(path, encode(data))
    return data


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--init-contract", action="store_true", help="首次建立历史身份，不覆盖已存在的文件")
    parser.add_argument("--freeze-legacy", action="store_true", help="首次迁移旧事件时使用一次")
    parser.add_argument("--base", type=Path, help="写入离线底本路径")
    parser.add_argument("--publish-dir", type=Path, help="写入本地待发布目录")
    args = parser.parse_args()
    if args.init_contract:
        seed_contract()
    if args.freeze_legacy:
        freeze_legacy_events()
    if args.base:
        stage_base(args.base)
    if args.publish_dir:
        publish(args.publish_dir)
    manifest, files = materialize()
    print("v2 目录修订", manifest["revision"], "正文包", len(files))
