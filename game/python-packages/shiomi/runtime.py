"""进程内阅读状态。这里的对象不进入 Ren'Py 回退栈或手动存档。"""
from pathlib import Path
import json
import os
from . import ledger, content, library, mainstory

db = None
blocked = ""
notice = ""
candidates = []
selector = None
base = {}
assets = {}
media = {"art": {}, "voice": {}}
active_media = {}
catalog = None
last_synced = False
next_tick = 0.0
save_error = ""
preview = False
active_build = ""
channel = "source"
loaded_scripts = {}
load_info = None
anchor_request = None
restoring_main = False
display_place = (None, "")
auto_flags = None
pending = None
document_pending = False
store_schema = 0
session_id = 0
shelf = None
listings = {}
retired = set()


def stop_writes(engine, message):
    global blocked
    blocked = message
    engine.persistent.should_save_persistent = False
    engine.config.save_persistent = False
    engine.config.has_autosave = False
    engine.config.save_on_mobile_background = False


def select_root(index):
    if selector is None or not candidates:
        raise ValueError("没有可供选择的存档来源")
    ledger.choose_root(candidates, index)
    ledger.atomic(selector, ledger.encode({"root": index}))


def recover_empty_settings(engine, root):
    """安卓异常关机可能留下空设置。只读本机原始快照，不从外部文件加载引擎对象。"""
    global notice
    ledger.snapshot(root, "empty-settings")
    folder = root / "reading-backups"
    history = [p for p in folder.glob("legacy-*") if p.is_dir() and not p.is_symlink()]
    for archive in sorted(history, key=lambda p:p.stat().st_mtime, reverse=True):
        manifest = archive / "checksums.json"
        try:
            if manifest.is_symlink():
                continue
            sums = json.loads(manifest.read_bytes())
            if not isinstance(sums, dict) or archive.name != "legacy-" + ledger.digest(ledger.encode(sums))[:24]:
                continue
        except (ValueError, OSError):
            continue
        for key in ("persistent.new", "persistent"):
            file = archive / key
            if not file.is_file() or file.is_symlink():
                continue
            raw = file.read_bytes()
            if not raw or ledger.digest(raw) != sums.get(key):
                continue
            obj = engine.persistent.load(str(file))
            if obj is None:
                continue
            if int(getattr(obj, "save_schema", 0) or 0) > ledger.LEGACY_MAX:
                raise ledger.Newer("原设置来自较新版本，请更新应用。")
            ledger.atomic(root / "persistent", raw)
            notice = "上次设置写入中断。已从升级前副本取回设置，阅读位置不变。"
            return
    notice = "设置文件为空。已保留原件，按阅读记录恢复进度和收藏，部分设置需重选。"


def before_persistent(engine):
    """8.5.3 的 persistent.init 在 upgrade_all_savefiles 和所有 init 块之前调用。"""
    global candidates, selector, notice, store_schema
    cfg = engine.config
    root = Path(cfg.savedir)
    if engine.android:
        paths = [Path(os.environ["ANDROID_OLD_PUBLIC"]) / "game/saves",
                 Path(os.environ["ANDROID_PRIVATE"]) / "saves",
                 Path(os.environ["ANDROID_PUBLIC"]) / "saves"]
        selector = Path(os.environ["ANDROID_PUBLIC"]) / "reading-source.json"
        selection = json.loads(selector.read_bytes())["root"] if selector.is_file() else None
        if selection is not None and (type(selection) is not int or selection not in range(len(paths))
                                      or not ledger.player_files(paths[selection])):
            raise ledger.Damaged("已选择的存档目录暂不可用，请先恢复存储访问。")
        try:
            root = ledger.choose_root(paths, selection)
        except ledger.Conflict:
            candidates = paths
            raise
        cfg.savedir = str(root)
    ledger.recover_import(root)
    old = ledger.Ledger(root)
    sources = [root]
    if not engine.mobile and not engine.macapp:
        secondary = Path(cfg.gamedir) / "saves"
        if secondary != root and secondary.is_dir():
            sources.append(secondary)
    for path in sources:
        existing = [path / name for name in ("persistent.new", "persistent") if (path / name).is_file()]
        valid = False
        for raw in existing:
            record = engine.persistent.load(str(raw))
            if record is None:
                continue
            version = int(getattr(record, "save_schema", 0) or 0)
            if version > ledger.LEGACY_MAX:
                raise ledger.Newer("这份存档来自较新版本。请更新应用后继续。")
            store_schema = max(store_schema, version)
            valid = True
        if existing and not valid:
            if engine.android and old.index is not None and all(f.stat().st_size == 0 for f in existing):
                recover_empty_settings(engine, path)
            else:
                raise ledger.Damaged("无法验证原存档，已暂停写入。请检查备份。")
        if old.index is None:
            ledger.snapshot(path)


