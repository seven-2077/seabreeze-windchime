"""只在目录、剧集与依赖检查均通过后切换。阅读中使用播放器已经拿到的那一份。"""
import io
import hashlib
import os
import shutil
import tempfile
import json
from pathlib import Path
import re
import zipfile
from . import content, ledger

LIMIT = 8 * 1024 * 1024


def unpack(meta, payload):
    if (meta.get("revoked") or meta.get("min_reader", 1) > content.READER or
            len(payload) != meta.get("size_bytes") or ledger.digest(payload) != meta.get("sha256")):
        raise ValueError("剧集不可用或下载与目录不一致")
    try:
        with zipfile.ZipFile(io.BytesIO(payload)) as archive:
            if archive.namelist() != ["episode.json"] or archive.infolist()[0].file_size > LIMIT:
                raise ValueError("这个版本只接受单份剧情数据")
            raw = archive.read("episode.json")
    except (zipfile.BadZipFile, RuntimeError) as exc:
        raise ValueError("下载的剧集压缩包不完整") from exc
    return raw, decode(meta, raw)


def decode(meta, raw):
    if len(raw) > LIMIT or ledger.digest(raw) != meta.get("script_sha256"):
        raise ValueError("正文校验失败")
    data = content.validate_episode(json.loads(raw.decode("utf8")))
    if data["id"] != meta["id"]:
        raise ValueError("目录和正文章节不一致")
    return data


# 共享资源与语音只允许数据文件。文件清单与目录一起移动，中途退出不会被当成已装。
_PATTERNS = {
    "art": re.compile(r"(?:bg|cg|sprites)/[\w-][\w.-]*\.(?:png|webp|jpg|jpeg)", re.I),
    "voice": re.compile(r"(?:[\w-]+/){0,6}[\w-][\w.-]*\.(?:ogg|wav|opus|mp3)", re.I),
}


def file_hash(path):
    hasher = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(256 * 1024), b""):
            hasher.update(block)
    return hasher.hexdigest()


def pack_entries(archive, kind):
    seen = set()
    size = 0
    entries = []
    for item in archive.infolist():
        if item.is_dir():
            continue
        name = item.filename
        size += item.file_size
        if (not _PATTERNS[kind].fullmatch(name) or name.casefold() in seen or
                not 0 < item.file_size <= 128 * 1024 ** 2 or size > 2 * 1024 ** 3):
            raise ValueError("资源名称重复、内容类型或体积不符合清单")
        seen.add(name.casefold())
        entries.append(item)
    if not entries:
        raise ValueError("资源包为空")
    return entries


def pack_index(meta, dest, kind):
    """仅在启动、修复和安装时读取。空索引一律视作未就绪。"""
    dest = Path(dest)
    try:
        mark = json.loads((dest / ".index.json").read_bytes())
        if mark.get("sha256") != meta["sha256"] or meta.get("status") != "ready":
            return {}
        paths = {}
        for name, sha in mark["files"].items():
            if not _PATTERNS[kind].fullmatch(name) or file_hash(dest / name) != sha:
                return {}
            paths[name.casefold()] = str(dest / name)
        return paths
    except (TypeError, AttributeError, KeyError, OSError, ValueError):
        return {}


