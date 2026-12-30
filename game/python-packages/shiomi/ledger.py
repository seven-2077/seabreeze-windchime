"""只写当前玩家的阅读记录。旧存档、目录和引擎现场由适配层负责。"""
import copy
import hashlib
import json
import os
from pathlib import Path
import shutil
import tempfile

SCHEMA = 1
LEGACY_MAX = 4
FILES = ("reading-a.json", "reading-b.json")
FOCUSES = ("", "main", "serial", "ending", "choose")


class Newer(ValueError):
    pass


class Damaged(ValueError):
    pass


class Conflict(ValueError):
    pass


def encode(data):
    return json.dumps(data, sort_keys=True, ensure_ascii=False, allow_nan=False,
                      separators=(",", ":")).encode("utf8")


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def atomic(path, data):
    """同目录创建文件，替换前完全写入并复核。中断时旧文件仍可用。"""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, name = tempfile.mkstemp(dir=path.parent, prefix=".reading-", suffix=".part")
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
        if Path(name).read_bytes() != data:
            raise OSError("写入校验失败")
        os.replace(name, path)
        if os.name == "posix":
            # 部分安卓外置存储不支持目录同步，数据文件已经同步完成。
            try:
                folder = os.open(path.parent, os.O_RDONLY)
                try:
                    os.fsync(folder)
                finally:
                    os.close(folder)
            except OSError:
                pass
    finally:
        Path(name).unlink(missing_ok=True)


def player_files(base):
    base = Path(base)
    if not base.is_dir():
        return []
    return sorted(f for f in base.iterdir()
                  if f.is_file() and not f.is_symlink()
                  and (f.name in ("persistent", "persistent.new", *FILES) or f.suffix == ".save"))


def choose_root(candidates, choice=None):
    """沿用原目录。多份旧记录不得按系统时间或空文件夹位置猜测。"""
    roots = [Path(x) for x in candidates]
    if choice is not None and 0 <= choice < len(roots) and player_files(roots[choice]):
        return roots[choice]
    actual = [r for r in dict.fromkeys(roots) if player_files(r)]
    if not actual:
        return roots[-1]
    if len(actual) == 1:
        return actual[0]
    fingerprints = {tuple((p.name, digest(p.read_bytes())) for p in player_files(r)) for r in actual}
    if len(fingerprints) == 1:
        return actual[0]
    raise Conflict("发现多份存档，请选择希望继续的记录。")


def snapshot(root, tag="legacy"):
    """不可变副本。完成标记随整个目录一次切换，中途退出可安全重试。"""
    root = Path(root)
    files = player_files(root)
    if not files:
        return None
    hashes = {p.name: digest(p.read_bytes()) for p in files}
    meta = encode(hashes)
    base = root / "reading-backups"
    name = base / (tag + "-" + digest(meta)[:24])
    if name.is_dir():
        if (name / "checksums.json").read_bytes() != meta or any(
                digest((name / f).read_bytes()) != h for f, h in hashes.items()):
            raise Damaged("原存档备份校验失败")
        return name
    base.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=base, prefix=".prepare-") as tmp:
        pending = Path(tmp) / "data"
        pending.mkdir()
        for f in files:
            target = pending / f.name
            shutil.copy2(f, target)
            with target.open("rb+") as fd:
                os.fsync(fd.fileno())
                if digest(fd.read()) != hashes[f.name]:
                    raise OSError("拷贝期间存档发生变化")
        atomic(pending / "checksums.json", meta)
        os.replace(pending, name)
    return name