def install_guard(engine):
    original = engine.persistent.init
    if getattr(original, "_shiomi_guard", False):
        return

    def guarded():
        try:
            before_persistent(engine)
        except (OSError, ValueError, TypeError, KeyError) as exc:
            reason = str(exc) if isinstance(exc, (ledger.Damaged, ledger.Conflict, ledger.Newer)) else (
                "无法读取或备份原记录，请确认存储权限与可用空间后重新启动。")
            stop_writes(engine, reason)
        return original()

    guarded._shiomi_guard = True
    engine.persistent.init = guarded
    upgrade = engine.savetoken.upgrade_all_savefiles

    def checked_upgrade():
        if not blocked:
            upgrade()
    engine.savetoken.upgrade_all_savefiles = checked_upgrade


def media_dir(kind, key):
    return shelf.root.parent / "reading-packs" / kind / content.require_id(key)


def media_index(kind):
    # 每集进入时保留本次索引。包可以同时下载，不能替换正在阅读的文件。
    index = {}
    for group in media[kind].values():
        for rel, path in group.items():
            index.setdefault(rel, path)
    return index


def install_media(pack_id, source, expected_sha, kind):
    field = {"art": "asset_packs", "voice": "voice_packs"}[kind]
    row = next((m for m in catalog.get(field, ()) if m["id"] == pack_id), None)
    if not row or row.get("sha256") != expected_sha or (kind == "art" and pack_id in assets):
        raise ValueError("资源目录已经变化，请刷新")
    path = media_dir(kind, pack_id)
    index = library.install_pack(row, source, path, kind)
    media[kind] = dict(media[kind], **{pack_id: index})
    return str(path), row["sha256"], len(index)


def refresh_media():
    global active_media
    active_media = {}
    for kind, field in (("art", "asset_packs"), ("voice", "voice_packs")):
        sets = dict(assets) if kind == "art" else {}
        for row in catalog.get(field, ()):
            key = row["id"]
            if key in sets or row["status"] != "ready":
                continue
            group = library.pack_index(row, media_dir(kind, key), kind)
            if group:
                sets[key] = group
        media[kind] = sets


def register_script(key, marker):
    previous = loaded_scripts.get(key, marker)
    loaded_scripts[key] = marker if previous == marker else None


def verify_scripts(expected, actual):
    if (not isinstance(expected, dict) or expected != actual or len(expected) != 5 or not all(expected.values())):
        raise ValueError("程序文件与安装包不一致，保留原记录")
    print("SHIOMI_CORE " + " ".join(k + "=" + v for k, v in sorted(actual.items())), flush=True)


def load_base(engine):
    global assets, base, catalog, retired, shelf, listings, notice, active_build, channel
    def read(name):
        with engine.file("reading_base/" + name) as fp:
            return json.loads(fp.read().decode("utf8"))
    if not engine.loadable("reading_base/manifest.json"):
        if loaded_scripts:
            raise ledger.Damaged("安装包缺少随包目录，请保留原档并覆盖安装完整包。")
        return
    data = content.validate_manifest(read("manifest.json"))
    build = read("build.json")
    channel = build.get("channel", "source")
    if "core" in build or loaded_scripts:
        verify_scripts(build.get("core"), loaded_scripts)
    active_build = mainstory.identity(engine.config.version + "-" + build["code_id"],
                                     engine.game.script.namemap.values())
    base = {e["id"]: e for e in data["episodes"] if not e.get("revoked")}
    assets = read("assets.json")
    root = Path(engine.config.savedir)
    saved = root / "reading-catalog.json"
    pending = root / "reading-revoked.json"
    retired = set(json.loads(pending.read_bytes())) if pending.is_file() else set()
    if saved.is_file():
        try:
            previous = content.validate_manifest(json.loads(saved.read_bytes()))
            if previous["revision"] >= data["revision"]:
                data = content.validate_manifest(previous, data)
            else:
                content.validate_manifest(data, previous)
        except (OSError, TypeError, KeyError, AttributeError, ValueError):
            notice = "本地目录未通过校验，暂用随包内容。联网后可重新检查。"
    retired.update(e["id"] for e in data["episodes"] if e.get("revoked"))
    catalog = data
    shelf = library.Shelf(root / "reading-content")
    listings = {e["id"]: e for e in data["episodes"]}
    refresh_media()


