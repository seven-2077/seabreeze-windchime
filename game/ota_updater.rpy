## ============================================================================
## 《汐见风铃与盛夏微光》 — 游戏内 GitHub OTA 剧集热更新引擎 & 考研陪伴日签
## 纯 Python 标准库实现（零第三方依赖，100% 兼容 Android & Windows Ren'Py 8.5.3）
## 公开仓库：https://github.com/seven-2077/seabreeze-windchime
## ============================================================================

init -1 python:
    import builtins as _py_builtins
    import datetime
    import hashlib
    import json
    import os
    import shutil
    import ssl
    import threading
    import time
    import urllib.error
    import urllib.request
    import zipfile

    OTA_REPO_OWNER = "seven-2077"
    OTA_REPO_NAME = "seabreeze-windchime"
    OTA_REPO_BRANCH = "main"
    OTA_REPO_WEB_URL = "https://github.com/seven-2077/seabreeze-windchime"
    OTA_RELEASES_WEB_URL = "https://github.com/seven-2077/seabreeze-windchime/releases"

    OTA_MANIFEST_URLS = [
        "https://ghfast.top/https://raw.githubusercontent.com/seven-2077/seabreeze-windchime/main/ota/manifest.json",
        "https://gh-proxy.com/https://raw.githubusercontent.com/seven-2077/seabreeze-windchime/main/ota/manifest.json",
        "https://raw.githubusercontent.com/seven-2077/seabreeze-windchime/main/ota/manifest.json",
        "https://cdn.jsdelivr.net/gh/seven-2077/seabreeze-windchime@main/ota/manifest.json",
    ]

    OTA_ROUTE_OPTIONS = [
        ("auto", "自动优选"),
        ("mirror1", "国内加速一"),
        ("mirror2", "国内加速二"),
        ("direct", "直连"),
    ]

    def _ota_route_priority(url):
        mode = str(getattr(persistent, "ota_route_mode", "auto") or "auto")
        u = str(url or "")
        is_m1 = "ghfast.top" in u
        is_m2 = "gh-proxy.com" in u
        is_cdn = "jsdelivr.net" in u
        is_direct = not (is_m1 or is_m2 or is_cdn)
        if mode == "mirror1":
            return 0 if is_m1 else (1 if is_m2 else (2 if is_direct else 3))
        if mode == "mirror2":
            return 0 if is_m2 else (1 if is_m1 else (2 if is_direct else 3))
        if mode == "direct":
            return 0 if is_direct else (1 if is_m1 else (2 if is_m2 else 3))
        # auto: 国内加速一 -> 国内加速二 -> 官方直连 -> CDN
        return 0 if is_m1 else (1 if is_m2 else (2 if is_direct else 3))

    def ota_get_manifest_urls():
        return sorted(OTA_MANIFEST_URLS, key=_ota_route_priority)

    def ota_set_route_mode(mode):
        persistent.ota_route_mode = str(mode or "auto")
        try:
            renpy.save_persistent()
        except Exception:
            pass
        lbl = dict(OTA_ROUTE_OPTIONS).get(persistent.ota_route_mode, "自动优选")
        renpy.notify(f"已切换下载线路：{lbl}")
        renpy.restart_interaction()

    OTA_USER_AGENT = "ShiomiWindchime-OTA/1.0.3 (RenPy)"

    _ota_lock = threading.Lock()
    _ota_auto_check_started = False
    _ota_last_ui_rev = -1
    _ota_pending_persist_save = False

    ota_state = {
        "rev": 0,
        "step": 0,
        "checking": False,
        "downloading": False,
        "downloading_ep_id": None,
        "progress": 0.0,
        "downloaded_bytes": 0,
        "total_bytes": 0,
        "status": "点击上方「一键检查更新」，即可同步最新连载剧集与软件版本",
        "error": "",
        "source_mirror": "",
        "active_mirror": "",
        "manifest": None,
        "tls_unverified_warning": False,
        "apk_update_available": False,
        "latest_apk_version": "",
        "latest_apk_size_mb": 0,
        "latest_apk_url": OTA_RELEASES_WEB_URL,
        "latest_apk_mirrors": [],
        "latest_apk_notes": "",
    }

    def _ota_bump(save_persistent=False, **updates):
        global _ota_pending_persist_save
        with _ota_lock:
            for k, v in updates.items():
                ota_state[k] = v
            ota_state["rev"] += 1
            if save_persistent:
                _ota_pending_persist_save = True

    def ota_snapshot():
        with _ota_lock:
            return dict(ota_state)

    def ota_is_busy():
        with _ota_lock:
            return bool(ota_state["checking"] or ota_state["downloading"])

    def ota_episodes_root():
        root = os.path.join(config.savedir, "ota_episodes")
        try:
            os.makedirs(root, exist_ok=True)
        except Exception:
            pass
        return root

    def ota_episode_dir(ep_id):
        safe_id = "".join(c for c in str(ep_id) if c.isalnum() or c in ("_", "-"))
        return os.path.join(ota_episodes_root(), safe_id)

    def ota_parse_version(ver_str):
        if not ver_str:
            return (0,)
        parts = []
        for token in str(ver_str).strip().lstrip("vV").split("."):
            digits = ""
            for ch in token:
                if ch.isdigit():
                    digits += ch
                else:
                    break
            parts.append(int(digits) if digits else 0)
        return tuple(parts) if parts else (0,)

    def ota_version_gt(a, b):
        va = list(ota_parse_version(a))
        vb = list(ota_parse_version(b))
        n = max(len(va), len(vb))
        va.extend([0] * (n - len(va)))
        vb.extend([0] * (n - len(vb)))
        return tuple(va) > tuple(vb)

    def ota_format_size(num_bytes):
        try:
            b = float(num_bytes or 0)
        except Exception:
            b = 0.0
        if b < 1024:
            return f"{int(b)} B"
        if b < 1024 * 1024:
            return f"{b / 1024.0:.1f} KB"
        return f"{b / (1024.0 * 1024.0):.2f} MB"

    def _ota_system_has_ca_certs(ctx):
        try:
            import certifi
            cf = certifi.where()
            if cf and os.path.isfile(cf):
                return True
        except Exception:
            pass
        try:
            vp = ssl.get_default_verify_paths()
            if vp.cafile and os.path.isfile(vp.cafile):
                return True
            if vp.capath and os.path.isdir(vp.capath):
                try:
                    if any(os.scandir(vp.capath)):
                        return True
                except Exception:
                    pass
        except Exception:
            pass
        if os.path.isdir("/system/etc/security/cacerts"):
            try:
                if any(os.scandir("/system/etc/security/cacerts")):
                    return True
            except Exception:
                pass
        if ctx is not None and hasattr(ctx, "get_ca_certs"):
            try:
                if len(ctx.get_ca_certs()) > 0:
                    return True
            except Exception:
                pass
        return False

    def _ota_build_ssl_context():
        """严格校验证书（优先使用 Ren'Py 内置 certifi 与 Android 系统根证书）；仅当设备完全缺失 CA 时才允许降级并点亮安全警示。"""
        ctx = None
        try:
            ctx = ssl.create_default_context()
            try:
                import certifi
                cf = certifi.where()
                if cf and os.path.isfile(cf):
                    ctx.load_verify_locations(cafile=cf)
            except Exception:
                pass
            if os.path.isdir("/system/etc/security/cacerts"):
                try:
                    ctx.load_verify_locations(capath="/system/etc/security/cacerts")
                except Exception:
                    pass
        except Exception:
            ctx = None

        if ctx is not None and _ota_system_has_ca_certs(ctx):
            _ota_bump(tls_unverified_warning=False)
            return ctx, False

        # 仅在确实检测不到任何系统/内置 CA 证书的极少数异常设备上降级并显式报警
        _ota_bump(tls_unverified_warning=True)
        try:
            return ssl._create_unverified_context(), True
        except Exception:
            return None, True

    def _ota_urlopen(url, timeout=12):
        req = urllib.request.Request(
            url,
            headers={
                "User-Agent": OTA_USER_AGENT,
                "Cache-Control": "no-cache",
            },
        )
        ctx, _unverified = _ota_build_ssl_context()
        if ctx is not None:
            return urllib.request.urlopen(req, timeout=timeout, context=ctx)
        return urllib.request.urlopen(req, timeout=timeout)

    def _ota_mirror_label(url):
        if "ghfast.top" in url:
            return "国内加速一"
        if "gh-proxy.com" in url:
            return "国内加速二"
        if "jsdelivr.net" in url:
            return "极速内容分发"
        return "直连线路"

    def ota_has_apk_update():
        snap = ota_snapshot()
        if snap.get("apk_update_available"):
            return True
        manifest = snap.get("manifest") or persistent.ota_latest_manifest or {}
        latest_apk = str(snap.get("latest_apk_version") or manifest.get("latest_apk_version") or "").strip()
        return bool(latest_apk and ota_version_gt(latest_apk, config.version))

    def ota_get_apk_info():
        snap = ota_snapshot()
        manifest = snap.get("manifest") or persistent.ota_latest_manifest or {}
        latest_ver = str(snap.get("latest_apk_version") or manifest.get("latest_apk_version") or config.version).strip()
        size_mb = int(snap.get("latest_apk_size_mb") or manifest.get("latest_apk_size_mb") or 240)
        notes = str(snap.get("latest_apk_notes") or manifest.get("latest_apk_notes") or "包含最新体验优化与功能升级").strip()
        direct_url = str(snap.get("latest_apk_url") or manifest.get("latest_apk_url") or OTA_RELEASES_WEB_URL).strip()
        mirrors = list(snap.get("latest_apk_mirrors") or manifest.get("latest_apk_mirrors") or [])
        return {
            "has_update": ota_has_apk_update(),
            "version": latest_ver,
            "size_mb": size_mb,
            "notes": notes,
            "direct_url": direct_url,
            "mirrors": mirrors,
        }

    def ota_get_apk_download_url(prefer_mirror=True):
        info = ota_get_apk_info()
        direct_url = info["direct_url"] or OTA_RELEASES_WEB_URL
        mirrors = [str(u).strip() for u in (info.get("mirrors") or []) if str(u).strip()]
        mode = str(getattr(persistent, "ota_route_mode", "auto") or "auto")
        if not prefer_mirror or mode == "direct":
            return direct_url
        if mode == "mirror2":
            for u in mirrors:
                if "gh-proxy.com" in u:
                    return u
            if direct_url.startswith("https://github.com/"):
                return "https://gh-proxy.com/" + direct_url
        if mirrors:
            return mirrors[0]
        if direct_url.startswith("https://github.com/"):
            return "https://ghfast.top/" + direct_url
        return direct_url

    def ota_format_episode_badge(ep):
        try:
            s = int(ep.get("season") or 2)
            e = int(ep.get("episode") or 1)
            return f"第 {s} 季 · 第 {e} 集"
        except Exception:
            return "连载特别篇"

    def ota_get_episode_checkpoint(ep_id):
        """读取剧集未完成续播进度（优先 persistent.ota_progress，向下兼容旧 ota_checkpoints）。"""
        prog = persistent.ota_progress if isinstance(persistent.ota_progress, _py_builtins.dict) else {}
        cp = prog.get(ep_id)
        if not isinstance(cp, _py_builtins.dict):
            cps = persistent.ota_checkpoints if isinstance(persistent.ota_checkpoints, _py_builtins.dict) else {}
            cp = cps.get(ep_id)
        if not isinstance(cp, _py_builtins.dict):
            return None
        if cp.get("completed"):
            return None
        if int(cp.get("idx", cp.get("step", 0)) or 0) <= 0 and not cp.get("step_id"):
            return None
        return cp

    def _ota_dir_size_bytes(path):
        total = 0
        if not os.path.isdir(path):
            return 0
        for root, _dirs, files in os.walk(path):
            for fn in files:
                try:
                    total += os.path.getsize(os.path.join(root, fn))
                except Exception:
                    pass
        return total

    def ota_get_storage_summary():
        """统计已下载追更剧集的手机磁盘占用与可清理的已看完剧集空间。"""
        root = ota_episodes_root()
        installed = persistent.installed_episodes if isinstance(persistent.installed_episodes, _py_builtins.dict) else {}
        prog = persistent.ota_progress if isinstance(persistent.ota_progress, _py_builtins.dict) else {}
        total_bytes = 0
        installed_count = 0
        completed_count = 0
        completed_bytes = 0
        for eid, info in installed.items():
            ep_dir = ota_episode_dir(eid)
            if not os.path.isfile(os.path.join(ep_dir, "episode.json")):
                continue
            sz = _ota_dir_size_bytes(ep_dir)
            total_bytes += sz
            installed_count += 1
            p_rec = prog.get(eid) if isinstance(prog.get(eid), _py_builtins.dict) else {}
            is_done = bool((info and info.get("watched")) or p_rec.get("completed"))
            if is_done:
                completed_count += 1
                completed_bytes += sz
        return {
            "total_bytes": total_bytes,
            "total_str": ota_format_size(total_bytes),
            "installed_count": installed_count,
            "completed_count": completed_count,
            "completed_bytes": completed_bytes,
            "completed_str": ota_format_size(completed_bytes),
        }

    def ota_delete_episode_files(ep_id, notify=True):
        """仅删除指定剧集的本地磁盘包体，永久保留 persistent.ota_progress 进度与已看完记录。"""
        ep_dir = ota_episode_dir(ep_id)
        freed = _ota_dir_size_bytes(ep_dir)
        if os.path.isdir(ep_dir):
            shutil.rmtree(ep_dir, ignore_errors=True)
        if notify:
            renpy.notify(f"已释放本地空间 {ota_format_size(freed)}（通关记录与进度已保留，随时可重下）")
        _ota_bump(status=f"已释放本集空间 {ota_format_size(freed)}，观看记录完整保留")
        renpy.restart_interaction()
        return freed

    def ota_clean_completed_episodes():
        """一键清理所有已看完剧集的本地磁盘文件，保留 persistent.ota_progress 与通关标记。"""
        installed = persistent.installed_episodes if isinstance(persistent.installed_episodes, _py_builtins.dict) else {}
        prog = persistent.ota_progress if isinstance(persistent.ota_progress, _py_builtins.dict) else {}
        freed = 0
        cleaned = 0
        for eid, info in list(installed.items()):
            ep_dir = ota_episode_dir(eid)
            if not os.path.isfile(os.path.join(ep_dir, "episode.json")):
                continue
            p_rec = prog.get(eid) if isinstance(prog.get(eid), _py_builtins.dict) else {}
            if bool((info and info.get("watched")) or p_rec.get("completed")):
                freed += _ota_dir_size_bytes(ep_dir)
                shutil.rmtree(ep_dir, ignore_errors=True)
                cleaned += 1
        if cleaned > 0:
            renpy.notify(f"已清理 {cleaned} 集已看完内容，释放 {ota_format_size(freed)}（进度与通关记录均已保留）")
            _ota_bump(status=f"已清理 {cleaned} 集已看完剧集，共释放 {ota_format_size(freed)}")
        else:
            renpy.notify("当前没有可清理的已看完剧集缓存")
        renpy.restart_interaction()
        return cleaned, freed

    def _ota_build_url_candidates(url_str, extra_fallbacks=None):
        candidates = []
        primary = str(url_str or "").strip()
        if primary:
            candidates.append(primary)
            if primary.startswith("https://github.com/"):
                candidates.append("https://ghfast.top/" + primary)
                candidates.append("https://gh-proxy.com/" + primary)
        for fb in (extra_fallbacks or []):
            u = str(fb or "").strip()
            # 剧集 zip 包不走 jsDelivr（规避 100MB 限制与限速）
            if u and ("jsdelivr.net" not in u) and u not in candidates:
                candidates.append(u)
        seen = set()
        ordered = []
        for u in candidates:
            if u not in seen:
                seen.add(u)
                ordered.append(u)
        return sorted(ordered, key=_ota_route_priority)

    def ota_build_download_candidates(ep):
        return _ota_build_url_candidates(ep.get("url"), ep.get("fallback_urls"))

    def _ota_extract_zip_safely(zip_path, ep_id, expected_sha256=""):
        # 1. SHA-256 完整性校验
        hasher = hashlib.sha256()
        total_size = 0
        with open(zip_path, "rb") as f:
            while True:
                chunk = f.read(65536)
                if not chunk:
                    break
                hasher.update(chunk)
                total_size += len(chunk)
        actual_sha = hasher.hexdigest().lower()
        if expected_sha256 and actual_sha != str(expected_sha256).strip().lower():
            raise ValueError("文件完整性校验未通过，请重新下载")

        # 2. 安全解压到临时目录并校验防 ZipSlip
        dest_dir = ota_episode_dir(ep_id)
        tmp_dir = dest_dir + ".extracting"
        if os.path.exists(tmp_dir):
            shutil.rmtree(tmp_dir, ignore_errors=True)
        os.makedirs(tmp_dir, exist_ok=True)

        tmp_real = os.path.realpath(tmp_dir)
        with zipfile.ZipFile(zip_path, "r") as zf:
            for member in zf.infolist():
                norm = os.path.normpath(member.filename)
                if norm.startswith("..") or os.path.isabs(norm):
                    raise ValueError(f"检测到非法压缩包路径：{member.filename}")
                target_path = os.path.realpath(os.path.join(tmp_dir, norm))
                if not (target_path == tmp_real or target_path.startswith(tmp_real + os.sep)):
                    raise ValueError(f"检测到越界路径：{member.filename}")
            zf.extractall(tmp_dir)

        ep_json_path = os.path.join(tmp_dir, "episode.json")
        if not os.path.isfile(ep_json_path):
            shutil.rmtree(tmp_dir, ignore_errors=True)
            raise ValueError("剧集包缺少主剧本文件")

        # 验证 JSON 可正常解析
        with open(ep_json_path, "r", encoding="utf-8") as f:
            ep_data = json.load(f)

        # 3. 原子替换目标目录
        backup_dir = dest_dir + ".old"
        if os.path.exists(backup_dir):
            shutil.rmtree(backup_dir, ignore_errors=True)
        if os.path.exists(dest_dir):
            os.rename(dest_dir, backup_dir)
        try:
            os.rename(tmp_dir, dest_dir)
        except Exception:
            if os.path.exists(backup_dir) and not os.path.exists(dest_dir):
                os.rename(backup_dir, dest_dir)
            raise
        if os.path.exists(backup_dir):
            shutil.rmtree(backup_dir, ignore_errors=True)

        return dest_dir, ep_data, actual_sha, total_size

    def _ota_register_installed(ep_id, ep_meta, ep_data, dest_dir, actual_sha, total_size):
        installed = dict(persistent.installed_episodes or {})
        prev = installed.get(ep_id) or {}
        installed[ep_id] = {
            "id": ep_id,
            "season": ep_meta.get("season", ep_data.get("season", 2)),
            "episode": ep_meta.get("episode", ep_data.get("episode", 1)),
            "code": ep_meta.get("code", ep_data.get("code", ep_id.upper())),
            "title": ep_meta.get("title", ep_data.get("title", ep_id)),
            "subtitle": ep_meta.get("subtitle", ep_data.get("subtitle", "")),
            "synopsis": ep_meta.get("synopsis", ep_data.get("synopsis", "")),
            "version": str(ep_meta.get("version", ep_data.get("version", "1.0.0"))),
            "release_date": ep_meta.get("release_date", ep_data.get("release_date", "")),
            "sha256": actual_sha,
            "size_bytes": total_size,
            "path": dest_dir,
            "watched": bool(prev.get("watched", False)),
            "installed_at": time.strftime("%Y-%m-%d %H:%M"),
        }
        persistent.installed_episodes = installed

    def ota_install_local_zip(zip_path, ep_meta=None):
        """本地校验并安装剧集 .zip（供冒烟测试或离线包导入复用完整 OTA 安装链路）。"""
        meta = dict(ep_meta or {})
        ep_id = meta.get("id")
        if not ep_id:
            with zipfile.ZipFile(zip_path, "r") as zf:
                ep_data_preview = json.loads(zf.read("episode.json").decode("utf-8"))
                ep_id = ep_data_preview.get("id") or os.path.splitext(os.path.basename(zip_path))[0]
                for k in ("season", "episode", "code", "title", "subtitle", "synopsis", "version", "release_date"):
                    meta.setdefault(k, ep_data_preview.get(k))
        dest_dir, ep_data, actual_sha, total_size = _ota_extract_zip_safely(
            zip_path, ep_id, expected_sha256=meta.get("sha256", "")
        )
        _ota_register_installed(ep_id, meta, ep_data, dest_dir, actual_sha, total_size)
        _ota_bump(
            save_persistent=True,
            status=f"已安装剧集：{meta.get('title') or ep_id}",
            error="",
        )
        return dest_dir

    def _ota_apply_manifest(manifest, mirror_label):
        latest_apk = str(manifest.get("latest_apk_version") or "").strip()
        apk_newer = bool(latest_apk and ota_version_gt(latest_apk, config.version))
        apk_size_mb = int(manifest.get("latest_apk_size_mb") or 240)
        apk_mirrors = list(manifest.get("latest_apk_mirrors") or [])
        persistent.ota_latest_manifest = manifest
        persistent.ota_last_check = time.strftime("%Y-%m-%d %H:%M")
        eps = manifest.get("episodes") or []
        _ota_bump(
            save_persistent=True,
            step=4,
            checking=False,
            progress=1.0,
            manifest=manifest,
            source_mirror=mirror_label,
            active_mirror=mirror_label,
            apk_update_available=apk_newer,
            latest_apk_version=latest_apk,
            latest_apk_size_mb=apk_size_mb,
            latest_apk_url=manifest.get("latest_apk_url") or OTA_RELEASES_WEB_URL,
            latest_apk_mirrors=apk_mirrors,
            latest_apk_notes=manifest.get("latest_apk_notes") or "",
            status=f"已同步汐见书阁最新清单（共 {len(eps)} 集 · 线路：{mirror_label}）",
            error="",
        )

    def ota_check_updates_async(silent=False):
        if ota_is_busy():
            return
        _ota_bump(
            step=1,
            checking=True,
            progress=0.18,
            active_mirror="自动优选加速线路",
            error="",
            status="步骤 1/4：正在连接云端书阁服务器…",
        )

        def _worker():
            errors = []
            for url in ota_get_manifest_urls():
                label = _ota_mirror_label(url)
                if not silent:
                    _ota_bump(
                        step=1,
                        progress=0.30,
                        active_mirror=label,
                        status=f"步骤 1/4：正在通过「{label}」连接云端…",
                    )
                try:
                    resp = _ota_urlopen(url, timeout=10)
                    if not silent:
                        _ota_bump(
                            step=2,
                            progress=0.65,
                            active_mirror=label,
                            status=f"步骤 2/4：已连上「{label}」，正在读取剧集清单…",
                        )
                    try:
                        raw = resp.read().decode("utf-8")
                    finally:
                        resp.close()
                    manifest = json.loads(raw)
                    if not isinstance(manifest, _py_builtins.dict) or "episodes" not in manifest:
                        raise ValueError("云端目录格式异常")
                    _ota_apply_manifest(manifest, label)
                    return
                except Exception as exc:
                    errors.append(f"{label}连接超时")
                    continue

            if silent:
                _ota_bump(
                    step=0,
                    checking=False,
                    progress=0.0,
                    status="离线模式：已加载本地剧集目录",
                    error="",
                )
            else:
                _ota_bump(
                    step=0,
                    checking=False,
                    progress=0.0,
                    status="暂时无法连接云端书阁（可稍后重试，已下载剧集支持离线观看）",
                    error="当前网络未响应，请确认手机联网后重试",
                )

        t = threading.Thread(target=_worker, name="shiomi-ota-check", daemon=True)
        t.start()

    def ota_maybe_auto_check():
        global _ota_auto_check_started
        if _ota_auto_check_started:
            return
        _ota_auto_check_started = True
        # 仅在非无头/非测试或正常启动时静默后台探测一次
        if os.environ.get("SHIOMI_SKIP_AUTO_OTA") == "1":
            return
        ota_check_updates_async(silent=True)

    def ota_download_episode_async(ep):
        if ota_is_busy():
            return
        ep_id = ep.get("id")
        if not ep_id:
            return
        ep_title = ep.get("title") or ep_id
        expected_sha = str(ep.get("sha256") or "").strip().lower()
        parts = ep.get("parts") or []
        if parts:
            declared_size = int(ep.get("size_bytes") or sum(int(p.get("size_bytes") or 0) for p in parts))
        else:
            declared_size = int(ep.get("size_bytes") or 0)
        candidates = ota_build_download_candidates(ep)

        _ota_bump(
            step=1,
            downloading=True,
            downloading_ep_id=ep_id,
            progress=0.05,
            downloaded_bytes=0,
            total_bytes=declared_size,
            active_mirror="国内镜像加速",
            error="",
            status=f"准备下载《{ep_title}》…",
        )

        def _download_single_stream(url_list, out_path, base_done, grand_total, part_sha="", part_tag=""):
            last_errs = []
            for url in url_list:
                label = _ota_mirror_label(url)
                try:
                    resp = _ota_urlopen(url, timeout=18)
                    part_hasher = hashlib.sha256()
                    part_done = 0
                    last_report = 0.0
                    try:
                        hdr_len = resp.headers.get("Content-Length")
                        stream_total = int(hdr_len) if (hdr_len and hdr_len.isdigit()) else 0
                        eff_total = grand_total or (base_done + stream_total)
                        with open(out_path, "wb") as out_f:
                            while True:
                                chunk = resp.read(16384)
                                if not chunk:
                                    break
                                out_f.write(chunk)
                                part_hasher.update(chunk)
                                part_done += len(chunk)
                                cur_done = base_done + part_done
                                now = time.time()
                                if now - last_report >= 0.08 or (eff_total > 0 and cur_done >= eff_total):
                                    last_report = now
                                    pct = min(0.95, float(cur_done) / float(eff_total)) if eff_total > 0 else 0.5
                                    pct_int = int(pct * 100)
                                    _ota_bump(
                                        step=3,
                                        progress=pct,
                                        downloaded_bytes=cur_done,
                                        total_bytes=eff_total or cur_done,
                                        active_mirror=label,
                                        status=f"正在下载{part_tag}：{pct_int}% · {ota_format_size(cur_done)} / {ota_format_size(eff_total or cur_done)} · 线路：{label}",
                                    )
                    finally:
                        resp.close()
                    if part_sha and part_hasher.hexdigest().lower() != str(part_sha).strip().lower():
                        raise ValueError("分卷完整性校验未通过")
                    return part_done, label
                except Exception:
                    last_errs.append(f"{label}未响应")
                    if os.path.exists(out_path):
                        try:
                            os.remove(out_path)
                        except Exception:
                            pass
                    continue
            raise RuntimeError(" | ".join(last_errs[:2]) or "下载线路均未响应")

        def _worker():
            tmp_zip = os.path.join(ota_episodes_root(), f"{ep_id}.download.zip")
            part_files = []
            try:
                if parts:
                    # 多分卷顺序下载 -> 拼接 -> 整包 SHA-256 校验
                    accum_done = 0
                    used_label = "国内镜像加速"
                    for p_idx, part in enumerate(parts, start=1):
                        p_path = os.path.join(ota_episodes_root(), f"{ep_id}.part{p_idx:02d}.tmp")
                        part_files.append(p_path)
                        p_urls = _ota_build_url_candidates(part.get("url"), part.get("fallback_urls"))
                        p_done, used_label = _download_single_stream(
                            p_urls, p_path, accum_done, declared_size,
                            part_sha=part.get("sha256", ""),
                            part_tag=f"（分卷 {p_idx}/{len(parts)}）",
                        )
                        accum_done += p_done
                    with open(tmp_zip, "wb") as merged_f:
                        for p_path in part_files:
                            with open(p_path, "rb") as pf:
                                shutil.copyfileobj(pf, merged_f, 65536)
                else:
                    _, used_label = _download_single_stream(candidates, tmp_zip, 0, declared_size)

                _ota_bump(
                    step=3,
                    progress=0.97,
                    active_mirror=used_label,
                    status=f"正在校验并整理《{ep_title}》剧集文件…",
                )
                dest_dir, ep_data, actual_sha, total_size = _ota_extract_zip_safely(
                    tmp_zip, ep_id, expected_sha256=expected_sha
                )
                _ota_register_installed(ep_id, ep, ep_data, dest_dir, actual_sha, total_size)
                _ota_bump(
                    save_persistent=True,
                    step=4,
                    downloading=False,
                    downloading_ep_id=None,
                    progress=1.0,
                    downloaded_bytes=total_size,
                    total_bytes=total_size,
                    active_mirror=used_label,
                    status=f"《{ep_title}》准备就绪！无需重启，直接点击「立即观看」即可开播",
                    error="",
                )
            except Exception as exc:
                _ota_bump(
                    step=0,
                    downloading=False,
                    downloading_ep_id=None,
                    progress=0.0,
                    status=f"《{ep_title}》下载未成功，请检查网络后重试",
                    error=str(exc) or "全部加速线路均未响应，请稍后重试",
                )
            finally:
                for p_path in part_files + [tmp_zip]:
                    if os.path.exists(p_path):
                        try:
                            os.remove(p_path)
                        except Exception:
                            pass

        t = threading.Thread(target=_worker, name=f"shiomi-ota-dl-{ep_id}", daemon=True)
        t.start()

    def ota_poll_ui_tick():
        """由 Screen timer 在主线程高频轮询，状态变更或正在传输时保证进度条丝滑刷新。"""
        global _ota_last_ui_rev, _ota_pending_persist_save
        need_save = False
        changed = False
        busy = False
        with _ota_lock:
            busy = bool(ota_state["checking"] or ota_state["downloading"])
            if ota_state["rev"] != _ota_last_ui_rev:
                _ota_last_ui_rev = ota_state["rev"]
                changed = True
            if _ota_pending_persist_save:
                _ota_pending_persist_save = False
                need_save = True
        if need_save:
            try:
                renpy.save_persistent()
            except Exception:
                pass
        if changed or busy:
            renpy.restart_interaction()

    def ota_get_installed_info(ep_id):
        installed = persistent.installed_episodes or {}
        info = installed.get(ep_id)
        if not info:
            return None
        ep_dir = ota_episode_dir(ep_id)
        if not os.path.isfile(os.path.join(ep_dir, "episode.json")):
            return None
        return info

    def ota_get_catalog():
        """合并云端目录、离线缓存目录与本地已安装剧集，断网时也能查看并播放已下载剧集。"""
        snap = ota_snapshot()
        manifest = snap.get("manifest") or persistent.ota_latest_manifest or {}
        by_id = {}
        order = []

        for ep in manifest.get("episodes") or []:
            eid = ep.get("id")
            if not eid:
                continue
            by_id[eid] = dict(ep)
            order.append(eid)

        for eid, info in (persistent.installed_episodes or {}).items():
            if not os.path.isfile(os.path.join(ota_episode_dir(eid), "episode.json")):
                continue
            if eid not in by_id:
                by_id[eid] = dict(info)
                order.append(eid)

        items = []
        for eid in order:
            ep = dict(by_id[eid])
            inst = ota_get_installed_info(eid)
            ep["is_installed"] = bool(inst)
            ep["is_watched"] = bool(inst and inst.get("watched"))
            ep["installed_version"] = inst.get("version", "") if inst else ""
            remote_ver = str(ep.get("version") or "1.0.0")
            ep["has_update"] = bool(inst and ota_version_gt(remote_ver, inst.get("version", "0.0.0")))
            items.append(ep)
        return items

    def ota_update_badge_count():
        snap = ota_snapshot()
        count = 1 if snap.get("apk_update_available") else 0
        for ep in ota_get_catalog():
            if not ep.get("is_installed") or ep.get("has_update"):
                count += 1
        return count

    def ota_mark_episode_watched(ep_id):
        installed = dict(persistent.installed_episodes or {})
        if ep_id in installed:
            rec = dict(installed[ep_id])
            rec["watched"] = True
            installed[ep_id] = rec
            persistent.installed_episodes = installed
            try:
                renpy.save_persistent()
            except Exception:
                pass

    ## -----------------------------------------------------------------------
    ## 汐见书阁 · 考研陪伴日签（温柔克制、不内卷、一键开关）
    ## -----------------------------------------------------------------------
    KAOYAN_TARGET_DATE = datetime.date(2027, 12, 19)
    store.kaoyan_note_offset = 0

    KAOYAN_DAILY_NOTES = [
        (
            "shiori",
            "白露 栞",
            "gui/textbox/badge_shiori.png",
            "#78D2FF",
            "不用和海浪赛跑哦。今天只要安静翻完手边这一页，风铃就会替你记住这份澄澈的努力。",
        ),
        (
            "honoka",
            "浅羽 穗花",
            "gui/textbox/badge_honoka.png",
            "#FFB3C6",
            "学累了就泡杯温热的白桃茶歇一会儿吧。把今天的笔记夹进秋樱书签里，明天翻开时，我们还在同一页重逢。",
        ),
        (
            "hina",
            "日向 阳菜",
            "gui/textbox/badge_hina.png",
            "#FFB066",
            "背书背到卡壳的时候，就去吹五分钟海风、晒晒太阳吧！充完电回来，思路马上就会像柠檬汽水一样冒泡泡啦！",
        ),
        (
            "rion",
            "星野 凛音",
            "gui/textbox/badge_rion.png",
            "#A8B4FF",
            "……才不是催你学习呢。只是按自己的节奏，每天把错题本稳稳理顺一点点，到十二月的时候，你一定会比想象中更从容。",
        ),
        (
            "shiori",
            "白露 栞",
            "gui/textbox/badge_shiori.png",
            "#78D2FF",
            "汐见书阁靠海的那张木桌一直替你留着位置。哪怕今天只多弄懂了一个概念，也是很棒的前进。",
        ),
        (
            "honoka",
            "浅羽 穗花",
            "gui/textbox/badge_honoka.png",
            "#FFB3C6",
            "不需要每一天都满分呀，认真生活、好好吃饭、按时睡觉的你，本身就已经闪闪发光了呢。",
        ),
        (
            "hina",
            "日向 阳菜",
            "gui/textbox/badge_hina.png",
            "#FFB066",
            "来，击个掌！今天也顺利打卡啦——晚上奖励自己看一集汐见剧场，或者听首风铃音乐盒放松一下吧！",
        ),
        (
            "rion",
            "星野 凛音",
            "gui/textbox/badge_rion.png",
            "#A8B4FF",
            "如果偶尔觉得焦虑，就深呼吸把书合上十分钟。星光从来不是一瞬间亮起来的，我也一直在这里陪着你。",
        ),
    ]

    def get_kaoyan_daily_note():
        today = datetime.date.today()
        days_left = (KAOYAN_TARGET_DATE - today).days
        idx = (today.toordinal() + int(store.kaoyan_note_offset)) % len(KAOYAN_DAILY_NOTES)
        hid, name, badge, color, quote = KAOYAN_DAILY_NOTES[idx]
        if days_left > 0:
            countdown = f"距 2027 年 12 月考研还有 {days_left} 天  ·  按自己的节奏慢慢走"
        elif days_left == 0:
            countdown = "2027 年 12 月考研启程之日  ·  愿汐见海风伴你从容落笔"
        else:
            countdown = "汐见书阁常伴左右  ·  愿每一段奔赴都温柔闪光"
        return {
            "days_left": days_left,
            "countdown": countdown,
            "heroine_id": hid,
            "name": name,
            "badge": badge,
            "color": color,
            "quote": quote,
        }

    def cycle_kaoyan_daily_note():
        store.kaoyan_note_offset = (int(store.kaoyan_note_offset) + 1) % len(KAOYAN_DAILY_NOTES)
        play_ui_sfx("page")
        renpy.restart_interaction()