def from_legacy(episodes, main, schema=0, watched=(), preferred=""):
    if int(schema or 0) > LEGACY_MAX:
        raise Newer("需要较新版本才能打开原记录")
    entries = {}
    for key, rec in (episodes or {}).items():
        if not key or not isinstance(rec, dict) or rec.get("id", key) != key:
            raise Damaged("旧连载记录无法识别")
        entries[key] = dict(rec, id=key)
    for key in watched:
        # 旧版再次观看会覆盖已完成集的断点。已看事实保留，重看时的好感只留在回顾里。
        if key not in entries:
            entries[key] = {"id": key, "completed": True}
        elif not entries[key].get("completed"):
            replay = entries[key]
            entries[key] = {"id": key, "completed": True, "legacy_replay": replay}
    incomplete = [x for x in entries.values() if not x.get("completed")]
    last = max(incomplete, key=lambda x: float(x.get("ts") or 0), default={}).get("id", "")
    if main and entries:
        focus = "choose"
    elif entries:
        focus = "serial"
    else:
        focus = "main" if main else ""
    if preferred == "main" and main or preferred == "serial" and entries:
        focus = preferred
    return {
        "schema": SCHEMA, "revision": 0, "focus": focus, "serial": last,
        "episodes": entries, "routes": {"main": dict(main)} if main else {},
        "route": "main", "unlocks": {}, "migrated_from": int(schema or 0),
    }


def validate(data):
    if not isinstance(data, dict):
        raise Damaged("阅读记录格式异常")
    version = data.get("schema")
    if isinstance(version, int) and version > SCHEMA:
        raise Newer("这份进度来自更新版本，请先更新应用")
    if (version != SCHEMA or type(data.get("revision")) is not int or data["revision"] < 0
            or data.get("focus") not in FOCUSES
            or not isinstance(data.get("serial"), str) or not isinstance(data.get("route"), str)
            or not isinstance(data.get("unlocks"), dict)):
        raise Damaged("阅读记录结构不完整")
    for field in ("routes", "episodes"):
        items = data.get(field)
        if not isinstance(items, dict) or not all(isinstance(k, str) and isinstance(v, dict)
                                               for k, v in items.items()):
            raise Damaged("位置记录异常")
    for ep_id, item in data["episodes"].items():
        if item.get("id") != ep_id or not isinstance(item.get("branch_path", []), list):
            raise Damaged("剧集记录异常")
        for key in ("choice_history", "choice_fps", "option_ids", "affection_applied"):
            if not isinstance(item.get(key, {}), dict):
                raise Damaged("选择记录异常")
    return data


def parse(raw):
    obj = json.loads(raw)
    if isinstance(obj, dict) and isinstance(obj.get("schema"), int) and obj["schema"] > SCHEMA:
        raise Newer("这份进度来自更新版本，请先更新应用")
    if not isinstance(obj, dict) or obj.pop("checksum", None) != digest(encode(obj)):
        raise Damaged("阅读记录校验失败")
    return validate(obj)


class Ledger:
    def __init__(self, root):
        self.paths = [Path(root) / name for name in FILES]
        self.data = from_legacy({}, {})
        self.index = None
        self.degraded = False
        valid = []
        for idx, path in enumerate(self.paths):
            if not path.is_file():
                continue
            try:
                row = parse(path.read_bytes())
                valid.append((row["revision"], idx, row))
            except Newer:
                raise
            except (ValueError, TypeError, UnicodeError):
                self.degraded = True
        if valid:
            if len(valid) == 2 and valid[0][0] == valid[1][0] and valid[0][2] != valid[1][2]:
                raise Conflict("两份进度冲突")
            _, self.index, self.data = max(valid)
        elif self.degraded:
            raise Damaged("两份进度均无法读取，保留原文件等待恢复")

    def commit(self, _after=0, **changed):
        candidate = dict(self.data, **changed)
        candidate["revision"] = max(_after, self.data["revision"]) + 1
        # JSON 往返还原成普通数据，不持有引擎回滚对象及其可变引用。
        raw = encode(candidate)
        payload = encode(dict(candidate, checksum=digest(raw)))
        decoded = parse(payload)
        dest = 1 if self.index == 0 else 0
        atomic(self.paths[dest], payload)
        self.index, self.data = dest, decoded
        self.degraded = False
        return True

    def record(self, rec, **other):
        key = rec["id"]
        entries = dict(self.data["episodes"])
        if entries.get(key, {}).get("completed"):
            return False
        entries[key] = rec
        return self.commit(episodes=entries, focus="serial",
                           serial="" if rec.get("completed") else key, **other)