def accept_catalog(engine, data):
    global catalog, last_synced, retired, listings
    content.validate_manifest(data, catalog)
    root = Path(engine.config.savedir)
    revoked = {e["id"] for e in data["episodes"] if e.get("revoked")} | retired
    # 先记撤回。即使随后目录写入失败，也不能重新从底本打开已知失效的内容。
    if revoked != retired:
        ledger.atomic(root / "reading-revoked.json", ledger.encode(sorted(revoked)))
        retired = revoked
    if data != catalog:
        ledger.atomic(root / "reading-catalog.json", ledger.encode(data))
        listings = {e["id"]: e for e in data["episodes"]}
        catalog = data
    last_synced = True


def installed(eid, pin=""):
    if eid in retired or not shelf:
        return None
    return shelf.pick(listings.get(eid), base.get(eid), pin=pin)


def open_book(engine, persistent, main):
    global db, notice, active_build
    root = Path(engine.config.savedir)
    book = ledger.Ledger(root)
    if book.index is None:
        history = dict(persistent.ota_checkpoints or {})
        history.update(persistent.ota_progress or {})
        recent = persistent.ota_latest_checkpoint or {}
        if recent.get("id"):
            history.setdefault(recent["id"], recent)
        seen = [k for k, v in (persistent.installed_episodes or {}).items() if v.get("watched")]
        original = ledger.from_legacy(history, main, store_schema, watched=seen)
        original["unlocks"] = make_unlocks(persistent)
        original["legacy_digest"] = ledger.digest(ledger.encode(original))
        book.commit(**original)
        if ledger.Ledger(root).data != book.data:
            raise ledger.Damaged("迁移复核失败，已保留原件。")
    if book.degraded:
        notice = "一个进度文件无法读取，已回到上一份完整记录。"
    db = book
    if not active_build:
        active_build = engine.config.version
    sync_progress(persistent)


SET_FIELDS = ("unlocked_cgs", "unlocked_bgm", "unlocked_journal_stamps", "unlocked_journal_bookmarks")
ENDINGS = ("clear_hina", "clear_shiori", "clear_honoka", "clear_rion", "seen_true_epilogue")


def sync_progress(persistent):
    if not db:
        return
    data = db.data
    persistent.ota_progress = dict(data["episodes"])
    persistent.ota_latest_checkpoint = data["episodes"].get(data["serial"])
    for kind in SET_FIELDS:
        previous = set(getattr(persistent, kind, ()) or ())
        previous.update(data.get("unlocks", {}).get(kind, ()))
        if previous != getattr(persistent, kind, None):
            setattr(persistent, kind, previous)
    for key in ENDINGS:
        if data.get("unlocks", {}).get(key):
            setattr(persistent, key, True)


def make_unlocks(persistent, previous=None):
    previous = previous or {}
    result = {key: sorted(set(getattr(persistent, key, ()) or ()) | set(previous.get(key, ())))
              for key in SET_FIELDS}
    result.update({k: True for k in ENDINGS if getattr(persistent, k, False) or previous.get(k)})
    return result


def prepare_restore(incoming, persistent, saved):
    if incoming.degraded or incoming.index is None:
        raise ledger.Damaged("备份中的阅读记录不完整")
    merged = make_unlocks(saved, make_unlocks(persistent, incoming.data.get("unlocks")))
    quotes = []
    seen = set()
    for source in (persistent, saved):
        for item in getattr(source, "favorite_quotes", []) or []:
            if isinstance(item, dict):
                key = item.get("who"), item.get("raw")
                if key not in seen:
                    seen.add(key)
                    quotes.append(dict(item))
    incoming.commit(_after=db.data["revision"], unlocks=merged, restored_quotes=quotes)


def finish_restore(engine, persistent):
    # 阅读记录和引擎设置分别写入。若在两次写入之间断电，下次启动只补交本次导入的摘录。
    pending_quotes = db.data.get("restored_quotes")
    if pending_quotes is None:
        return
    persistent.favorite_quotes = list(pending_quotes)
    engine.persistent.save()
    stored = engine.persistent.load(str(Path(engine.config.savedir) / "persistent"))
    if stored is None or stored.favorite_quotes != persistent.favorite_quotes:
        raise ledger.Damaged("恢复的摘录还未写入，请检查可用空间并重启。")
    db.commit(restored_quotes=None)


def begin_session():
    global session_id
    session_id += 1
    return session_id