def install_pack(meta, source, dest, kind):
    source, dest = Path(source), Path(dest)
    if (not content.validate_pack(meta) or source.stat().st_size != meta["size_bytes"]
            or file_hash(source) != meta["sha256"]):
        raise ValueError("资源与目录不一致")
    dest.parent.mkdir(parents=True, exist_ok=True)
    old = dest.with_name("." + dest.name + ".previous")
    if not dest.exists() and old.is_dir():
        os.replace(old, dest)
    valid = pack_index(meta, dest, kind)
    if valid:
        return valid
    with tempfile.TemporaryDirectory(prefix=".stage-", dir=dest.parent) as tmp:
        session = Path(tmp) / "ready"
        files = {}
        try:
            with zipfile.ZipFile(source) as archive:
                for item in pack_entries(archive, kind):
                    path = session / item.filename
                    path.parent.mkdir(parents=True, exist_ok=True)
                    with archive.open(item) as src, path.open("xb") as out:
                        shutil.copyfileobj(src, out, 256 * 1024)
                        out.flush()
                        os.fsync(out.fileno())
                    files[item.filename] = file_hash(path)
        except (zipfile.BadZipFile, RuntimeError) as exc:
            raise ValueError("资源包不完整") from exc
        ledger.atomic(session / ".index.json", ledger.encode(dict(sha256=meta["sha256"], files=files)))
        if not pack_index(meta, session, kind):
            raise ValueError("资源包落盘校验失败")
        if dest.exists():
            os.replace(dest, old)
        try:
            os.replace(session, dest)
        except OSError:
            if old.is_dir() and not dest.exists():
                os.replace(old, dest)
            raise
        if old.is_dir():
            shutil.rmtree(old, ignore_errors=True)
    return {k.casefold(): str(dest / k) for k in files}


class Shelf:
    """一个章节对应一个目录。目录内的旧版本可用于中断恢复、待续读和发布回退。"""
    def __init__(self, root):
        self.root = Path(root)
        self.cache = {}

    def folder(self, eid):
        return self.root / content.require_id(eid)

    def path(self, meta):
        key = meta["script_sha256"]
        if not re.fullmatch("[a-f0-9]{64}", key):
            raise ValueError("正文标识无效")
        return self.folder(meta["id"]) / (key + ".json")

    def load(self, meta):
        return decode(meta, self.path(meta).read_bytes())

    def history(self, eid):
        path = self.folder(eid) / "versions.json"
        try:
            rows = json.loads(path.read_bytes())
            if isinstance(rows, list):
                return [r for r in rows if isinstance(r, dict) and r.get("id") == eid
                        and type(r.get("min_reader")) is int and r["min_reader"] <= content.READER
                        and re.fullmatch("[a-f0-9]{64}", str(r.get("script_sha256")))]
        except (OSError, ValueError):
            pass
        return []

    def invalidate(self, eid):
        self.cache.pop(eid, None)

    def install(self, meta, payload, check=None):
        raw, data = unpack(meta, payload)
        if check:
            check(data)
        target = self.path(meta)
        if not target.is_file() or target.read_bytes() != raw:
            ledger.atomic(target, raw)
        record = {k: meta[k] for k in ("id", "script_sha256", "sha256", "version", "min_reader") if k in meta}
        record.setdefault("min_reader", 1)
        rows = [r for r in self.history(meta["id"]) if r["script_sha256"] != meta["script_sha256"]]
        ledger.atomic(target.parent / "versions.json", ledger.encode([record] + rows))
        self.invalidate(meta["id"])
        return data

    def pick(self, wanted, builtin, pin=""):
        if not wanted or wanted.get("revoked"):
            return None
        eid = wanted["id"]
        key = wanted["script_sha256"]
        if pin:
            key = pin
        if builtin and builtin["script_sha256"] == key:
            return dict(builtin, builtin=True)
        # 降级读到的旧副本只回答“目前可读哪一版”，不能作为指定修订存在的证明。
        request = (key, bool(pin), wanted.get("min_reader", 1), (builtin or {}).get("script_sha256"))
        cached = self.cache.get(eid)
        if cached and cached[0] == request:
            return cached[1]
        choices = self.history(eid)
        if key == wanted["script_sha256"] and wanted.get("min_reader", 1) <= content.READER:
            choices.insert(0, wanted)
        choices.sort(key=lambda item: item["script_sha256"] != key)
        result = None if pin or not builtin else dict(builtin, builtin=True)
        for choice in choices:
            if pin and choice["script_sha256"] != pin:
                continue
            try:
                self.load(choice)
            except (OSError, ValueError, TypeError, KeyError, AttributeError):
                continue
            result = dict(choice, builtin=False)
            break
        self.cache[eid] = request, result
        return result