def decide(state, catalog, synced=False, online=True, serial_only=False):
    """只读决策。顺序由已验收目录提供，下载和试读都不能切走当前线路。"""
    focus = "serial" if serial_only else state["focus"]
    route_id = state["route"]
    if focus != "serial":
        return {"action": focus or "start", "route": route_id,
                "main": state["routes"].get(route_id, {})}
    episodes = state["episodes"]
    current = state["serial"]
    story = [ep for ep in catalog if ep.get("kind", "story") == "story"]
    target = None
    last = None
    if current:
        target = next((ep for ep in story if ep["id"] == current), None)
        if not target:
            return {"action": "missing", "id": current}
    else:
        for ep in story:
            if not episodes.get(ep["id"], {}).get("completed"):
                target = ep
                break
            last = ep
        if not target:
            return {"action": "caught" if synced and last else "waiting", "last": last}
    key = target["id"]
    if target.get("revoked"):
        action = "revoked"
    elif target.get("requires_upgrade"):
        action = "upgrade"
    elif target.get("unmapped"):
        action = "missing"
    elif target.get("missing_assets"):
        action = "assets" if online else "offline"
    elif not target.get("is_installed"):
        action = "download" if online else "offline"
    else:
        action = "play"
    return {"action": action, "id": key, "episode": target, "last": last,
            "checkpoint": episodes.get(key, {})}


def recover_import(root):
    """只要事务标记仍在，即使上次在多个文件之间断电，也回到导入前的整套记录。"""
    root = Path(root)
    journal = root / ".reading-restore.json"
    if not journal.is_file():
        return False
    state = json.loads(journal.read_bytes())
    folder = root / "reading-backups" / state["backup"]
    if folder.resolve().parent != (root / "reading-backups").resolve():
        raise Damaged("备份目录无效")
    hashes = json.loads((folder / "checksums.json").read_bytes())
    for name in state["entries"]:
        if Path(name).name != name or not (name in ("persistent", "persistent.new", *FILES)
                                          or name.endswith(".save")):
            raise Damaged("备份条目无效")
        target = root / name
        if name in hashes:
            raw = (folder / name).read_bytes()
            if digest(raw) != hashes[name]:
                raise Damaged("无法恢复导入前副本")
            if not target.is_file() or digest(target.read_bytes()) != hashes[name]:
                atomic(target, raw)
        elif target.is_file():
            hold = folder / "interrupted"
            hold.mkdir(exist_ok=True)
            os.replace(target, hold / name)
    journal.unlink()
    return True


def install_backup(root, staging):
    """调用方完成引擎数据预检后切换，旧夹具无阅读记录时由适配层先转换。"""
    root, staging = Path(root), Path(staging)
    recover_import(root)
    current = Ledger(root)
    restored = Ledger(staging)
    if restored.degraded:
        raise Damaged("备份含损坏的阅读记录")
    if current.index is not None and restored.index is None:
        raise Damaged("当前设备已有新版记录，请先转换备份")
    payload = {p.name: p.read_bytes() for p in player_files(staging)}
    if restored.index is not None:
        primary = restored.paths[restored.index].read_bytes()
        for filename in FILES:
            payload.setdefault(filename, primary)
    if "persistent" in payload and (root / "persistent.new").is_file():
        payload["persistent.new"] = payload["persistent"]
    if not payload:
        raise Damaged("没有可恢复的文件")
    folder = snapshot(root, "before-import")
    if not folder:
        folder = root / "reading-backups" / "empty"
        atomic(folder / "checksums.json", b"{}")
    journal = root / ".reading-restore.json"
    atomic(journal, encode({"backup":folder.name, "entries":list(payload)}))
    try:
        for name, data in payload.items():
            atomic(root / name, data)
        reread = Ledger(root)
        if restored.index is not None and reread.data != restored.data:
            raise Damaged("未能完整恢复进度")
        journal.unlink()
    except Exception:
        recover_import(root)
        raise
    return len(payload)
