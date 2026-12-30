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
    import re as _ota_re
    import shutil
    import ssl
    import sys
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
        "https://gcore.jsdelivr.net/gh/seven-2077/seabreeze-windchime@main/ota/manifest.json",
        "https://fastly.jsdelivr.net/gh/seven-2077/seabreeze-windchime@main/ota/manifest.json",
        "https://gh-proxy.org/https://raw.githubusercontent.com/seven-2077/seabreeze-windchime/main/ota/manifest.json",
        "https://v6.gh-proxy.com/https://raw.githubusercontent.com/seven-2077/seabreeze-windchime/main/ota/manifest.json",
        "https://raw.githubusercontent.com/seven-2077/seabreeze-windchime/main/ota/manifest.json",
    ]

    OTA_ROUTE_OPTIONS = [
        ("auto", "自动优选"),
        ("mirror1", "加速线路一"),
        ("mirror2", "加速线路二"),
        ("direct", "官方直连"),
    ]

    _OTA_DEAD_HOSTS = ("ghfast.top", "cdn.jsdelivr.net")

    def _ota_route_priority(url):
        mode = str(getattr(persistent, "ota_route_mode", "auto") or "auto")
        u = str(url or "")
        for dead_h in _OTA_DEAD_HOSTS:
            if dead_h in u:
                return 120
        # 若某加速域名在本会话内已发生 DNS/超时失败，自动降权排至末尾避免反复卡顿
        for bad_host in list(_ota_bad_mirror_hosts):
            if bad_host and bad_host in u:
                return 99
        is_cdn = ("gcore.jsdelivr.net" in u) or ("fastly.jsdelivr.net" in u) or ("testingcf.jsdelivr.net" in u)
        is_m1 = ("gh-proxy.org" in u)
        is_m2 = ("v6.gh-proxy.com" in u) or ("cdn.gh-proxy.com" in u) or ("wget.la" in u) or ("gh-proxy.com" in u)
        is_direct = not (is_cdn or is_m1 or is_m2)
        if _reading.catalog and "/ota/v2/" in u:
            # v2 只有两条固定 CDN 和项目直连，不能沿用旧转发站的排序。
            host = "gcore" if "gcore.jsdelivr.net" in u else ("fastly" if "fastly.jsdelivr.net" in u else "raw")
            preferences = {"mirror2": ("fastly", "gcore", "raw"), "direct": ("raw", "gcore", "fastly")}
            return preferences.get(mode, ("gcore", "fastly", "raw")).index(host)
        if mode == "mirror1":
            return 0 if is_cdn else (1 if is_m1 else (2 if is_m2 else 3))
        if mode == "mirror2":
            return 0 if is_m1 else (1 if is_m2 else (2 if is_cdn else 3))
        if mode == "direct":
            return 0 if is_direct else (1 if is_cdn else (2 if is_m1 else 3))
        # auto: 极速 CDN (gcore/fastly) -> 国内加速一 (gh-proxy.org) -> 国内加速二 (v6.gh-proxy.com) -> 官方直连
        return 0 if is_cdn else (1 if is_m1 else (2 if is_m2 else 3))

    def _ota_note_mirror_failure(url, exc):
        """记录本会话内 DNS 失效或超时的镜像域名，后续请求自动后置。"""
        err_s = str(exc or "").lower()
        if (
            "getaddrinfo" in err_s
            or "nodename nor servname" in err_s
            or "name or service not known" in err_s
            or "timed out" in err_s
            or "10054" in err_s
        ):
            for host in (
                "ghfast.top",
                "gh-proxy.com",
                "cdn.jsdelivr.net",
                "gcore.jsdelivr.net",
                "fastly.jsdelivr.net",
                "gh-proxy.org",
                "v6.gh-proxy.com",
                "cdn.gh-proxy.com",
                "wget.la",
            ):
                if host in str(url or ""):
                    _ota_bad_mirror_hosts.add(host)

    def ota_get_manifest_urls():
        if _reading.catalog:
            return sorted([u.replace("/ota/manifest.json", "/ota/v2/manifest.json") for u in OTA_MANIFEST_URLS
                           if u.startswith(("https://raw.githubusercontent.com/", "https://gcore.jsdelivr.net/", "https://fastly.jsdelivr.net/"))],
                          key=_ota_route_priority)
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

    OTA_USER_AGENT = "ShiomiWindchime-OTA/2 (RenPy)"

    _OTA_MAIN_THREAD_ID = threading.get_ident()
    _ota_lock = threading.Lock()
    _ota_auto_check_started = False
    _ota_last_ui_rev = -1
    _ota_pending_persist_save = False
    _ota_pending_hotpatch_meta = None
    _ota_pending_persist_fields = {}
    _ota_pending_ep_records = {}
    _ota_pending_voice_records = {}
    _ota_pending_asset_records = {}
    _ota_hotpatch_installed_this_session = False
    _ota_last_check_ok_ts = 0.0
    _ota_last_check_fail_ts = 0.0
    _ota_fail_backoff_sec = 15.0
    _ota_last_tick_mono = time.monotonic()
    _ota_last_net_online = None
    _ota_network_probe_override = None
    _ota_wifi_probe_override = None
    _ota_auto_download_running = False
    _ota_bad_mirror_hosts = set()
    _OTA_DIR_SIZE_CACHE = {}
    _OTA_SHARED_ASSET_INDEX = None

    ota_state = {
        "rev": 0,
        "step": 0,
        "auto_next": None,
        "checking": False,
        "downloading": False,
        "downloading_ep_id": None,
        "downloading_voice_id": None,
        "downloading_asset_id": None,
        "progress": 0.0,
        "downloaded_bytes": 0,
        "total_bytes": 0,
        "status": "点击右上角「检查更新」同步最新剧集",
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
        "apk_ready_install": False,
        "apk_downloaded_path": "",
        "apk_downloaded_version": "",
        "hotpatch_available": False,
        "hotpatch_version": "",
        "hotpatch_notes": "",
        "hotpatch_size_bytes": 0,
        "hotpatch_info": None,
        "hotpatch_ready_restart": False,
    }

    def _ota_is_main_thread():
        return threading.get_ident() == _OTA_MAIN_THREAD_ID

    def _ota_queue_or_apply_persistent(fields=None, ep_rec=None, voice_rec=None, asset_rec=None):
        """主线程直接写入 persistent；后台线程仅入队受锁保护的待提交变更，杜绝跨线程修改 Ren'Py Persistent 对象。"""
        global _ota_pending_persist_save
        if _ota_is_main_thread():
            if fields:
                for fk, fv in fields.items():
                    setattr(persistent, fk, fv)
            if ep_rec:
                eid, rec = ep_rec
                inst = dict(persistent.installed_episodes or {})
                prev = inst.get(eid) or {}
                merged = dict(rec)
                if "watched" not in merged:
                    merged["watched"] = bool(prev.get("watched", False))
                inst[eid] = merged
                persistent.installed_episodes = inst
            if voice_rec:
                pid, rec = voice_rec
                inst = dict(persistent.installed_voice_packs or {})
                inst[pid] = dict(rec)
                persistent.installed_voice_packs = inst
            if asset_rec:
                pid, rec = asset_rec
                inst = dict(persistent.installed_asset_packs or {})
                inst[pid] = dict(rec)
                persistent.installed_asset_packs = inst
            return

        with _ota_lock:
            if fields:
                _ota_pending_persist_fields.update(fields)
            if ep_rec:
                eid, rec = ep_rec
                _ota_pending_ep_records[eid] = dict(rec)
            if voice_rec:
                pid, rec = voice_rec
                _ota_pending_voice_records[pid] = dict(rec)
            if asset_rec:
                pid, rec = asset_rec
                _ota_pending_asset_records[pid] = dict(rec)
            _ota_pending_persist_save = True

    def _ota_effective_installed_episodes():
        base = dict(persistent.installed_episodes or {}) if isinstance(persistent.installed_episodes, _py_builtins.dict) else {}
        with _ota_lock:
            pending = dict(_ota_pending_ep_records)
        for eid, rec in pending.items():
            prev = base.get(eid) or {}
            merged = dict(rec)
            if "watched" not in merged:
                merged["watched"] = bool(prev.get("watched", False))
            base[eid] = merged
        return base

    def _ota_effective_installed_voice_packs():
        base = dict(persistent.installed_voice_packs or {}) if isinstance(persistent.installed_voice_packs, _py_builtins.dict) else {}
        with _ota_lock:
            pending = dict(_ota_pending_voice_records)
        base.update(pending)
        return base

    def _ota_effective_installed_asset_packs():
        base = dict(persistent.installed_asset_packs or {}) if isinstance(persistent.installed_asset_packs, _py_builtins.dict) else {}
        with _ota_lock:
            pending = dict(_ota_pending_asset_records)
        base.update(pending)
        return base

    def _ota_effective_cached_manifest():
        if _reading.catalog:
            return _reading.catalog
        with _ota_lock:
            queued_mf = _ota_pending_persist_fields.get("ota_latest_manifest")
        if isinstance(queued_mf, _py_builtins.dict):
            return queued_mf
        return persistent.ota_latest_manifest if isinstance(persistent.ota_latest_manifest, _py_builtins.dict) else None

    def ota_flush_pending_persistent():
        """在主线程安全落盘所有后台线程提交的 persistent 变更与热补丁防变砖校验标记（不触发 restart_interaction，阅读中零打断）。"""
        global _ota_pending_persist_save, _ota_pending_hotpatch_meta, _ota_hotpatch_installed_this_session
        if not _ota_is_main_thread():
            return False
        need_save = False
        pending_hp = None
        fields = None
        ep_recs = None
        vp_recs = None
        ap_recs = None
        with _ota_lock:
            if _ota_pending_hotpatch_meta is not None:
                pending_hp = _ota_pending_hotpatch_meta
                _ota_pending_hotpatch_meta = None
                need_save = True
            if _ota_pending_persist_fields:
                fields = dict(_ota_pending_persist_fields)
                _ota_pending_persist_fields.clear()
                need_save = True
            if _ota_pending_ep_records:
                ep_recs = dict(_ota_pending_ep_records)
                _ota_pending_ep_records.clear()
                need_save = True
            if _ota_pending_voice_records:
                vp_recs = dict(_ota_pending_voice_records)
                _ota_pending_voice_records.clear()
                need_save = True
            if _ota_pending_asset_records:
                ap_recs = dict(_ota_pending_asset_records)
                _ota_pending_asset_records.clear()
                need_save = True
            if _ota_pending_persist_save:
                _ota_pending_persist_save = False
                need_save = True

        if fields:
            for fk, fv in fields.items():
                setattr(persistent, fk, fv)
        if ep_recs:
            inst = dict(persistent.installed_episodes or {})
            for eid, rec in ep_recs.items():
                prev = inst.get(eid) or {}
                merged = dict(rec)
                if "watched" not in merged:
                    merged["watched"] = bool(prev.get("watched", False))
                inst[eid] = merged
            persistent.installed_episodes = inst
        if vp_recs:
            inst_v = dict(persistent.installed_voice_packs or {})
            inst_v.update(vp_recs)
            persistent.installed_voice_packs = inst_v
        if ap_recs:
            inst_a = dict(persistent.installed_asset_packs or {})
            inst_a.update(ap_recs)
            persistent.installed_asset_packs = inst_a
        if pending_hp is not None:
            hp_files, hp_ver_applied = pending_hp
            persistent.hotpatch_installed_files = list(hp_files)
            persistent.hotpatch_version = str(hp_ver_applied or "")
            persistent.hotpatch_pending_verify = True
            persistent.hotpatch_boot_attempts = 0
            _ota_hotpatch_installed_this_session = True
        if need_save:
            try:
                renpy.save_persistent()
            except Exception:
                pass
        return need_save

    if ota_flush_pending_persistent not in config.quit_callbacks:
        config.quit_callbacks.append(ota_flush_pending_persistent)
        global _ota_pending_persist_save, _ota_pending_hotpatch_meta
    def _ota_bump(save_persistent=False, hotpatch_persist=None, **updates):
        global _ota_pending_persist_save, _ota_pending_hotpatch_meta
        with _ota_lock:
            for k, v in updates.items():
                ota_state[k] = v
            ota_state["rev"] += 1
            if hotpatch_persist is not None:
                _ota_pending_hotpatch_meta = hotpatch_persist
                _ota_pending_persist_save = True
            if save_persistent:
                _ota_pending_persist_save = True
        if (save_persistent or hotpatch_persist is not None) and _ota_is_main_thread():
            ota_flush_pending_persistent()

    def ota_snapshot():
        with _ota_lock:
            return dict(ota_state)

    def ota_is_busy():
        with _ota_lock:
            return bool(ota_state["checking"] or ota_state["downloading"] or _ota_auto_download_running)

    def ota_episodes_root():
        root = os.path.join(config.savedir, "ota_episodes")
        try:
            os.makedirs(root, exist_ok=True)
        except Exception:
            pass
        return root

    def ota_episode_dir(ep_id):
        if _reading.shelf is not None and ep_id:
            return str(_reading.shelf.folder(ep_id))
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

    def _ota_urlopen(url, timeout=12, extra_headers=None):
        headers = {
            "User-Agent": OTA_USER_AGENT,
            "Cache-Control": "no-cache",
        }
        if extra_headers:
            headers.update(extra_headers)
        req = urllib.request.Request(url, headers=headers)
        ctx, _unverified = _ota_build_ssl_context()
        if _reading.catalog and (_unverified or not str(url).startswith("https://")):
            raise ValueError("暂时无法验证更新来源")
        if ctx is not None:
            return urllib.request.urlopen(req, timeout=timeout, context=ctx)
        return urllib.request.urlopen(req, timeout=timeout)

    def _ota_mirror_label(url):
        u = str(url or "")
        if _reading.catalog and "/ota/v2/" in u:
            if "gcore.jsdelivr.net" in u:
                return "加速线路一"
            if "fastly.jsdelivr.net" in u:
                return "加速线路二"
        if "gcore.jsdelivr.net" in u or "fastly.jsdelivr.net" in u or "testingcf.jsdelivr.net" in u:
            return "极速 CDN"
        if "gh-proxy.org" in u:
            return "国内加速一"
        if "v6.gh-proxy.com" in u or "cdn.gh-proxy.com" in u or "wget.la" in u or "gh-proxy.com" in u:
            return "国内加速二"
        if "jsdelivr.net" in u:
            return "极速 CDN"
        return "官方直连"

    def ota_apk_channel_matches():
        return not _reading.catalog or _reading.channel == "android"

    def ota_has_apk_update():
        if not ota_apk_channel_matches():
            return False
        snap = ota_snapshot()
        if snap.get("apk_update_available"):
            return True
        manifest = snap.get("manifest") or _ota_effective_cached_manifest() or {}
        latest_apk = str(snap.get("latest_apk_version") or manifest.get("latest_apk_version") or "").strip()
        return bool(latest_apk and ota_version_gt(latest_apk, config.version))

    def ota_get_apk_info():
        snap = ota_snapshot()
        live_manifest = snap.get("manifest") if isinstance(snap.get("manifest"), _py_builtins.dict) else None
        cached_manifest = _ota_effective_cached_manifest()
        manifest = _reading.catalog or live_manifest or cached_manifest or {}
        raw_latest = str(snap.get("latest_apk_version") or manifest.get("latest_apk_version") or "").strip()
        latest_ver = raw_latest or config.version
        size_bytes = int(manifest.get("latest_apk_size_bytes") or 0) if _reading.catalog else 0
        size_mb = (size_bytes + 1048575) // 1048576 if size_bytes else int(snap.get("latest_apk_size_mb") or manifest.get("latest_apk_size_mb") or 240)
        notes = str(snap.get("latest_apk_notes") or manifest.get("latest_apk_notes") or "包含最新体验优化与功能升级").strip()
        direct_url = str(snap.get("latest_apk_url") or manifest.get("latest_apk_url") or OTA_RELEASES_WEB_URL).strip()
        mirrors = list(snap.get("latest_apk_mirrors") or manifest.get("latest_apk_mirrors") or [])
        if _reading.catalog:
            direct_url = manifest.get("latest_apk_url") or OTA_RELEASES_WEB_URL
            mirrors = []
        has_upd = ota_has_apk_update()
        err_msg = str(snap.get("error") or "").strip()
        last_check = str(getattr(persistent, "ota_last_check", "") or "").strip()
        is_cached = bool(live_manifest is None and cached_manifest is not None and raw_latest)
        if _reading.catalog and not _reading.last_synced:
            is_cached = bool(last_check)
            if snap.get("offline"):
                check_state = "offline"
            elif err_msg:
                check_state = "error"
            else:
                check_state = "unchecked"
        elif not ota_apk_channel_matches() and raw_latest:
            check_state = "other_channel"
        elif has_upd:
            check_state = "has_update"
        elif raw_latest:
            check_state = "up_to_date"
        elif _reading.catalog and _reading.last_synced:
            check_state = "no_release"
        elif err_msg:
            check_state = "error"
        else:
            check_state = "unchecked"
        return {
            "has_update": has_upd,
            "check_state": check_state,
            "is_cached": is_cached,
            "last_check": last_check,
            "error": err_msg,
            "version": latest_ver,
            "size_mb": size_mb,
            "size_bytes": size_bytes,
            "sha256": str(manifest.get("latest_apk_sha256") or "").strip().lower(),
            "notes": notes,
            "direct_url": direct_url,
            "mirrors": mirrors,
            "ready_install": bool(snap.get("apk_ready_install") and snap.get("apk_downloaded_version") == raw_latest and snap.get("apk_downloaded_path") and os.path.isfile(str(snap.get("apk_downloaded_path") or ""))),
            "downloaded_path": str(snap.get("apk_downloaded_path") or ""),
            "downloaded_version": str(snap.get("apk_downloaded_version") or ""),
        }

    def ota_get_apk_download_url(prefer_mirror=True):
        info = ota_get_apk_info()
        direct_url = info["direct_url"] or OTA_RELEASES_WEB_URL
        mirrors = [str(u).strip() for u in (info.get("mirrors") or []) if str(u).strip()]
        mode = str(getattr(persistent, "ota_route_mode", "auto") or "auto")
        if _reading.catalog or not prefer_mirror or mode == "direct":
            return direct_url
        if mode == "mirror2":
            for u in mirrors:
                if "gh-proxy.org" in u or "v6.gh-proxy.com" in u:
                    return u
            if direct_url.startswith("https://github.com/"):
                return "https://gh-proxy.org/" + direct_url
        if mirrors:
            for u in mirrors:
                if not any(dh in u for dh in _OTA_DEAD_HOSTS):
                    return u
        if direct_url.startswith("https://github.com/"):
            return "https://gh-proxy.org/" + direct_url
        return direct_url

    def _ota_parse_week_ep(ep):
        """解析剧集的 (week_num, ep_in_week)，兼容旧 ID（s2_ep01 -> W1E1, w02_ep01 -> W2E1）与 code 字段（W01 · EP.01）。"""
        code = str(ep.get("code") or "").strip()
        m = _ota_re.search(r"[Ww]\s*0*(\d+)\D+[Ee][Pp]\.?\s*0*(\d+)", code)
        if m:
            return int(m.group(1)), int(m.group(2))
        eid = str(ep.get("id") or "").strip().lower()
        m = _ota_re.match(r"^w0*(\d+)_ep0*(\d+)$", eid)
        if m:
            return int(m.group(1)), int(m.group(2))
        m = _ota_re.match(r"^s2_ep0*(\d+)$", eid)
        if m:
            return 1, int(m.group(1))
        try:
            return 0, int(ep.get("episode") or 0)
        except Exception:
            return 0, 0

    def _ota_episode_sort_key(ep):
        """按季、周次、周内集号稳定递增排序，确保前两周不再交错排列、按月筛选后仍按时间递增。"""
        try:
            season = int(ep.get("season") or 2)
        except Exception:
            season = 2
        week_num, ep_in_week = _ota_parse_week_ep(ep)
        try:
            raw_ep = int(ep.get("episode") or 0)
        except Exception:
            raw_ep = 0
        m_key, _ = ota_get_episode_month(ep)
        sd = str(ep.get("story_date") or "")
        dm = _ota_re.search(r"(\d+)\s*月\s*(\d+)\s*日", sd) or _ota_re.search(r"(\d+)\.(\d+)", sd)
        sd_tuple = (int(dm.group(1)), int(dm.group(2))) if dm else (99, 99)
        return (season, week_num if week_num > 0 else 999, ep_in_week if ep_in_week > 0 else raw_ep, m_key, sd_tuple, str(ep.get("id") or ""))

    def ota_format_episode_badge(ep):
        try:
            week_num, ep_in_week = _ota_parse_week_ep(ep)
            if week_num > 0 and ep_in_week > 0:
                return f"第 {week_num} 周 · 第 {ep_in_week} 集"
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

    def ota_latest_playable_checkpoint():
        """每集断点才是进度来源。另一集完结、撤回或被清理后，继续寻找可读的断点。"""
        progress = persistent.ota_progress or {}
        legacy = persistent.ota_latest_checkpoint or {}
        candidates = dict(progress)
        if legacy.get("id") and legacy["id"] not in candidates:
            candidates[legacy["id"]] = legacy
        manifest = ota_snapshot().get("manifest") or persistent.ota_latest_manifest or {}
        revoked = {ep.get("id") for ep in manifest.get("episodes", []) if ep.get("revoked")}
        pending = [(eid, rec) for eid, rec in candidates.items()
                   if isinstance(rec, _py_builtins.dict) and not rec.get("completed")
                   and eid not in revoked and (rec.get("step_id") or rec.get("idx") or rec.get("step"))]
        for eid, rec in sorted(pending, key=lambda item: float(item[1].get("ts") or 0), reverse=True):
            if ota_get_installed_info(eid):
                return dict(rec, id=eid)
        return None

    def _ota_episode_is_active(eid):
        return getattr(store, "ota_in_episode", False) and eid == getattr(store, "ota_active_ep_id", "")

    def _ota_has_local_files(eid):
        ep_dir = ota_episode_dir(eid)
        return os.path.isfile(os.path.join(ep_dir, "versions.json" if _reading.shelf else "episode.json"))

    def _ota_can_clean_episode(eid):
        # 已经看过和正在重看可以同时成立。
        if _ota_episode_is_active(eid):
            return False
        return ota_is_episode_watched(eid) and ota_get_episode_checkpoint(eid) is None

    def _ota_invalidate_dir_size_cache(path=None):
        """清理目录体积缓存，避免 104 集时每次重绘都递归 os.walk。"""
        with _ota_lock:
            if path is None:
                _OTA_DIR_SIZE_CACHE.clear()
            else:
                _OTA_DIR_SIZE_CACHE.pop(str(path), None)

    def _ota_dir_size_bytes(path, use_cache=True):
        key = str(path or "")
        if not key:
            return 0
        if use_cache:
            with _ota_lock:
                cached = _OTA_DIR_SIZE_CACHE.get(key)
            if cached is not None:
                return cached
        total = 0
        if os.path.isdir(key):
            for root, _dirs, files in os.walk(key):
                for fn in files:
                    try:
                        total += os.path.getsize(os.path.join(root, fn))
                    except Exception:
                        pass
        with _ota_lock:
            _OTA_DIR_SIZE_CACHE[key] = total
        return total

    def ota_get_storage_summary():
        """统计已下载追更剧集的手机磁盘占用与可清理的已看完剧集空间。"""
        installed = _ota_effective_installed_episodes()
        total_bytes = 0
        installed_count = 0
        completed_count = 0
        completed_bytes = 0
        for eid in installed:
            ep_dir = ota_episode_dir(eid)
            if not _ota_has_local_files(eid):
                continue
            sz = _ota_dir_size_bytes(ep_dir)
            total_bytes += sz
            installed_count += 1
            if _ota_can_clean_episode(eid):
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
        ota_flush_pending_persistent()
        if _reading.shelf and (not _ota_can_clean_episode(ep_id) or ota_is_busy()):
            if notify:
                renpy.notify("正在阅读或等待续读的剧集会保留。")
            return None
        ep_dir = ota_episode_dir(ep_id)
        freed = _ota_dir_size_bytes(ep_dir)
        if os.path.isdir(ep_dir):
            shutil.rmtree(ep_dir, ignore_errors=True)
        _ota_invalidate_dir_size_cache(ep_dir)
        if _reading.shelf:
            _reading.shelf.invalidate(ep_id)
        if "ota_invalidate_episode_data_cache" in globals():
            ota_invalidate_episode_data_cache(ep_id)
        if notify:
            renpy.notify(f"已释放本地空间 {ota_format_size(freed)}（通关记录与进度已保留，随时可重下）")
        _ota_bump(status=f"已释放本集空间 {ota_format_size(freed)}，观看记录完整保留")
        renpy.restart_interaction()
        return None

    def ota_clean_completed_episodes():
        """一键清理所有已看完剧集的本地磁盘文件，保留 persistent.ota_progress 与通关标记。"""
        ota_flush_pending_persistent()
        installed = persistent.installed_episodes if isinstance(persistent.installed_episodes, _py_builtins.dict) else {}
        freed = 0
        cleaned = 0
        for eid in list(installed):
            ep_dir = ota_episode_dir(eid)
            if not _ota_has_local_files(eid):
                continue
            if _ota_can_clean_episode(eid):
                freed += _ota_dir_size_bytes(ep_dir)
                shutil.rmtree(ep_dir, ignore_errors=True)
                _ota_invalidate_dir_size_cache(ep_dir)
                if _reading.shelf:
                    _reading.shelf.invalidate(eid)
                if "ota_invalidate_episode_data_cache" in globals():
                    ota_invalidate_episode_data_cache(eid)
                cleaned += 1
        if cleaned > 0:
            renpy.notify(f"已清理 {cleaned} 集已看完内容，释放 {ota_format_size(freed)}（进度与通关记录均已保留）")
            _ota_bump(status=f"已清理 {cleaned} 集已看完剧集，共释放 {ota_format_size(freed)}")
        else:
            renpy.notify("当前没有可清理的已看完剧集缓存")
        renpy.restart_interaction()
        return None

    def _ota_build_url_candidates(url_str, extra_fallbacks=None):
        candidates = []
        primary = str(url_str or "").strip()
        if primary:
            candidates.append(primary)
            if primary.startswith("https://github.com/"):
                candidates.append("https://gh-proxy.org/" + primary)
                candidates.append("https://v6.gh-proxy.com/" + primary)
        for fb in (extra_fallbacks or []):
            u = str(fb or "").strip()
            if not u:
                continue
            # 跳过已知停服/被重置的失效域名，避免无谓阻塞
            if any(dh in u for dh in _OTA_DEAD_HOSTS):
                continue
            if u not in candidates:
                candidates.append(u)
        seen = set()
        ordered = []
        for u in candidates:
            if u not in seen:
                seen.add(u)
                ordered.append(u)
        return sorted(ordered, key=_ota_route_priority)

    class _OtaAutoPaused(Exception):
        pass

    def _ota_guard_auto_network():
        if not persistent.ota_auto_download_episodes:
            raise _OtaAutoPaused("自动下载已暂停")
        if persistent.ota_wifi_only and not ota_is_on_wifi():
            _ota_bump(auto_next="wifi")
            raise _OtaAutoPaused("恢复 Wi-Fi 后继续下载")

    def _ota_stream_download_with_resume(url_list, out_path, expected_size=0, expect_zip=False, expected_sha256="", timeout=30, on_progress=None, auto=False):
        """通用可靠流式下载器：支持 HTTP Range 206 断点续传（单线路最多重试 3 次）、ZIP 魔数校验、可选 SHA-256 校验自动切线与实时字节回调。"""
        last_err = ""
        exp_sz = int(expected_size or 0)
        exp_sha = str(expected_sha256 or "").strip().lower()
        for url in (url_list or []):
            label = _ota_mirror_label(url)
            for attempt in range(3):
                if auto:
                    _ota_guard_auto_network()
                existing = 0
                if os.path.isfile(out_path):
                    try:
                        existing = os.path.getsize(out_path)
                    except Exception:
                        existing = 0
                if exp_sz > 0 and existing >= exp_sz:
                    existing = 0
                extra_headers = {"Range": f"bytes={existing}-"} if existing > 0 else None
                try:
                    resp = _ota_urlopen(url, timeout=timeout, extra_headers=extra_headers)
                    status_code = getattr(resp, "status", None)
                    if status_code is None and hasattr(resp, "getcode"):
                        status_code = resp.getcode()
                    status_code = int(status_code or 200)
                    resumed = (status_code == 206 and existing > 0)
                    open_mode = "ab" if resumed else "wb"
                    done = existing if resumed else 0
                    hdr_len = resp.headers.get("Content-Length")
                    stream_rem = int(hdr_len) if (hdr_len and str(hdr_len).isdigit()) else 0
                    stream_total = (existing + stream_rem) if resumed else stream_rem
                    eff_total = max(exp_sz, stream_total) if (exp_sz > 0 or stream_total > 0) else 0
                    if on_progress is not None:
                        on_progress(done, eff_total, label)
                    last_rep = 0.0
                    checked_magic = resumed
                    try:
                        with open(out_path, open_mode) as out_f:
                            while True:
                                if auto:
                                    _ota_guard_auto_network()
                                chunk = resp.read(32768)
                                if not chunk:
                                    break
                                if expect_zip and not checked_magic:
                                    checked_magic = True
                                    if not chunk.startswith(b"PK\x03\x04"):
                                        raise ValueError("线路返回了非 ZIP 响应内容")
                                if exp_sz and done + len(chunk) > exp_sz:
                                    raise ValueError("下载内容超过目录声明的大小")
                                out_f.write(chunk)
                                done += len(chunk)
                                if eff_total < done and exp_sz <= 0:
                                    eff_total = done
                                now = time.time()
                                if on_progress is not None and (now - last_rep >= 0.08 or (eff_total > 0 and done >= eff_total)):
                                    last_rep = now
                                    on_progress(done, eff_total or done, label)
                    finally:
                        resp.close()
                    if done <= 0:
                        raise ValueError("下载内容为空")
                    if exp_sz > 0 and done < exp_sz:
                        # 断流未下完，进入下一次 attempt 使用 Range 206 续传
                        last_err = f"{label}: 连接中断（{ota_format_size(done)}/{ota_format_size(exp_sz)}）"
                        continue
                    if exp_sha:
                        _vh = hashlib.sha256()
                        with open(out_path, "rb") as _vf:
                            for _vc in iter(lambda: _vf.read(65536), b""):
                                _vh.update(_vc)
                        if _vh.hexdigest().lower() != exp_sha:
                            try:
                                os.remove(out_path)
                            except Exception:
                                pass
                            if resumed and attempt < 2:
                                last_err = f"{label}: 断点残片版本不一致，正在重新完整拉取"
                                continue
                            last_err = f"{label}: 缓存版本校验不一致，已自动切换下一线路"
                            break
                    if on_progress is not None:
                        on_progress(done, eff_total or done, label)
                    return done, label
                except _OtaAutoPaused:
                    raise
                except urllib.error.HTTPError as herr:
                    if herr.code == 416 and existing > 0:
                        try:
                            os.remove(out_path)
                        except Exception:
                            pass
                        continue
                    _ota_note_mirror_failure(url, herr)
                    last_err = f"{label}: HTTP {herr.code}"
                    break
                except Exception as exc:
                    _ota_note_mirror_failure(url, exc)
                    last_err = f"{label}: {exc}"
                    # 若已下载了一部分且是读超时，允许同线路再试一次断点续传；否则立刻切换下一线路
                    cur_sz = os.path.getsize(out_path) if os.path.isfile(out_path) else 0
                    if cur_sz > existing and attempt < 2:
                        continue
                    break
            # 切换线路前保留已下载的半截文件（若支持 206 且为有效 ZIP 头），否则清理避免污染下一条线路
            if os.path.isfile(out_path) and expect_zip:
                try:
                    with open(out_path, "rb") as chk_f:
                        head = chk_f.read(4)
                    if head != b"PK\x03\x04":
                        os.remove(out_path)
                except Exception:
                    pass
        raise RuntimeError(last_err or "所有下载线路均未响应")

    def ota_build_download_candidates(ep):
        if _reading.catalog:
            name = ep.get("url") or ""
            if "/ota/v2/episodes/" in name and name.startswith("https://raw.githubusercontent.com/"):
                suffix = "episodes/" + name.rsplit("/", 1)[-1]
                return [url.rsplit("/", 1)[0] + "/" + suffix for url in ota_get_manifest_urls()]
            return [name]
        return _ota_build_url_candidates(ep.get("url"), ep.get("fallback_urls"))

    def _ota_extract_zip_safely(zip_path, ep_id, expected_sha256=""):
        if _reading.shelf:
            meta = _reading.listings.get(ep_id)
            if (_reading.blocked or not meta or ep_id in _reading.retired or
                    expected_sha256 != meta.get("sha256") or _ota_episode_is_active(ep_id)):
                raise ValueError("本集正在阅读或目录已经变动，稍后请重新检查。")
            with open(zip_path, "rb") as source:
                payload = source.read(meta["size_bytes"] + 1)
            def preflight(data):
                ota_validate_episode_runtime(ep_id, candidate=data)
                if _reading.listings.get(ep_id) != meta or ep_id in _reading.retired:
                    raise ValueError("内容版本已变化，稍后重试。")
            ep_data = _reading.shelf.install(meta, payload, preflight)
            return ota_episode_dir(ep_id), ep_data, expected_sha256, len(payload)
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

        # 3. 原子替换目标目录 + 运行时资产自动校验回滚（绝不让坏包进手机）
        backup_dir = dest_dir + ".old"
        if os.path.exists(backup_dir):
            shutil.rmtree(backup_dir, ignore_errors=True)
        if os.path.exists(dest_dir):
            os.rename(dest_dir, backup_dir)
        try:
            os.rename(tmp_dir, dest_dir)
            if "ota_validate_episode_runtime" in globals():
                ota_validate_episode_runtime(ep_id)
        except Exception as exc:
            if os.path.exists(dest_dir):
                shutil.rmtree(dest_dir, ignore_errors=True)
            if os.path.exists(backup_dir) and not os.path.exists(dest_dir):
                try:
                    os.rename(backup_dir, dest_dir)
                except Exception:
                    pass
            raise ValueError(f"剧集资源校验失败，已自动回滚：{exc}")
        if os.path.exists(backup_dir):
            shutil.rmtree(backup_dir, ignore_errors=True)

        return dest_dir, ep_data, actual_sha, total_size

    def _ota_register_installed(ep_id, ep_meta, ep_data, dest_dir, actual_sha, total_size):
        existing_all = _ota_effective_installed_episodes()
        prev = existing_all.get(ep_id) or {}
        rec = {
            "id": ep_id,
            "season": ep_meta.get("season", ep_data.get("season", 2)),
            "episode": ep_meta.get("episode", ep_data.get("episode", 1)),
            "code": ep_meta.get("code", ep_data.get("code", ep_id.upper())),
            "title": ep_meta.get("title", ep_data.get("title", ep_id)),
            "subtitle": ep_meta.get("subtitle", ep_data.get("subtitle", "")),
            "synopsis": ep_meta.get("synopsis", ep_data.get("synopsis", "")),
            "version": str(ep_meta.get("version", ep_data.get("version", "1.0.0"))),
            "release_date": ep_meta.get("release_date", ep_data.get("release_date", "")),
            "month": ep_meta.get("month") or ep_data.get("month", ""),
            "month_label": ep_meta.get("month_label") or ep_data.get("month_label", ""),
            "story_date": ep_meta.get("story_date") or ep_data.get("story_date", ""),
            "recap_lines": list(ep_meta.get("recap_lines") or ep_data.get("recap_lines") or []),
            "sha256": actual_sha,
            "size_bytes": total_size,
            "path": dest_dir,
            "watched": bool(prev.get("watched", False)),
            "installed_at": time.strftime("%Y-%m-%d %H:%M"),
        }
        if _reading.shelf:
            rec["script_sha256"] = _reading.listings[ep_id]["script_sha256"]
        _ota_queue_or_apply_persistent(ep_rec=(ep_id, rec))
        _ota_invalidate_dir_size_cache(dest_dir)
        if "ota_invalidate_episode_data_cache" in globals():
            ota_invalidate_episode_data_cache(ep_id)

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

    def _ota_merge_month_indexes(manifest):
        """兼容可选 month_indexes 数组：按月子清单自动合并剧集（内联 episodes 100% 兼容）。"""
        if not isinstance(manifest, _py_builtins.dict):
            return manifest
        m_indexes = manifest.get("month_indexes")
        if not isinstance(m_indexes, _py_builtins.list) or not m_indexes:
            return manifest
        merged = dict(manifest)
        base_eps = [dict(e) for e in (manifest.get("episodes") or []) if isinstance(e, _py_builtins.dict)]
        seen_ids = set(e.get("id") for e in base_eps if e.get("id"))

        for entry in m_indexes:
            if not isinstance(entry, _py_builtins.dict):
                continue
            sub_eps = entry.get("episodes")
            if not isinstance(sub_eps, _py_builtins.list):
                url = str(entry.get("url") or "").strip()
                if url:
                    cands = _ota_build_url_candidates(url, entry.get("fallback_urls") or [])
                    for u in cands:
                        try:
                            resp = _ota_urlopen(u, timeout=10)
                            try:
                                raw = resp.read().decode("utf-8", errors="replace")
                            finally:
                                resp.close()
                            parsed = json.loads(raw)
                            if isinstance(parsed, _py_builtins.dict) and isinstance(parsed.get("episodes"), _py_builtins.list):
                                sub_eps = parsed["episodes"]
                                break
                            elif isinstance(parsed, _py_builtins.list):
                                sub_eps = parsed
                                break
                        except Exception:
                            continue
            if isinstance(sub_eps, _py_builtins.list):
                for ep in sub_eps:
                    if not isinstance(ep, _py_builtins.dict):
                        continue
                    eid = ep.get("id")
                    if not eid or eid in seen_ids:
                        continue
                    item = dict(ep)
                    if not item.get("month") and entry.get("month"):
                        item["month"] = entry["month"]
                    if not item.get("month_label") and entry.get("month_label"):
                        item["month_label"] = entry["month_label"]
                    base_eps.append(item)
                    seen_ids.add(eid)
        merged["episodes"] = base_eps
        return merged

    def ota_is_network_connected():
        """检测设备是否处于联网状态（Android 使用 ConnectivityManager，桌面默认在线，支持测试钩子覆盖）。"""
        if _ota_network_probe_override is not None:
            try:
                return bool(_ota_network_probe_override() if callable(_ota_network_probe_override) else _ota_network_probe_override)
            except Exception:
                return False
        if not getattr(renpy, "android", False):
            return True
        try:
            from jnius import autoclass
            PythonActivity = autoclass("org.renpy.android.PythonSDLActivity")
            Context = autoclass("android.content.Context")
            BuildVersion = autoclass("android.os.Build$VERSION")
            act = PythonActivity.mActivity
            if act is None:
                return True
            cm = act.getSystemService(Context.CONNECTIVITY_SERVICE)
            if cm is None:
                return True
            if int(BuildVersion.SDK_INT) >= 23:
                net = cm.getActiveNetwork()
                if net is None:
                    return False
                caps = cm.getNetworkCapabilities(net)
                if caps is None:
                    return False
                NetworkCapabilities = autoclass("android.net.NetworkCapabilities")
                return bool(caps.hasCapability(NetworkCapabilities.NET_CAPABILITY_INTERNET))
            info = cm.getActiveNetworkInfo()
            return bool(info is not None and info.isConnected())
        except Exception:
            return True

    def ota_is_on_wifi():
        """检测当前是否处于 Wi-Fi 网络（Android 使用 ConnectivityManager，桌面默认视为宽带/Wi-Fi，支持测试钩子）。"""
        if _ota_wifi_probe_override is not None:
            try:
                return bool(_ota_wifi_probe_override() if callable(_ota_wifi_probe_override) else _ota_wifi_probe_override)
            except Exception:
                return False
        if not getattr(renpy, "android", False):
            return True
        try:
            from jnius import autoclass
            PythonActivity = autoclass("org.renpy.android.PythonSDLActivity")
            Context = autoclass("android.content.Context")
            BuildVersion = autoclass("android.os.Build$VERSION")
            act = PythonActivity.mActivity
            if act is None:
                return False
            cm = act.getSystemService(Context.CONNECTIVITY_SERVICE)
            if cm is None:
                return False
            if int(BuildVersion.SDK_INT) >= 23:
                net = cm.getActiveNetwork()
                if net is None:
                    return False
                caps = cm.getNetworkCapabilities(net)
                if caps is None:
                    return False
                NetworkCapabilities = autoclass("android.net.NetworkCapabilities")
                return bool(caps.hasTransport(NetworkCapabilities.TRANSPORT_WIFI) or caps.hasTransport(NetworkCapabilities.TRANSPORT_ETHERNET))
            info = cm.getActiveNetworkInfo()
            ConnectivityManager = autoclass("android.net.ConnectivityManager")
            return bool(info is not None and info.isConnected() and info.getType() == ConnectivityManager.TYPE_WIFI)
        except Exception:
            return False

    def ota_toggle_auto_download():
        """切换新剧集后台自动下载开关。"""
        cur = bool(getattr(persistent, "ota_auto_download_episodes", True))
        persistent.ota_auto_download_episodes = not cur
        try:
            renpy.save_persistent()
        except Exception:
            pass
        if persistent.ota_auto_download_episodes:
            renpy.notify("已开启新剧集自动下载")
            ota_maybe_auto_download_episodes()
        else:
            renpy.notify("已关闭新剧集自动下载")
        renpy.restart_interaction()
        return None

    def ota_toggle_wifi_only():
        """切换仅 Wi-Fi 自动下载开关。"""
        cur = bool(getattr(persistent, "ota_wifi_only", True))
        persistent.ota_wifi_only = not cur
        try:
            renpy.save_persistent()
        except Exception:
            pass
        if persistent.ota_wifi_only:
            renpy.notify("已开启仅 Wi-Fi 自动下载")
        else:
            renpy.notify("已允许移动网络自动下载新剧集")
            ota_maybe_auto_download_episodes()
        renpy.restart_interaction()
        return None

    def ota_get_pending_auto_download_episodes():
        """返回需要后台自动下载的新剧集或有更新剧集列表（跳过已看完且已清缓存的剧集）。"""
        pending = []
        for ep in ota_get_catalog():
            if ep.get("requires_upgrade") or ep.get("missing_assets") or not ep.get("url") or _ota_episode_is_active(ep.get("id")):
                continue
            if (not ep.get("is_installed") and not ep.get("is_watched")) or ep.get("has_update"):
                pending.append(ep)
        return pending

    def _ota_download_episode_sync(ep):
        """同步下载、校验并安装单集（供后台自动追更队列顺序调用，复用完整断点续传、进度上报与安全解包链路）。"""
        ep_id = ep.get("id")
        if not ep_id:
            return False
        ep_title = ep.get("title") or ep_id
        expected_sha = str(ep.get("sha256") or "").strip().lower()
        expected_size = int(ep.get("size_bytes") or 0)
        candidates = ota_build_download_candidates(ep)
        tmp_zip = os.path.join(ota_episodes_root(), f"{ep_id}.auto.download.zip")
        paused = False
        try:
            def _on_prog(done, total, label):
                pct = min(0.95, float(done) / float(total)) if total > 0 else 0.5
                _ota_bump(
                    active_mirror=label,
                    downloaded_bytes=done,
                    total_bytes=total if total > 0 else done,
                    progress=pct,
                )

            _done, label = _ota_stream_download_with_resume(
                candidates,
                tmp_zip,
                expected_size=expected_size,
                expect_zip=True,
                expected_sha256=expected_sha,
                timeout=25,
                on_progress=_on_prog,
                auto=bool(_reading.catalog),
            )
            if _ota_episode_is_active(ep_id):
                return False
            dest_dir, ep_data, actual_sha, total_size = _ota_extract_zip_safely(
                tmp_zip, ep_id, expected_sha256=expected_sha
            )
            _ota_register_installed(ep_id, ep, ep_data, dest_dir, actual_sha, total_size)
            _ota_bump(save_persistent=True, active_mirror=label, status=f"已自动下载《{ep_title}》")
            return True
        except _OtaAutoPaused:
            paused = True
            raise
        finally:
            if not paused and os.path.exists(tmp_zip):
                try:
                    os.remove(tmp_zip)
                except Exception:
                    pass

    def ota_maybe_auto_download_episodes(sync_for_test=False, only=None):
        """在满足开关与 Wi-Fi 条件时，后台静默按序自动下载待更新的新剧集。"""
        global _ota_auto_download_running
        if not bool(getattr(persistent, "ota_auto_download_episodes", True)):
            return "disabled"
        pending = ota_get_pending_auto_download_episodes()
        if only:
            pending = [ep for ep in pending if ep.get("id") == only]
        if not pending:
            return "none"
        if bool(getattr(persistent, "ota_wifi_only", True)) and not ota_is_on_wifi():
            _ota_bump(auto_next="wifi", status=f"发现 {len(pending)} 集新剧情（连接 Wi-Fi 后将自动下载）")
            return "waiting_wifi"
        if not ota_is_network_connected():
            return "offline"
        with _ota_lock:
            if _ota_auto_download_running or ota_state["downloading"]:
                return "busy"
            _ota_auto_download_running = True

        def _auto_worker():
            global _ota_auto_download_running
            ok_cnt = 0
            try:
                _ota_bump(
                    step=3,
                    downloading=True,
                    downloading_ep_id=pending[0].get("id"),
                    progress=0.05,
                    downloaded_bytes=0,
                    total_bytes=int(pending[0].get("size_bytes") or 0),
                    status=f"正在自动下载 {len(pending)} 集新剧情…",
                    error="",
                )
                for idx, ep in enumerate(pending, start=1):
                    if not bool(getattr(persistent, "ota_auto_download_episodes", True)):
                        break
                    if bool(getattr(persistent, "ota_wifi_only", True)) and not ota_is_on_wifi():
                        _ota_bump(
                            save_persistent=True, downloading=False, downloading_ep_id=None,
                            auto_next="wifi", step=0, progress=ok_cnt / float(len(pending)),
                            status=f"已下载 {ok_cnt} 集，恢复 Wi-Fi 后继续下载",
                        )
                        return
                    # 排队期间玩家可能已从别集连播到这一集。
                    if _ota_episode_is_active(ep.get("id")):
                        continue
                    _ota_bump(
                        downloading_ep_id=ep.get("id"),
                        downloaded_bytes=0,
                        total_bytes=int(ep.get("size_bytes") or 0),
                        progress=float(idx - 1) / float(max(1, len(pending))),
                        status=f"正在自动下载（{idx}/{len(pending)}）：《{ep.get('title') or ep.get('id')}》…",
                    )
                    try:
                        if _ota_download_episode_sync(ep):
                            ok_cnt += 1
                    except _OtaAutoPaused as exc:
                        _ota_bump(save_persistent=True, downloading=False, downloading_ep_id=None,
                                  step=0, progress=ok_cnt / float(len(pending)), status=str(exc))
                        return
                    except Exception:
                        continue
                _ota_bump(
                    save_persistent=True,
                    step=4 if ok_cnt > 0 else 0,
                    downloading=False,
                    downloading_ep_id=None,
                    progress=1.0 if ok_cnt > 0 else 0.0,
                    status=(f"已自动下载 {ok_cnt} 集新剧情，可随时离线观看" if ok_cnt > 0 else "自动下载暂未完成，稍后将自动重试"),
                )
            finally:
                with _ota_lock:
                    _ota_auto_download_running = False

        if sync_for_test:
            _auto_worker()
            return f"started_sync:{len(pending)}"
        t = threading.Thread(target=_auto_worker, name="shiomi-ota-autodl", daemon=True)
        t.start()
        return f"started:{len(pending)}"

    def ota_maybe_auto_download_hotpatch(sync_for_test=False):
        """Android 端检测到新热补丁且满足自动更新与 Wi-Fi 条件时，后台自动下载并事务化安装（静候重启生效，绝不打断阅读）。"""
        if not ota_hotpatch_supported():
            return "unsupported"
        if not bool(getattr(persistent, "ota_auto_download_episodes", True)):
            return "disabled"
        hp = ota_get_hotpatch_info()
        if hp.get("ready_restart"):
            return "already_ready"
        if not hp.get("has_update") or not hp.get("url"):
            return "none"
        if bool(getattr(persistent, "ota_wifi_only", True)) and not ota_is_on_wifi():
            return "waiting_wifi"
        if not ota_is_network_connected():
            return "offline"
        if ota_is_busy():
            return "busy"

        candidates = _ota_build_url_candidates(hp["url"], hp.get("mirrors"))
        hp_ver = hp.get("version") or "latest"
        old_installed = list(getattr(persistent, "hotpatch_installed_files", None) or [])

        def _hp_auto_worker():
            tmp_zip = os.path.join(ota_episodes_root(), "ui_hotpatch.auto.zip")
            hp_size = int(hp.get("size_bytes") or 0)
            try:
                _ota_bump(
                    step=3,
                    downloading=True,
                    downloading_ep_id="__ui_hotpatch__",
                    progress=0.05,
                    downloaded_bytes=0,
                    total_bytes=hp_size,
                    status=f"正在后台自动下载热补丁 {hp_ver}…",
                    error="",
                )
                def _on_prog(done, total, label):
                    pct = min(0.95, float(done) / float(total)) if total > 0 else 0.5
                    _ota_bump(
                        active_mirror=label,
                        downloaded_bytes=done,
                        total_bytes=total if total > 0 else done,
                        progress=pct,
                    )

                _ota_stream_download_with_resume(
                    candidates,
                    tmp_zip,
                    expected_size=hp_size,
                    expect_zip=True,
                    timeout=25,
                    on_progress=_on_prog,
                )
                installed_files, applied_ver = ota_apply_hotpatch_zip(tmp_zip, hp, old_installed_files=old_installed)
                _ota_bump(
                    save_persistent=True,
                    hotpatch_persist=(installed_files, applied_ver),
                    step=4,
                    downloading=False,
                    downloading_ep_id=None,
                    progress=1.0,
                    hotpatch_available=False,
                    hotpatch_ready_restart=True,
                    status=f"热补丁 {hp_ver} 已自动安装就绪！点击「一键重启」生效",
                    error="",
                )
            except Exception as exc:
                _ota_bump(
                    step=0,
                    downloading=False,
                    downloading_ep_id=None,
                    progress=0.0,
                    status="热补丁自动更新暂未完成，已保持当前界面",
                    error=str(exc),
                )
            finally:
                if os.path.exists(tmp_zip):
                    try:
                        os.remove(tmp_zip)
                    except Exception:
                        pass

        if sync_for_test:
            _hp_auto_worker()
            return f"started_sync:{hp_ver}"
        threading.Thread(target=_hp_auto_worker, name="shiomi-ota-autohp", daemon=True).start()
        return f"started:{hp_ver}"

    def ota_launch_apk_installer(apk_path=None):
        """在 Android 上拉起系统安装器安装已下载校验的新版 APK（桌面端或拉起失败时安全提示路径）。"""
        if not ota_apk_channel_matches():
            renpy.notify("请通过原下载渠道更新，保留此版本的记录。")
            return False
        path = str(apk_path or ota_snapshot().get("apk_downloaded_path") or "").strip()
        if not path or not os.path.isfile(path):
            renpy.notify("尚未找到已下载的新版安装包")
            return False
        if _reading.catalog:
            info = ota_get_apk_info()
            try:
                valid = (info["ready_install"] and info["has_update"] and path == info["downloaded_path"]
                         and os.path.getsize(path) == info["size_bytes"])
                if valid:
                    check = hashlib.sha256()
                    with open(path, "rb") as inp:
                        for chunk in iter(lambda: inp.read(262144), b""):
                            check.update(chunk)
                    valid = check.hexdigest() == info["sha256"]
            except OSError:
                valid = False
            if not valid:
                _ota_bump(apk_ready_install=False)
                renpy.notify("安装包已变动，请重新下载")
                return False
        if not getattr(renpy, "android", False):
            renpy.notify(f"新版安装包已就绪：{path}")
            return True
        try:
            from jnius import autoclass
            PythonActivity = autoclass("org.renpy.android.PythonSDLActivity")
            Intent = autoclass("android.content.Intent")
            File = autoclass("java.io.File")
            Uri = autoclass("android.net.Uri")
            BuildVersion = autoclass("android.os.Build$VERSION")
            act = PythonActivity.mActivity
            apk_file = File(path)
            intent = Intent(Intent.ACTION_VIEW)
            intent.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
            if int(BuildVersion.SDK_INT) >= 24:
                try:
                    FileProvider = autoclass("androidx.core.content.FileProvider")
                    authority = f"{act.getPackageName()}.fileprovider"
                    uri = FileProvider.getUriForFile(act, authority, apk_file)
                    intent.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION)
                except Exception:
                    uri = Uri.fromFile(apk_file)
            else:
                uri = Uri.fromFile(apk_file)
            intent.setDataAndType(uri, "application/vnd.android.package-archive")
            act.startActivity(intent)
            renpy.notify("正在拉起系统安装界面…")
            return True
        except Exception as exc:
            renpy.notify(f"安装包已下载至：{path}（请点击安装，原因：{exc}）")
            return False

    def ota_download_apk_async(auto_triggered=False, sync_for_test=False):
        """在应用内后台下载新版 APK 并完成 SHA-256 校验，就绪后可一键拉起系统安装升级。"""
        # 所有新版渠道都禁止自动下载程序。仅用户主动操作时再核对安装渠道。
        if _reading.catalog and auto_triggered:
            return "disabled"
        if not ota_apk_channel_matches():
            return "unsupported"
        info = ota_get_apk_info()
        if not info.get("has_update"):
            if not auto_triggered:
                renpy.notify("当前软件本体已是最新版本")
            return "none"
        apk_ver = info.get("version") or "latest"
        if info.get("ready_install") and info.get("downloaded_version") == apk_ver:
            if not auto_triggered:
                ota_launch_apk_installer(info.get("downloaded_path"))
            return "already_ready"
        if auto_triggered:
            if not bool(getattr(persistent, "ota_auto_download_episodes", True)):
                return "disabled"
            if bool(getattr(persistent, "ota_wifi_only", True)) and not ota_is_on_wifi():
                return "waiting_wifi"
            if not ota_is_network_connected():
                return "offline"
        if ota_is_busy():
            return "busy"

        candidates = [info["direct_url"]] if _reading.catalog else _ota_build_url_candidates(info.get("direct_url"), info.get("mirrors"))
        if not candidates:
            return "no_url"
        expected_sha = str(info.get("sha256") or "").strip().lower()
        out_dir = ota_get_public_dir()
        os.makedirs(out_dir, exist_ok=True)
        final_apk = os.path.join(out_dir, f"seabreeze_windchime_v{apk_ver}.apk")
        tmp_apk = final_apk + ".downloading"

        def _apk_worker():
            expected_bytes = int(float(info.get("size_mb") or 0) * 1024 * 1024)
            try:
                _ota_bump(
                    step=3,
                    downloading=True,
                    downloading_ep_id="__apk_update__",
                    progress=0.05,
                    downloaded_bytes=0,
                    total_bytes=expected_bytes,
                    status=f"正在下载新版安装包 v{apk_ver}…",
                    error="",
                )

                def _on_apk_prog(done, total, label):
                    eff_tot = total if total > 0 else (expected_bytes or done)
                    pct = min(0.95, float(done) / float(eff_tot)) if eff_tot > 0 else 0.5
                    _ota_bump(
                        active_mirror=label,
                        downloaded_bytes=done,
                        total_bytes=eff_tot,
                        progress=pct,
                        status=f"正在下载新版安装包 v{apk_ver}：{int(pct * 100)}%（{label}）",
                    )

                # APK 本质为 ZIP 容器（PK\x03\x04 头），直接复用支持 HTTP Range 206 断点续传与 HTML 拦截的流式下载器
                _done, _used_lbl = _ota_stream_download_with_resume(
                    candidates,
                    tmp_apk,
                    expected_size=info.get("size_bytes", 0),
                    expect_zip=True,
                    expected_sha256=expected_sha,
                    timeout=35,
                    on_progress=_on_apk_prog,
                )
                h = hashlib.sha256()
                with open(tmp_apk, "rb") as vf:
                    for chunk in iter(lambda: vf.read(65536), b""):
                        h.update(chunk)
                actual_sha = h.hexdigest().lower()
                if expected_sha and actual_sha != expected_sha:
                    try:
                        os.remove(tmp_apk)
                    except Exception:
                        pass
                    raise ValueError("新版安装包完整性校验未通过")
                os.replace(tmp_apk, final_apk)
                _ota_bump(
                    step=4,
                    downloading=False,
                    downloading_ep_id=None,
                    progress=1.0,
                    apk_ready_install=True,
                    apk_downloaded_path=final_apk,
                    apk_downloaded_version=apk_ver,
                    status=f"新版安装包 v{apk_ver} 已下载就绪，点击「立即安装升级」",
                    error="",
                )
            except Exception as exc:
                _ota_bump(
                    step=0,
                    downloading=False,
                    downloading_ep_id=None,
                    progress=0.0,
                    status="新版安装包下载未完成，已保留断点可重试或使用浏览器下载",
                    error=str(exc),
                )
            finally:
                if os.path.isfile(final_apk) and os.path.exists(tmp_apk):
                    try:
                        os.remove(tmp_apk)
                    except Exception:
                        pass

        if sync_for_test:
            _apk_worker()
            return f"started_sync:{apk_ver}"
        threading.Thread(target=_apk_worker, name="shiomi-ota-apkdl", daemon=True).start()
        return f"started:{apk_ver}"

    def ota_maybe_auto_sync_all(start_at="hotpatch"):
        """一次只启动一项。任务结束后由主线程定时器接续，避免下载互相抢占。"""
        with _ota_lock:
            ota_state["auto_next"] = None
        if not bool(getattr(persistent, "ota_auto_download_episodes", True)):
            return "disabled"
        tasks = (
            ("hotpatch", ota_maybe_auto_download_hotpatch, "episodes"),
            ("episodes", ota_maybe_auto_download_episodes, "apk"),
            ("apk", lambda: ota_download_apk_async(auto_triggered=True), None),
        )
        if _reading.catalog:
            # 新版只静默补全阅读内容。应用更新须由读者主动发起。
            tasks = (("episodes", ota_maybe_auto_download_episodes, None),)
            start_at = "episodes"
        results = []
        for name, run_task, next_task in tasks:
            if not results and name != start_at:
                continue
            result = str(run_task())
            results.append(result)
            if result.startswith("started"):
                with _ota_lock:
                    # 子线程可能已在两集之间失去 Wi-Fi，应先补完剩余剧集。
                    if ota_state.get("auto_next") != "wifi":
                        ota_state["auto_next"] = next_task
                return f"{name}:{result}"
        if "waiting_wifi" in results:
            with _ota_lock:
                ota_state["auto_next"] = "wifi"
        return "idle:" + "/".join(results)

    def _ota_apply_manifest(manifest, mirror_label):
        global _ota_last_check_ok_ts, _ota_fail_backoff_sec
        if _reading.catalog:
            _reading.accept_catalog(renpy, manifest)
        else:
            manifest = _ota_merge_month_indexes(manifest)
        _ota_last_check_ok_ts = time.time()
        _ota_fail_backoff_sec = 15.0
        latest_apk = str(manifest.get("latest_apk_version") or "").strip()
        apk_newer = bool(latest_apk and ota_version_gt(latest_apk, config.version))
        apk_size_mb = int(manifest.get("latest_apk_size_mb") or 240)
        apk_mirrors = list(manifest.get("latest_apk_mirrors") or [])
        hp_raw = manifest.get("ui_hotpatch")
        hp_info = dict(hp_raw) if isinstance(hp_raw, _py_builtins.dict) else None
        hp_ver = str((hp_info or {}).get("version") or "").strip()
        cur_hp_ver = str(getattr(persistent, "hotpatch_version", "") or "").strip()
        failed_hp_ver = str(getattr(persistent, "hotpatch_failed_version", "") or "").strip()
        hp_base = cur_hp_ver if (cur_hp_ver and ota_version_gt(cur_hp_ver, config.version)) else config.version
        is_blacklisted = bool(failed_hp_ver and hp_ver and not ota_version_gt(hp_ver, failed_hp_ver))
        hp_avail = bool(ota_hotpatch_supported() and hp_info and hp_ver and hp_info.get("url") and ota_version_gt(hp_ver, hp_base) and not is_blacklisted)
        sync_time = time.strftime("%Y-%m-%d %H:%M")
        sync_fields = {"ota_latest_manifest": manifest, "ota_last_check": sync_time}
        if _reading.catalog:
            sync_fields["reader_last_sync"] = sync_time
        _ota_queue_or_apply_persistent(fields=sync_fields)
        _ota_invalidate_dir_size_cache()
        eps = [e for e in (manifest.get("episodes") or []) if isinstance(e, _py_builtins.dict) and not e.get("revoked")]
        _ota_bump(
            save_persistent=True,
            step=4,
            checking=False,
            progress=1.0,
            manifest=manifest,
            source_mirror=mirror_label,
            offline=False,
            active_mirror=mirror_label,
            apk_update_available=apk_newer,
            latest_apk_version=latest_apk,
            latest_apk_size_mb=apk_size_mb,
            latest_apk_url=manifest.get("latest_apk_url") or OTA_RELEASES_WEB_URL,
            latest_apk_mirrors=apk_mirrors,
            latest_apk_notes=manifest.get("latest_apk_notes") or "",
            hotpatch_available=hp_avail,
            hotpatch_version=hp_ver,
            hotpatch_notes=str((hp_info or {}).get("notes") or ""),
            hotpatch_size_bytes=int((hp_info or {}).get("size_bytes") or 0),
            hotpatch_info=hp_info,
            status=f"已同步汐见书阁最新清单（共 {len(eps)} 集 · 线路：{mirror_label}）",
            error="",
        )
        if os.environ.get("SHIOMI_SKIP_AUTO_OTA") != "1":
            try:
                ota_maybe_auto_sync_all()
            except Exception:
                pass

    def ota_check_updates_async(silent=False):
        if _reading.blocked:
            return
        if _reading.catalog and not ota_is_network_connected():
            _reading.last_synced = False
            _ota_bump(offline=True, status="当前离线，已保留上次可用的内容", checking=False)
            return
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
                    errors.append(f"{label}目录不可用" if isinstance(exc, ValueError) else f"{label}连接失败")
                    continue

            global _ota_last_check_fail_ts, _ota_fail_backoff_sec
            _reading.last_synced = False
            _ota_last_check_fail_ts = time.time()
            _ota_fail_backoff_sec = min(120.0, max(15.0, float(_ota_fail_backoff_sec or 15.0) * 2.0))
            if silent:
                _ota_bump(
                    step=0,
                    checking=False,
                    progress=0.0,
                    status="本次未能同步。仍可阅读已保存在本机的故事。",
                    error="未能取得新版目录" if _reading.catalog else "",
                )
            else:
                _ota_bump(
                    step=0,
                    checking=False,
                    progress=0.0,
                    status="暂时无法连接云端书阁（恢复联网后将自动重试）",
                    error="当前网络未响应，请确认联网后重试",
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

    def ota_ui_call(callback, *args):
        # Ren’Py 会把非空返回值当作本次阅读交互的结果。后台状态只供内部调度使用。
        callback(*args)

    def ota_progress_clock():
        # 主菜单会抑制普通叠层。使用引擎主线程的定期回调，切页和连续点击不会重置等待。
        if not _reading.db or _reading.blocked:
            return
        now = time.monotonic()
        if now < _reading.next_tick:
            return
        _reading.next_tick = now + 5.0
        check_music_sleep_timer()
        ota_lifecycle_tick(now_mono=now)

    if ota_progress_clock not in config.periodic_callbacks:
        config.periodic_callbacks.append(ota_progress_clock)

    def ota_lifecycle_tick(now_mono=None, now_wall=None):
        """由主线程每 5 秒调用：安全落盘后台 persistent 队列，并检测断网恢复、回前台及失败退避重检。"""
        global _ota_last_tick_mono, _ota_last_net_online
        ota_flush_pending_persistent()
        if os.environ.get("SHIOMI_SKIP_AUTO_OTA") == "1":
            return None
        cur_mono = float(now_mono) if now_mono is not None else time.monotonic()
        cur_wall = float(now_wall) if now_wall is not None else time.time()
        elapsed_mono = cur_mono - float(_ota_last_tick_mono or cur_mono)
        _ota_last_tick_mono = cur_mono

        online = ota_is_network_connected()
        prev_online = _ota_last_net_online
        _ota_last_net_online = online
        if _reading.catalog and prev_online != online:
            _ota_bump(offline=not online)
            if not online:
                _reading.last_synced = False

        if not online or ota_is_busy():
            return None

        # 1) 断网恢复：从离线跃迁为在线 -> 立即自动检查更新
        if prev_online is False and online:
            ota_check_updates_async(silent=True)
            return "reconnected"

        # 2) 应用从后台返回前台（timer 间隔跳跃 >= 15 秒）：若距上次成功同步 > 5 分钟或尚未成功 -> 自动重检
        if elapsed_mono >= 15.0:
            if _ota_last_check_ok_ts <= 0.0 or (cur_wall - _ota_last_check_ok_ts) >= 300.0:
                ota_check_updates_async(silent=True)
                return "resumed"

        # 3) 上次检查失败且已过退避冷却期 -> 自动重试
        if _ota_last_check_fail_ts > _ota_last_check_ok_ts:
            if (cur_wall - _ota_last_check_fail_ts) >= float(_ota_fail_backoff_sec or 15.0):
                ota_check_updates_async(silent=True)
                return "retry_after_fail"

        # 手机从蜂窝网络切换到 Wi-Fi 时，连接状态可能始终为在线。
        with _ota_lock:
            pending = ota_state.get("auto_next")
        if pending:
            if not persistent.ota_auto_download_episodes:
                with _ota_lock:
                    ota_state["auto_next"] = None
            elif pending != "wifi" or not persistent.ota_wifi_only or ota_is_on_wifi():
                ota_maybe_auto_sync_all("hotpatch" if pending == "wifi" else pending)
                return "auto_resume"
        # 长时间停在书架或阅读中也能发现新集，失败时沿用上面的重试冷却。
        if (_reading.catalog and _ota_last_check_ok_ts > 0
                and _ota_last_check_fail_ts <= _ota_last_check_ok_ts
                and cur_wall - _ota_last_check_ok_ts >= 1800.0):
            ota_check_updates_async(silent=True)
            return "refresh"
        return None

    def ota_download_episode_async(ep):
        if _reading.blocked or (ep and (_ota_episode_is_active(ep.get("id")) or ep.get("requires_upgrade") or ep.get("revoked"))):
            return
        if _reading.shelf and ep:
            latest = _reading.listings.get(ep.get("id"))
            if not latest or latest.get("sha256") != ep.get("sha256") or latest.get("revoked"):
                renpy.notify("剧集目录已更新，请重新选择。")
                return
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

        def _download_single_stream(url_list, out_path, base_done, grand_total, part_sha="", part_tag="", expect_zip_head=False):
            """统一复用可靠流式断点续传下载器（支持 HTTP Range 206、ZIP 头拦截与失效镜像降权）。"""
            def _on_stream_prog(part_done, part_total, label):
                cur_done = base_done + part_done
                eff_total = grand_total or (base_done + part_total) or cur_done
                pct = min(0.95, float(cur_done) / float(eff_total)) if eff_total > 0 else 0.5
                pct_int = int(pct * 100)
                _ota_bump(
                    step=3,
                    progress=pct,
                    downloaded_bytes=cur_done,
                    total_bytes=eff_total,
                    active_mirror=label,
                    status=f"正在下载{part_tag}：{pct_int}% · {ota_format_size(cur_done)} / {ota_format_size(eff_total)} · 线路：{label}",
                )

            part_done, label = _ota_stream_download_with_resume(
                url_list,
                out_path,
                expected_size=(grand_total if not part_tag else 0),
                expect_zip=expect_zip_head,
                expected_sha256=(expected_sha if not part_tag else part_sha),
                timeout=22,
                on_progress=_on_stream_prog,
            )
            if part_sha:
                part_hasher = hashlib.sha256()
                with open(out_path, "rb") as vf:
                    for b in iter(lambda: vf.read(65536), b""):
                        part_hasher.update(b)
                if part_hasher.hexdigest().lower() != str(part_sha).strip().lower():
                    if os.path.exists(out_path):
                        try:
                            os.remove(out_path)
                        except Exception:
                            pass
                    raise ValueError("分卷完整性校验未通过")
            return part_done, label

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
                    _, used_label = _download_single_stream(candidates, tmp_zip, 0, declared_size, expect_zip_head=True)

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
                for p_path in part_files + [tmp_zip]:
                    if os.path.exists(p_path):
                        try:
                            os.remove(p_path)
                        except Exception:
                            pass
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
            except ValueError as exc:
                # 校验或解包失败：删除坏包避免下次续传脏数据
                for p_path in part_files + [tmp_zip]:
                    if os.path.exists(p_path):
                        try:
                            os.remove(p_path)
                        except Exception:
                            pass
                _ota_bump(
                    step=0,
                    downloading=False,
                    downloading_ep_id=None,
                    progress=0.0,
                    status=f"《{ep_title}》校验未通过，已自动回滚",
                    error=str(exc) or "文件完整性或资源校验失败，请重新下载",
                )
            except Exception as exc:
                # 弱网中断：保留已下载分片，下次点击下载自动通过 HTTP Range 206 续传
                _ota_bump(
                    step=0,
                    downloading=False,
                    downloading_ep_id=None,
                    progress=0.0,
                    status=f"《{ep_title}》下载中断，已保留断点，联网后点击可继续下载",
                    error=str(exc) or "全部加速线路均未响应，请稍后重试",
                )

        t = threading.Thread(target=_worker, name=f"shiomi-ota-dl-{ep_id}", daemon=True)
        t.start()

    def ota_poll_ui_tick():
        """由 Screen timer 在主线程高频轮询，状态变更或正在传输时保证进度条丝滑刷新并安全落盘队列。"""
        global _ota_last_ui_rev
        ota_flush_pending_persistent()
        changed = False
        busy = False
        with _ota_lock:
            busy = bool(ota_state["checking"] or ota_state["downloading"])
            if ota_state["rev"] != _ota_last_ui_rev:
                _ota_last_ui_rev = ota_state["rev"]
                changed = True
        if changed or busy:
            renpy.restart_interaction()

    def ota_get_installed_info(ep_id):
        if _reading.shelf:
            return _reading.installed(ep_id)
        if ep_id in _reading.retired:
            return None
        installed = _ota_effective_installed_episodes()
        info = installed.get(ep_id)
        if not info:
            return None
        ep_dir = ota_episode_dir(ep_id)
        if not os.path.isfile(os.path.join(ep_dir, "episode.json")):
            return None
        return info

    def ota_is_episode_watched(ep_id):
        """判断剧集是否已看完（与本地磁盘缓存文件彻底解耦，清理已看缓存后永久保持已看）。"""
        if _reading.db:
            return bool(_reading.db.data["episodes"].get(ep_id, {}).get("completed"))
        rec = _ota_effective_installed_episodes().get(ep_id)
        if isinstance(rec, _py_builtins.dict) and rec.get("watched"):
            return True
        prog = persistent.ota_progress if isinstance(persistent.ota_progress, _py_builtins.dict) else {}
        p_rec = prog.get(ep_id)
        if isinstance(p_rec, _py_builtins.dict) and p_rec.get("completed"):
            return True
        return False

    def ota_get_catalog(include_retired=False):
        """合并云端目录、离线缓存目录与本地已安装剧集，自动隐藏已撤回（revoked）剧集并按周次/集号递增排序。"""
        snap = ota_snapshot()
        manifest = snap.get("manifest") or _ota_effective_cached_manifest() or {}
        if _reading.catalog:
            manifest = _reading.catalog
        by_id = {}
        order = []
        revoked_ids = set()

        for ep in manifest.get("episodes") or []:
            if not isinstance(ep, _py_builtins.dict):
                continue
            eid = ep.get("id")
            if not eid:
                continue
            if ep.get("revoked") or eid in _reading.retired:
                revoked_ids.add(eid)
                if not include_retired:
                    continue
                ep = dict(ep, revoked=True)
            by_id[eid] = dict(ep)
            order.append(eid)

        legacy_local = {} if _reading.catalog else _ota_effective_installed_episodes()
        for eid, info in legacy_local.items():
            if eid in revoked_ids or eid in _reading.retired:
                continue
            if _reading.catalog and eid not in by_id:
                continue
            if not isinstance(info, _py_builtins.dict):
                continue
            on_disk = os.path.isfile(os.path.join(ota_episode_dir(eid), "episode.json"))
            watched_flag = ota_is_episode_watched(eid)
            if not on_disk and not watched_flag:
                continue
            if eid not in by_id:
                by_id[eid] = dict(info)
                order.append(eid)

        items = []
        for eid in order:
            ep = dict(by_id[eid])
            inst = ota_get_installed_info(eid)
            is_inst = bool(inst)
            is_watched = ota_is_episode_watched(eid)
            ep["is_installed"] = is_inst
            if _reading.shelf:
                ep["missing_assets"] = [key for key in ep.get("depends", ()) if key not in _reading.media["art"]]
            ep["is_watched"] = is_watched
            if _reading.db:
                ep["legacy_replay"] = bool(_reading.db.data["episodes"].get(eid, {}).get("legacy_replay"))
            ep["was_cleaned"] = bool(is_watched and not is_inst)
            ep["builtin"] = bool(inst and inst.get("builtin"))
            ep["requires_upgrade"] = int(ep.get("min_reader", 1)) > _reader_content.READER
            ep["installed_version"] = inst.get("version", "") if inst else ""
            remote_ver = str(ep.get("version") or "1.0.0")
            if _reading.shelf:
                ep["has_update"] = bool(inst and not ep["requires_upgrade"] and
                                        ep.get("script_sha256") != inst.get("script_sha256"))
            else:
                ep["has_update"] = bool(inst and ota_version_gt(remote_ver, inst.get("version", "0.0.0")))
            items.append(ep)
        if manifest.get("story_order"):
            ranks = {key:n for n,key in enumerate(manifest["story_order"])}
            items.sort(key=lambda item: ranks.get(item["id"], len(ranks)))
        else:
            items.sort(key=_ota_episode_sort_key)
        return items

    def ota_get_next_episode(ep_id):
        """按排好序的连载目录查找当前剧集的下一集（供片尾无缝连播与边看边预下载）。"""
        cur_id = str(ep_id or "").strip()
        if not cur_id:
            return None
        cat = [e for e in ota_get_catalog(include_retired=True) if e.get("kind", "story") == "story"]
        for idx, ep in enumerate(cat):
            if ep.get("id") == cur_id:
                if idx + 1 < len(cat):
                    nxt = cat[idx + 1]
                    if nxt.get("revoked") or nxt.get("requires_upgrade"):
                        return None
                    nxt["has_checkpoint"] = ota_get_episode_checkpoint(nxt["id"]) is not None
                    return nxt
                return None
        return None

    def ota_prefetch_next_episode(ep_id):
        """观看当前集时静默预下载下一集（仅在开启自动下载且满足 Wi-Fi 条件时触发）。"""
        if os.environ.get("SHIOMI_SKIP_AUTO_OTA") == "1":
            return "skipped"
        if not bool(getattr(persistent, "ota_auto_download_episodes", True)):
            return "disabled"
        if reader_previewing():
            return "skipped"
        nxt = ota_get_next_episode(ep_id)
        if not nxt or nxt.get("is_installed") or not nxt.get("url") or nxt.get("missing_assets"):
            return "none"
        if _reading.shelf:
            return ota_maybe_auto_download_episodes(only=nxt["id"])
        if bool(getattr(persistent, "ota_wifi_only", True)) and not ota_is_on_wifi():
            return "waiting_wifi"
        if not ota_is_network_connected() or ota_is_busy():
            return "busy_or_offline"
        ota_download_episode_async(nxt)
        return f"prefetch:{nxt.get('id')}"

    def ota_update_badge_count():
        snap = ota_snapshot()
        count = 1 if ota_apk_channel_matches() and snap.get("apk_update_available") else 0
        for ep in ota_get_catalog():
            if ep.get("requires_upgrade") or ep.get("revoked"):
                continue
            if (not ep.get("is_installed") and not ep.get("is_watched")) or ep.get("has_update"):
                count += 1
        return count

    def ota_mark_episode_watched(ep_id):
        if _reading.db and not _reading.db.data["episodes"].get(ep_id, {}).get("completed"):
            return
        if not ep_id or reader_previewing() or _reading.blocked:
            return
        installed = dict(persistent.installed_episodes or {})
        rec = dict(installed.get(ep_id) or {"id": ep_id})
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

    ## -----------------------------------------------------------------------
    ## 第 2 层 UI/代码轻量热补丁（ANDROID_PUBLIC/game/ + 防变砖启动回滚保险）
    ## -----------------------------------------------------------------------
    def ota_get_public_dir():
        """返回外部可见共享目录：Android 使用 ANDROID_PUBLIC，桌面使用项目根目录。"""
        ap = os.environ.get("ANDROID_PUBLIC")
        if ap:
            try:
                os.makedirs(ap, exist_ok=True)
            except Exception:
                pass
            return ap
        return config.basedir

    def ota_hotpatch_supported():
        """仅在 Android 且 ANDROID_PUBLIC 可用时启用脚本/界面热补丁；桌面端禁用以避免 game/ 子目录双份脚本扫描冲突。"""
        # 1.1 起只接受内容包。旧分支仅保留给历史构建的兼容回归。
        return bool(str(config.version or "").startswith("1.0.") and getattr(renpy, "android", False)
                    and os.environ.get("ANDROID_PUBLIC"))

    def ota_get_hotpatch_dir():
        """返回第 2 层热补丁覆盖目录：Android 为 ANDROID_PUBLIC/game/；桌面端不再写入 game/_hotpatch/。"""
        ap = os.environ.get("ANDROID_PUBLIC")
        if ap:
            target = os.path.join(ap, "game")
            try:
                os.makedirs(target, exist_ok=True)
            except Exception:
                pass
            return target
        return ""

    def ota_mount_hotpatch_searchpath():
        """将热补丁覆盖目录挂载至 config.searchpath 首位（仅 Android 有效），确保 Ren'Py 通过相对路径原生加载热补丁资产。"""
        try:
            if not ota_hotpatch_supported():
                return None
            hp_dir = ota_get_hotpatch_dir()
            if hp_dir and os.path.isdir(hp_dir):
                while hp_dir in config.searchpath:
                    config.searchpath.remove(hp_dir)
                config.searchpath.insert(0, hp_dir)
                loader_mod = getattr(renpy, "loader", None)
                if loader_mod is not None and hasattr(loader_mod, "loadable_cache"):
                    try:
                        loader_mod.loadable_cache.clear()
                    except Exception:
                        pass
        except Exception:
            pass
        return None

    ota_mount_hotpatch_searchpath()

    def ota_get_hotpatch_info():
        snap = ota_snapshot()
        supported = ota_hotpatch_supported()
        live_manifest = snap.get("manifest") if isinstance(snap.get("manifest"), _py_builtins.dict) else None
        cached_manifest = persistent.ota_latest_manifest if isinstance(persistent.ota_latest_manifest, _py_builtins.dict) else None
        manifest = live_manifest or cached_manifest or {}
        hp = snap.get("hotpatch_info") or (manifest.get("ui_hotpatch") if isinstance(manifest, _py_builtins.dict) else None)
        if not isinstance(hp, _py_builtins.dict):
            hp = {}
        hp_ver = str(hp.get("version") or "").strip()
        cur_hp_ver = str(getattr(persistent, "hotpatch_version", "") or "").strip()
        failed_hp_ver = str(getattr(persistent, "hotpatch_failed_version", "") or "").strip()
        hp_base = cur_hp_ver if (cur_hp_ver and ota_version_gt(cur_hp_ver, config.version)) else config.version
        is_blacklisted = bool(failed_hp_ver and hp_ver and not ota_version_gt(hp_ver, failed_hp_ver))
        has_upd = bool(supported and hp_ver and hp.get("url") and ota_version_gt(hp_ver, hp_base) and not is_blacklisted)
        has_manifest = bool(live_manifest is not None or cached_manifest is not None)
        err_msg = str(snap.get("error") or "").strip()
        if not supported:
            check_state = "unsupported"
        elif snap.get("hotpatch_ready_restart"):
            check_state = "ready_restart"
        elif has_upd:
            check_state = "has_update"
        elif has_manifest:
            check_state = "up_to_date"
        elif err_msg:
            check_state = "error"
        else:
            check_state = "unchecked"
        return {
            "supported": supported,
            "check_state": check_state,
            "has_update": has_upd,
            "version": hp_ver,
            "installed_version": cur_hp_ver,
            "failed_version": failed_hp_ver,
            "url": str(hp.get("url") or "").strip(),
            "mirrors": list(hp.get("mirrors") or []),
            "sha256": str(hp.get("sha256") or "").strip().lower(),
            "size_bytes": int(hp.get("size_bytes") or 0),
            "notes": str(hp.get("notes") or "包含界面优化与问题修复").strip(),
            "ready_restart": bool(supported and snap.get("hotpatch_ready_restart")),
            "pending_verify": bool(getattr(persistent, "hotpatch_pending_verify", False)),
        }

    def _ota_hotpatch_backup_dir():
        return os.path.join(ota_episodes_root(), "ui_hotpatch.backup")

    def ota_rollback_hotpatch(reason="", mark_failed=False):
        """安全回滚热补丁：若有上一版完整备份则恢复上一版，否则清空覆盖目录并回退至内置原版 UI。"""
        global _ota_hotpatch_installed_this_session
        failed_ver = str(getattr(persistent, "hotpatch_version", "") or "").strip()
        hp_dir = ota_get_hotpatch_dir()
        tracked = list(getattr(persistent, "hotpatch_installed_files", None) or [])
        backup_dir = _ota_hotpatch_backup_dir()
        backup_meta_path = os.path.join(backup_dir, "_backup_meta.json")

        if hp_dir:
            hp_real = os.path.realpath(hp_dir)
            for rel in tracked:
                try:
                    norm = os.path.normpath(str(rel))
                    if norm.startswith("..") or os.path.isabs(norm):
                        continue
                    full = os.path.realpath(os.path.join(hp_dir, norm))
                    if full.startswith(hp_real + os.sep) and os.path.isfile(full):
                        os.remove(full)
                except Exception:
                    pass

        restored_prev_ver = ""
        restored_prev_files = []
        if hp_dir and os.path.isfile(backup_meta_path):
            try:
                with open(backup_meta_path, "r", encoding="utf-8") as mf:
                    bmeta = json.load(mf)
                prev_files = list(bmeta.get("files") or [])
                prev_ver = str(bmeta.get("version") or "").strip()
                hp_real = os.path.realpath(hp_dir)
                for rel in prev_files:
                    norm = os.path.normpath(str(rel))
                    if norm.startswith("..") or os.path.isabs(norm):
                        continue
                    src_f = os.path.join(backup_dir, "files", norm)
                    dst_f = os.path.realpath(os.path.join(hp_dir, norm))
                    if os.path.isfile(src_f) and dst_f.startswith(hp_real + os.sep):
                        os.makedirs(os.path.dirname(dst_f), exist_ok=True)
                        shutil.copy2(src_f, dst_f)
                        restored_prev_files.append(norm)
                if restored_prev_files:
                    restored_prev_ver = prev_ver
            except Exception:
                restored_prev_ver = ""
                restored_prev_files = []

        # 清理空子目录及遗留桌面 game/_hotpatch 目录
        try:
            if hp_dir and os.path.isdir(hp_dir):
                hp_real = os.path.realpath(hp_dir)
                for root, dirs, files in os.walk(hp_dir, topdown=False):
                    if not files and not dirs and os.path.realpath(root) != hp_real:
                        try:
                            os.rmdir(root)
                        except Exception:
                            pass
            legacy_desktop_hp = os.path.join(config.basedir, "game", "_hotpatch")
            if not os.environ.get("ANDROID_PUBLIC") and os.path.isdir(legacy_desktop_hp):
                shutil.rmtree(legacy_desktop_hp, ignore_errors=True)
            if os.path.isdir(backup_dir):
                shutil.rmtree(backup_dir, ignore_errors=True)
        except Exception:
            pass

        if mark_failed and failed_ver:
            persistent.hotpatch_failed_version = failed_ver
        persistent.hotpatch_pending_verify = False
        persistent.hotpatch_boot_attempts = 0
        persistent.hotpatch_version = restored_prev_ver
        persistent.hotpatch_installed_files = restored_prev_files
        _ota_hotpatch_installed_this_session = False
        try:
            renpy.save_persistent()
        except Exception:
            pass
        _ota_bump(hotpatch_ready_restart=False, status=(reason or "已安全回滚至内置原版界面"))
        if reason:
            try:
                renpy.notify(reason)
            except Exception:
                pass
        return None

    def ota_hotpatch_boot_guard():
        """防变砖与跨版本清理保险：桌面端自动隔离遗留 _hotpatch；包体版本高于残留补丁时清理；连续启动失败则回滚。"""
        try:
            if not ota_hotpatch_supported():
                _shiomi_quarantine_desktop_patch()
                if getattr(persistent, "hotpatch_version", "") or getattr(persistent, "hotpatch_pending_verify", False):
                    persistent.hotpatch_version = ""
                    persistent.hotpatch_installed_files = []
                    persistent.hotpatch_pending_verify = False
                    persistent.hotpatch_boot_attempts = 0
                    renpy.save_persistent()
                return None
            cur_hp_ver = str(getattr(persistent, "hotpatch_version", "") or "").strip()
            if cur_hp_ver and not ota_version_gt(cur_hp_ver, config.version):
                ota_rollback_hotpatch("")
                return None
            if not getattr(persistent, "hotpatch_pending_verify", False):
                return None
            attempts = int(getattr(persistent, "hotpatch_boot_attempts", 0) or 0) + 1
            persistent.hotpatch_boot_attempts = attempts
            renpy.save_persistent()
            if attempts >= 3:
                ota_rollback_hotpatch("检测到上次界面热补丁启动异常，已自动回滚至内置原版界面", mark_failed=True)
        except Exception:
            pass
        return None

    def ota_hotpatch_mark_verified():
        """仅在下一次冷启动经过 boot_guard 且首页成功渲染后，才确认热补丁生效并解除回滚警戒与淘汰旧备份。"""
        try:
            if not getattr(persistent, "hotpatch_pending_verify", False):
                return None
            if _ota_hotpatch_installed_this_session:
                return None
            snap = ota_snapshot()
            if snap.get("hotpatch_ready_restart"):
                return None
            if int(getattr(persistent, "hotpatch_boot_attempts", 0) or 0) < 1:
                return None
            persistent.hotpatch_pending_verify = False
            persistent.hotpatch_boot_attempts = 0
            renpy.save_persistent()
            backup_dir = _ota_hotpatch_backup_dir()
            if os.path.isdir(backup_dir):
                shutil.rmtree(backup_dir, ignore_errors=True)
            ver = str(getattr(persistent, "hotpatch_version", "") or "")
            renpy.notify(f"界面热补丁 {ver} 已验证生效")
        except Exception:
            pass
        return None

    def ota_apply_hotpatch_zip(zip_path, hp_meta, old_installed_files=None):
        """校验 SHA-256、预检暂存区并在备份旧版本后事务化替换 UI 热补丁，任何中途失败均自动完整还原旧版。"""
        if not ota_hotpatch_supported():
            raise RuntimeError("桌面端已停用脚本热补丁以防止重复脚本加载冲突，请直接更新完整安装包")

        expected_sha = str((hp_meta or {}).get("sha256") or "").strip().lower()
        hasher = hashlib.sha256()
        with open(zip_path, "rb") as f:
            while True:
                chunk = f.read(65536)
                if not chunk:
                    break
                hasher.update(chunk)
        actual_sha = hasher.hexdigest().lower()
        if expected_sha and actual_sha != expected_sha:
            raise ValueError("热补丁完整性校验未通过")

        hp_dir = ota_get_hotpatch_dir()
        try:
            os.makedirs(hp_dir, exist_ok=True)
            probe_path = os.path.join(hp_dir, ".ota_write_probe")
            with open(probe_path, "wb") as pf:
                pf.write(b"1")
            os.remove(probe_path)
        except Exception as exc:
            raise RuntimeError(f"热补丁目录无写入权限：{hp_dir}（{exc}）")

        hp_real = os.path.realpath(hp_dir)
        staging_dir = os.path.join(ota_episodes_root(), "ui_hotpatch.staging")
        backup_dir = _ota_hotpatch_backup_dir()
        shutil.rmtree(staging_dir, ignore_errors=True)
        os.makedirs(staging_dir, exist_ok=True)
        staging_real = os.path.realpath(staging_dir)

        installed_files = []
        try:
            with zipfile.ZipFile(zip_path, "r") as zf:
                for member in zf.infolist():
                    if member.is_dir():
                        continue
                    norm = os.path.normpath(member.filename)
                    if norm.startswith("..") or os.path.isabs(norm):
                        raise ValueError(f"热补丁包含非法路径：{member.filename}")
                    staged_target = os.path.realpath(os.path.join(staging_dir, norm))
                    if not (staged_target == staging_real or staged_target.startswith(staging_real + os.sep)):
                        raise ValueError(f"热补丁包含越界路径：{member.filename}")
                    dest_target = os.path.realpath(os.path.join(hp_dir, norm))
                    if not (dest_target == hp_real or dest_target.startswith(hp_real + os.sep)):
                        raise ValueError(f"热补丁包含越界路径：{member.filename}")
                    os.makedirs(os.path.dirname(staged_target), exist_ok=True)
                    with zf.open(member, "r") as src_f, open(staged_target, "wb") as dst_f:
                        shutil.copyfileobj(src_f, dst_f, 65536)
                    installed_files.append(norm)

            if not installed_files:
                raise ValueError("热补丁压缩包为空")

            # 1) 完整备份旧版本文件（供中途异常瞬时恢复，或下一次冷启动失败时回滚）
            if old_installed_files is None:
                old_tracked = list(getattr(persistent, "hotpatch_installed_files", None) or [])
            else:
                old_tracked = list(old_installed_files)
            old_ver = str(getattr(persistent, "hotpatch_version", "") or "").strip()

            shutil.rmtree(backup_dir, ignore_errors=True)
            backup_files_dir = os.path.join(backup_dir, "files")
            os.makedirs(backup_files_dir, exist_ok=True)
            backed_up = []
            for rel in set(old_tracked) | set(installed_files):
                norm = os.path.normpath(str(rel))
                if norm.startswith("..") or os.path.isabs(norm):
                    continue
                cur_full = os.path.realpath(os.path.join(hp_dir, norm))
                if cur_full.startswith(hp_real + os.sep) and os.path.isfile(cur_full):
                    bak_dst = os.path.join(backup_files_dir, norm)
                    os.makedirs(os.path.dirname(bak_dst), exist_ok=True)
                    shutil.copy2(cur_full, bak_dst)
                    backed_up.append(norm)
            with open(os.path.join(backup_dir, "_backup_meta.json"), "w", encoding="utf-8") as mf:
                json.dump({"version": old_ver, "files": backed_up}, mf, ensure_ascii=False)

            # 2) 先用 os.replace 逐个就地覆盖新文件，再清理旧版独有的残留文件；任何异常均回滚至 backup_dir
            applied_now = []
            try:
                for norm in installed_files:
                    src_f = os.path.join(staging_dir, norm)
                    dst_f = os.path.join(hp_dir, norm)
                    os.makedirs(os.path.dirname(dst_f), exist_ok=True)
                    os.replace(src_f, dst_f)
                    applied_now.append(norm)

                new_set = set(installed_files)
                for rel in old_tracked:
                    norm = os.path.normpath(str(rel))
                    if norm in new_set or norm.startswith("..") or os.path.isabs(norm):
                        continue
                    full = os.path.realpath(os.path.join(hp_dir, norm))
                    if full.startswith(hp_real + os.sep) and os.path.isfile(full):
                        os.remove(full)
            except Exception:
                # 事务失败：删除本次新写入的文件并从 backup_dir 还原旧版
                for norm in applied_now:
                    try:
                        dst_f = os.path.realpath(os.path.join(hp_dir, norm))
                        if dst_f.startswith(hp_real + os.sep) and os.path.isfile(dst_f):
                            os.remove(dst_f)
                    except Exception:
                        pass
                for norm in backed_up:
                    try:
                        bak_src = os.path.join(backup_files_dir, norm)
                        dst_f = os.path.realpath(os.path.join(hp_dir, norm))
                        if os.path.isfile(bak_src) and dst_f.startswith(hp_real + os.sep):
                            os.makedirs(os.path.dirname(dst_f), exist_ok=True)
                            shutil.copy2(bak_src, dst_f)
                    except Exception:
                        pass
                raise

            try:
                for root, dirs, files in os.walk(hp_dir, topdown=False):
                    if not files and not dirs and os.path.realpath(root) != hp_real:
                        try:
                            os.rmdir(root)
                        except Exception:
                            pass
            except Exception:
                pass
        finally:
            shutil.rmtree(staging_dir, ignore_errors=True)

        ver = str((hp_meta or {}).get("version") or "").strip()
        return installed_files, ver

    def ota_download_hotpatch_async():
        if ota_is_busy():
            return None
        hp = ota_get_hotpatch_info()
        if not hp.get("url"):
            renpy.notify("当前暂无可用的界面热补丁")
            return None
        candidates = _ota_build_url_candidates(hp["url"], hp.get("mirrors"))
        hp_ver = hp.get("version") or "latest"
        old_installed = list(getattr(persistent, "hotpatch_installed_files", None) or [])
        _ota_bump(
            step=1,
            downloading=True,
            downloading_ep_id="__ui_hotpatch__",
            progress=0.1,
            downloaded_bytes=0,
            total_bytes=int(hp.get("size_bytes") or 0),
            error="",
            status=f"正在下载界面热补丁 {hp_ver}…",
        )

        def _worker():
            tmp_zip = os.path.join(ota_episodes_root(), "ui_hotpatch.download.zip")
            hp_size = int(hp.get("size_bytes") or 0)
            try:
                def _on_prog(done, total, label):
                    pct = min(0.95, float(done) / float(total)) if total > 0 else 0.5
                    _ota_bump(
                        active_mirror=label,
                        downloaded_bytes=done,
                        total_bytes=total if total > 0 else done,
                        progress=pct,
                    )

                _ota_stream_download_with_resume(
                    candidates,
                    tmp_zip,
                    expected_size=hp_size,
                    expect_zip=True,
                    timeout=25,
                    on_progress=_on_prog,
                )
                installed_files, applied_ver = ota_apply_hotpatch_zip(tmp_zip, hp, old_installed_files=old_installed)
                _ota_bump(
                    save_persistent=True,
                    hotpatch_persist=(installed_files, applied_ver),
                    step=4,
                    downloading=False,
                    downloading_ep_id=None,
                    progress=1.0,
                    hotpatch_available=False,
                    hotpatch_ready_restart=True,
                    status=f"界面热补丁 {hp_ver} 已就绪！点击「一键重启生效」（若异常将自动安全回滚）",
                    error="",
                )
            except Exception as exc:
                _ota_bump(
                    step=0,
                    downloading=False,
                    downloading_ep_id=None,
                    progress=0.0,
                    status="界面热补丁应用未成功，已保持原版界面",
                    error=str(exc),
                )
            finally:
                if os.path.exists(tmp_zip):
                    try:
                        os.remove(tmp_zip)
                    except Exception:
                        pass

        t = threading.Thread(target=_worker, name="shiomi-ota-hotpatch", daemon=True)
        t.start()
        return None

    def ota_restart_for_hotpatch():
        """重启引擎使热补丁生效（若在剧情中则先自动保存 1-1 检查点与阅读历史，防止丢档）。"""
        try:
            if not getattr(store, "main_menu", True):
                saver = globals().get("save_latest_checkpoint")
                if callable(saver):
                    saver()
        except Exception:
            pass
        try:
            renpy.save_persistent()
        except Exception:
            pass
        renpy.utter_restart()
        return None

    ## -----------------------------------------------------------------------
    ## 运维诊断导出 & 存档 zip 备份/恢复工具（防丢档与换机迁移）
    ## -----------------------------------------------------------------------
    def ota_export_diagnostics():
        """将版本、平台、persistent 键名（不含私密值）、已装剧集与 SHA-256、OTA 状态导出至 shiomi_diag.txt。"""
        try:
            out_dir = ota_get_public_dir()
            out_path = os.path.join(out_dir, "shiomi_diag.txt")
            snap = ota_snapshot()
            is_android = bool(getattr(renpy, "android", False))
            p_keys = sorted(
                k for k in dir(persistent)
                if not k.startswith("_") and not callable(getattr(persistent, k, None))
            )
            installed = persistent.installed_episodes if isinstance(persistent.installed_episodes, _py_builtins.dict) else {}
            lines = [
                "=== 《汐见风铃与盛夏微光》 运行诊断报告 ===",
                f"生成时间: {time.strftime('%Y-%m-%d %H:%M:%S')}",
                f"应用版本: {config.version}",
                f"Ren'Py 版本: {renpy.version()}",
                f"运行平台: {sys.platform} (android={is_android})",
                f"存档 Schema: {getattr(persistent, 'save_schema', 0)}",
                f"热补丁版本: {getattr(persistent, 'hotpatch_version', '') or '无'} (pending_verify={bool(getattr(persistent, 'hotpatch_pending_verify', False))})",
                f"OTA 下载线路: {getattr(persistent, 'ota_route_mode', 'auto')}",
                f"上次 OTA 检查: {getattr(persistent, 'ota_last_check', '') or '未检查'}",
                f"OTA 状态: {snap.get('status', '')}",
                f"最后一次 OTA 错误: {snap.get('error', '') or '无'}",
                "",
                f"--- 已安装剧集 ({len(installed)} 集) ---",
            ]
            for eid, info in sorted(installed.items()):
                if not isinstance(info, _py_builtins.dict):
                    continue
                exists = os.path.isfile(os.path.join(ota_episode_dir(eid), "episode.json"))
                lines.append(
                    f"  - {eid}: ver={info.get('version', '')} sha256={info.get('sha256', '')} "
                    f"size={info.get('size_bytes', 0)} watched={bool(info.get('watched'))} on_disk={exists}"
                )
            lines.append("")
            lines.append(f"--- persistent 键名列表（共 {len(p_keys)} 项，不含私密值） ---")
            lines.append("  " + ", ".join(p_keys))
            lines.append("")
            with open(out_path, "w", encoding="utf-8") as f:
                f.write("\n".join(lines))
            renpy.notify(f"诊断信息已导出至：{out_path}")
        except Exception as exc:
            renpy.notify(f"导出诊断信息失败：{exc}")
        return None

    def ota_export_saves_backup():
        """先验证临时包，再整体替换导出文件。失败时保留旧备份。"""
        import tempfile
        if _reading.blocked or _reading.pending:
            renpy.notify("原记录正在保护中，请先处理进度提示。")
            return
        try:
            renpy.save_persistent()
            out_dir = ota_get_public_dir()
            zip_path = os.path.join(out_dir, "shiomi_saves_backup.zip")
            if _reading.db and _reader_book.Ledger(config.savedir).data != _reading.db.data:
                raise ValueError("阅读记录未写完")
            files = [f for f in _reader_book.player_files(config.savedir)
                     if f.name not in ("persistent.new", "_reload-1-LT1.save")]
            with tempfile.TemporaryDirectory(dir=out_dir, prefix=".export-") as tmp:
                draft = os.path.join(tmp, "reader.zip")
                with zipfile.ZipFile(draft, "w", compression=zipfile.ZIP_DEFLATED) as zf:
                    for path in files:
                        zf.write(path, arcname=path.name)
                with zipfile.ZipFile(draft) as zf:
                    if zf.testzip() or "persistent" not in zf.namelist():
                        raise ValueError("未取得完整存档")
                with open(draft, "rb+") as pending:
                    os.fsync(pending.fileno())
                os.replace(draft, zip_path)
            renpy.notify("备份已导出，已包含阅读位置、收藏和存档。")
        except Exception as exc:
            renpy.notify(f"导出存档备份失败：{exc}")
        return None

    def reader_backup_time():
        path = os.path.join(ota_get_public_dir(), "shiomi_saves_backup.zip")
        try:
            if not os.path.getsize(path):
                return ""
            return time.strftime("%Y-%m-%d %H:%M", time.localtime(os.path.getmtime(path)))
        except OSError:
            return ""

    def reader_request_restore():
        # 只在玩家按下恢复时读取压缩包，避免渲染设置页时反复读档。
        if not reader_backup_time():
            renpy.notify("尚未找到备份。")
            return
        summary = reader_backup_message()
        if not summary:
            renpy.notify("无法验证这份备份。请检查文件是否完整、应用版本是否匹配，当前记录已保留。")
            return
        renpy.run(Confirm(summary, Function(ota_import_saves_backup)))

    def reader_backup_position(book, catalog):
        plan = _reader_book.decide(book, catalog)
        item = plan.get("checkpoint") or {}
        if plan.get("id"):
            at = reader_number(plan["id"])
            if item.get("branch_path"):
                detail = None
                eid = plan["id"]
                pin = item.get("content_revision")
                if eid not in _reading.retired and (not pin or pin == reader_content_id(eid)):
                    _, episode = _ota_get_cached_episode(eid)
                    detail = _reader_content.branch_sentence(episode, item["branch_path"])
                at += ("  ·  分支 %s  ·  第 %d 句" % detail) if detail else "  ·  分支位置待核对"
            elif item.get("idx") and item.get("total"):
                at += "   %d / %d" % (int(item["idx"]), int(item["total"]))
        elif plan.get("main"):
            at = reader_short(plan["main"].get("chapter") or reader_caption(plan)[0], 17)
        else:
            at = reader_caption(plan)[0]
        return at.replace("[", "［").replace("{", "｛")

    def reader_backup_message():
        try:
            with zipfile.ZipFile(os.path.join(ota_get_public_dir(), "shiomi_saves_backup.zip")) as zf:
                names = zf.namelist()
                if "persistent" not in names or len(names) != len(set(names)) or zf.testzip():
                    return None
                rows = [_reader_book.parse(zf.read(n)) for n in _reader_book.FILES if n in names]
                if rows:
                    data = max(rows, key=lambda r:r["revision"])
                    catalog = ota_get_catalog(include_retired=True)
                    current = reader_backup_position(_reading.db.data, catalog)
                    incoming = reader_backup_position(data, catalog)
                    if current == incoming:
                        compare = "本机和备份指向同一段故事\n" + current
                    else:
                        compare = "本机　%s\n备份　%s" % (current, incoming)
                    return compare + "\n\n要恢复这份备份吗？\n会先保留本机副本，已有收藏不变。"
        except Exception:
            return None
        return "这份旧备份未记录可预览的位置。导入前会先校验并备份当前进度。继续吗？"

    def ota_import_saves_backup():
        """从 shiomi_saves_backup.zip 预检并安全恢复 *.save 与 persistent，验证通过后原子替换并同步内存状态。"""
        import tempfile
        if _reading.blocked or _reading.pending or (_reading.db and (not store.main_menu or ota_is_busy())):
            renpy.notify("请在主界面等待下载完成后再恢复进度。")
            return
        staging_dir = None
        try:
            out_dir = ota_get_public_dir()
            zip_path = os.path.join(out_dir, "shiomi_saves_backup.zip")
            if not os.path.isfile(zip_path):
                renpy.notify(f"未找到存档备份文件：{zip_path}")
                return None
            savedir = config.savedir
            os.makedirs(savedir, exist_ok=True)
            savedir_real = os.path.realpath(savedir)
            staging_dir = tempfile.mkdtemp(dir=savedir, prefix=".reader-import-")
            staging_real = os.path.realpath(staging_dir)

            staged_files = []
            with zipfile.ZipFile(zip_path, "r") as zf:
                for member in zf.infolist():
                    if member.is_dir():
                        continue
                    bn = os.path.basename(member.filename)
                    if not (bn == "persistent" or bn in _reader_book.FILES or bn.endswith(".save")):
                        continue
                    if bn != member.filename or "\\" in bn or any(n == bn for n, _, _ in staged_files):
                        raise ValueError("备份中有重复或非法文件名")
                    norm = os.path.normpath(bn)
                    if norm.startswith("..") or os.path.isabs(norm):
                        continue
                    staged_target = os.path.realpath(os.path.join(staging_dir, norm))
                    if not staged_target.startswith(staging_real + os.sep):
                        continue
                    dest_target = os.path.realpath(os.path.join(savedir, norm))
                    if not dest_target.startswith(savedir_real + os.sep):
                        continue
                    with zf.open(member, "r") as src_f, open(staged_target, "wb") as dst_f:
                        shutil.copyfileobj(src_f, dst_f, 65536)
                    staged_files.append((norm, staged_target, dest_target))

            if not staged_files:
                renpy.notify("备份包中未找到可恢复的存档文件")
                return None

            # 1) 严格预检所有待恢复文件（验证失败则绝不触碰原存档）
            loaded_p = None
            errors = []
            for norm, staged_target, _dest_target in staged_files:
                if norm == "persistent":
                    try:
                        loaded_p = renpy.persistent.load(staged_target)
                        if loaded_p is None:
                            errors.append("persistent 无法通过引擎签名或格式校验")
                    except Exception as exc:
                        errors.append(f"persistent 预检失败（{exc}）")
                elif norm.endswith(".save"):
                    if not zipfile.is_zipfile(staged_target):
                        errors.append(f"{norm} 不是有效的存档文件")
                    else:
                        with zipfile.ZipFile(staged_target) as slot:
                            if "log" not in slot.namelist() or slot.testzip():
                                errors.append(f"{norm} 缺少可用现场")

            if errors:
                renpy.notify("备份预检失败，已保留原存档：" + "；".join(errors[:2]))
                return None

            if loaded_p is not None and int(getattr(loaded_p, "save_schema", 0) or 0) > CURRENT_SAVE_SCHEMA:
                raise ValueError("备份来自更新版本，请先更新应用。")
            if _reading.db and loaded_p is None:
                raise ValueError("备份缺少玩家设置和收藏，已保留当前进度。")
            incoming = _reader_book.Ledger(staging_dir)
            if _reading.db and incoming.index is None:
                if loaded_p is None:
                    raise ValueError("备份缺少阅读记录")
                history = dict(getattr(loaded_p, "ota_checkpoints", None) or {})
                history.update(getattr(loaded_p, "ota_progress", None) or {})
                seen = [k for k,v in (getattr(loaded_p, "installed_episodes", None) or {}).items() if v.get("watched")]
                main = {}
                if any(name.startswith("1-1") for name, _, _ in staged_files):
                    main = {"slot":"1-1", "chapter":"旧版记录", "legacy":True}
                incoming.commit(**_reader_book.from_legacy(history, main, watched=seen))
            if _reading.db:
                _reading.prepare_restore(incoming, persistent, loaded_p)
            restored = _reader_book.install_backup(config.savedir, staging_dir)

            # 3) 同步内存 persistent 与最新磁盘备份保持 100% 一致，防止后续保存时旧内存覆盖新备份
            if loaded_p is not None:
                loaded_vars = {k: v for k, v in vars(loaded_p).items() if not k.startswith("_")}
                for old_k in list(vars(persistent).keys()):
                    if not old_k.startswith("_") and old_k not in loaded_vars:
                        try:
                            setattr(persistent, old_k, None)
                        except Exception:
                            pass
                for pk, pv in loaded_vars.items():
                    setattr(persistent, pk, pv)
                migrator = globals().get("migrate_persistent_schema")
                if callable(migrator):
                    migrator()
                if _reading.db:
                    _reading.db = _reader_book.Ledger(config.savedir)
                    _reading.sync_progress(persistent)
                    _reading.finish_restore(_reader_engine, persistent)
                    reader_set_mode(False)
                renpy.save_persistent()

            try:
                renpy.loadsave.location.scan()
            except Exception:
                pass
            try:
                renpy.restart_interaction()
            except Exception:
                pass
            renpy.notify(f"已恢复 {restored} 个存档文件并同步生效")
        except Exception as exc:
            renpy.notify(f"导入存档恢复失败，已保留原存档：{exc}")
        finally:
            if staging_dir and os.path.isdir(staging_dir):
                shutil.rmtree(staging_dir, ignore_errors=True)
        return None

    ## -----------------------------------------------------------------------
    ## 追更剧场按月份归组与筛选（未来 104 集井井有条）
    ## -----------------------------------------------------------------------
    _OTA_MONTH_LABELS = {
        "2026-08": "2026年8月 · 盛夏风铃",
        "2026-09": "2026年9月 · 初秋书阁",
        "2026-10": "2026年10月 · 秋风读书祭",
        "2026-11": "2026年11月 · 晚秋暖灯",
        "2026-12": "2026年12月 · 初雪暖灯",
        "2027-01": "2027年1月 · 新年参拜",
        "2027-02": "2027年2月 · 冬末茶香",
        "2027-03": "2027年3月 · 早春电车",
        "2027-04": "2027年4月 · 樱道花笺",
    }

    def ota_get_episode_month(ep):
        """解析单集的 (month_key, month_label)，优先读取云端字段，缺失时智能按季/发布日期归组。"""
        m_key = str(ep.get("month") or "").strip()
        m_lbl = str(ep.get("month_label") or "").strip()
        if not m_key:
            season = int(ep.get("season", 2) or 2)
            ep_num = int(ep.get("episode", 1) or 1)
            if season == 2 and ep_num <= 8:
                m_key = "2026-09"
            else:
                rdate = str(ep.get("release_date") or "").strip()
                if len(rdate) >= 7 and rdate[4] == "-":
                    m_key = rdate[:7]
                else:
                    m_key = "2026-09"
        if not m_lbl:
            if m_key in _OTA_MONTH_LABELS:
                m_lbl = _OTA_MONTH_LABELS[m_key]
            elif len(m_key) == 7 and m_key[4] == "-":
                try:
                    yr = int(m_key[:4])
                    mo = int(m_key[5:7])
                    m_lbl = f"{yr}年{mo}月 · 汐见连载"
                except Exception:
                    m_lbl = f"{m_key} · 汐见连载"
            else:
                m_lbl = "汐见连载"
        return (m_key, m_lbl)

    def ota_format_story_date(ep):
        """返回每张剧集卡片的故事内日期标签（如「故事内 9月3日」）。"""
        sd = str(ep.get("story_date") or "").strip()
        if sd:
            raw_sd = sd[3:].strip() if sd.startswith("故事内") else sd
            m_dot = _ota_re.match(r"^(0?[1-9]|1[0-2])\.(0?[1-9]|[12]\d|3[01])$", raw_sd)
            if m_dot:
                raw_sd = f"{int(m_dot.group(1))}月{int(m_dot.group(2))}日"
            return f"故事内 {raw_sd}"
        eid = str(ep.get("id") or "")
        preset = {
            "s2_ep01": "故事内 9月2日",
            "s2_ep02": "故事内 9月3日",
        }
        if eid in preset:
            return preset[eid]
        ep_num = int(ep.get("episode", 1) or 1)
        m_key, _ = ota_get_episode_month(ep)
        try:
            mo = int(m_key[5:7]) if len(m_key) >= 7 else 9
            day = min(28, max(1, ep_num + 1))
            return f"故事内 {mo}月{day}日"
        except Exception:
            return "故事内 汐见日常"

    def ota_get_months():
        """按剧集 month / month_label 自动归组，返回 [{"key": "all", "label": "全部月份", "count": N}, ...]。"""
        catalog = ota_get_catalog()
        counts = {}
        labels = {}
        order = []
        for ep in catalog:
            mk, ml = ota_get_episode_month(ep)
            if mk not in counts:
                counts[mk] = 0
                labels[mk] = ml
                order.append(mk)
            counts[mk] += 1
        result = [{"key": "all", "label": "全部月份", "count": len(catalog)}]
        for mk in order:
            result.append({"key": mk, "label": labels[mk], "count": counts[mk]})
        return result

    def ota_get_filtered_catalog(month_key="all"):
        """根据选中月份过滤剧集列表；若该月无匹配则安全回退全部。"""
        catalog = ota_get_catalog()
        mk = str(month_key or "all")
        if mk == "all":
            return catalog
        filtered = [ep for ep in catalog if ota_get_episode_month(ep)[0] == mk]
        return filtered if filtered else catalog

    ## -----------------------------------------------------------------------
    ## 可选外挂日语语音包（默认绝不自动下载！按需下载与删除释放空间）
    ## -----------------------------------------------------------------------
    def ota_voice_root():
        root = os.path.join(config.savedir, "ota_voice")
        try:
            os.makedirs(root, exist_ok=True)
        except Exception:
            pass
        return root

    def ota_voice_pack_dir(pack_id):
        if _reading.shelf:
            return str(_reading.media_dir("voice", pack_id))
        safe_id = "".join(c for c in str(pack_id) if c.isalnum() or c in ("_", "-"))
        return os.path.join(ota_voice_root(), safe_id)

    def _ota_count_audio_files(folder):
        cnt = 0
        if not os.path.isdir(folder):
            return 0
        for root, _, files in os.walk(folder):
            for fn in files:
                if fn.lower().endswith((".ogg", ".mp3", ".wav", ".opus")):
                    cnt += 1
        return cnt

    def ota_get_voice_packs():
        """合并云端可选语音包清单与本地已下载语音包。语音包为纯可选扩展，默认绝不自动下载。"""
        snap = ota_snapshot()
        manifest = _reading.catalog or snap.get("manifest") or _ota_effective_cached_manifest() or {}
        installed_map = {} if _reading.shelf else _ota_effective_installed_voice_packs()
        by_id = {}
        order = []

        for vp in manifest.get("voice_packs") or []:
            if not isinstance(vp, _py_builtins.dict):
                continue
            pid = str(vp.get("id") or "").strip()
            if not pid:
                continue
            by_id[pid] = dict(vp)
            order.append(pid)

        for pid, rec in installed_map.items():
            if pid not in by_id:
                pdir = ota_voice_pack_dir(pid)
                if os.path.isdir(pdir):
                    by_id[pid] = dict(rec)
                    order.append(pid)

        items = []
        for pid in order:
            vp = dict(by_id[pid])
            pdir = ota_voice_pack_dir(pid)
            f_cnt = _ota_count_audio_files(pdir)
            d_bytes = _ota_dir_size_bytes(pdir) if os.path.isdir(pdir) else 0
            is_inst = (pid in installed_map and os.path.isdir(pdir) and (f_cnt > 0 or d_bytes > 0))
            if _reading.shelf:
                is_inst = pid in _reading.media["voice"]
            vp["id"] = pid
            vp["title"] = vp.get("title") or f"日语语音扩展包（{pid}）"
            vp["description"] = vp.get("description") or "纯原创日语角色语音扩展包，安装后自动生效，随时可删除释放空间。"
            vp["is_installed"] = is_inst
            vp["file_count"] = f_cnt
            vp["local_size_bytes"] = d_bytes
            vp["local_size_str"] = ota_format_size(d_bytes) if d_bytes > 0 else "0 字节"
            vp["remote_size_str"] = ota_format_size(vp.get("size_bytes", 0))
            vp["has_download_url"] = bool(vp.get("url"))
            items.append(vp)
        return items

    def _ota_extract_voice_zip_safely(zip_path, pack_id, expected_sha256=""):
        if _reading.shelf:
            return _reading.install_media(pack_id, zip_path, expected_sha256, "voice")
        h = hashlib.sha256()
        with open(zip_path, "rb") as f:
            while True:
                chunk = f.read(65536)
                if not chunk:
                    break
                h.update(chunk)
        actual_sha = h.hexdigest().lower()
        if expected_sha256 and actual_sha != str(expected_sha256).strip().lower():
            raise ValueError(f"语音包校验失败（期望 {expected_sha256[:10]}，实得 {actual_sha[:10]}）")

        dest_dir = ota_voice_pack_dir(pack_id)
        tmp_dir = dest_dir + ".tmp_extract"
        if os.path.isdir(tmp_dir):
            shutil.rmtree(tmp_dir, ignore_errors=True)
        os.makedirs(tmp_dir, exist_ok=True)
        tmp_real = os.path.realpath(tmp_dir)
        allowed_ext = (".ogg", ".mp3", ".wav", ".opus", ".json", ".txt")
        extracted = 0

        with zipfile.ZipFile(zip_path, "r") as zf:
            for member in zf.infolist():
                if member.is_dir():
                    continue
                norm = os.path.normpath(member.filename)
                if norm.startswith("..") or os.path.isabs(norm):
                    raise ValueError(f"语音包路径异常：{member.filename}")
                if not norm.lower().endswith(allowed_ext):
                    continue
                target = os.path.realpath(os.path.join(tmp_dir, norm))
                if not target.startswith(tmp_real + os.sep):
                    raise ValueError(f"语音包路径越界：{member.filename}")
                os.makedirs(os.path.dirname(target), exist_ok=True)
                with zf.open(member, "r") as src_f, open(target, "wb") as dst_f:
                    shutil.copyfileobj(src_f, dst_f, 65536)
                extracted += 1

        if extracted == 0:
            shutil.rmtree(tmp_dir, ignore_errors=True)
            raise ValueError("语音压缩包内未包含有效音频文件")

        if os.path.isdir(dest_dir):
            shutil.rmtree(dest_dir, ignore_errors=True)
        os.replace(tmp_dir, dest_dir)
        return (dest_dir, actual_sha, extracted)

    def ota_download_voice_pack_async(pack_id):
        """按需异步下载并解压指定可选日语语音包到 savedir/ota_voice/<pack_id>（绝不自动触发）。"""
        if ota_is_busy():
            renpy.notify("正在同步或下载其他资源，请稍候…")
            return None

        target_vp = None
        for vp in ota_get_voice_packs():
            if vp.get("id") == pack_id:
                target_vp = vp
                break
        if not target_vp:
            renpy.notify("未找到对应语音包信息，请先检查更新")
            return None

        url_candidates = _ota_build_url_candidates(
            target_vp.get("url") or "",
            target_vp.get("fallback_urls") or [],
        )
        if not url_candidates:
            renpy.notify("该语音包暂未开放下载链接")
            return None

        title = target_vp.get("title") or pack_id
        expected_sha = str(target_vp.get("sha256") or "")
        expected_size = int(target_vp.get("size_bytes") or 0)

        _ota_bump(
            downloading=True,
            downloading_ep_id=None,
            downloading_voice_id=pack_id,
            step=3,
            progress=0.05,
            downloaded_bytes=0,
            total_bytes=expected_size,
            status=f"正在按需下载可选语音包「{title}」…",
            error="",
        )

        def _worker():
            tmp_zip = os.path.join(ota_voice_root(), f".tmp_{pack_id}.zip")
            try:
                def _on_vp_prog(done, total, mirror_lbl):
                    eff_tot = total if total > 0 else (expected_size or done)
                    pct = min(0.92, (done / float(eff_tot)) * 0.90) if eff_tot > 0 else 0.45
                    _ota_bump(
                        active_mirror=mirror_lbl,
                        downloaded_bytes=done,
                        total_bytes=eff_tot,
                        progress=pct,
                        status=f"正在通过 {mirror_lbl} 下载语音包「{title}」…",
                    )

                _done, _used_lbl = _ota_stream_download_with_resume(
                    url_candidates,
                    tmp_zip,
                    expected_size=expected_size,
                    expect_zip=True,
                    expected_sha256=expected_sha,
                    timeout=35,
                    on_progress=_on_vp_prog,
                )
                _ota_bump(progress=0.95, status=f"正在校验并解压语音包「{title}」…")
                dest_dir, actual_sha, extracted = _ota_extract_voice_zip_safely(tmp_zip, pack_id, expected_sha)
                v_rec = {
                    "id": pack_id,
                    "title": title,
                    "description": target_vp.get("description", ""),
                    "version": target_vp.get("version", "1.0.0"),
                    "sha256": actual_sha,
                    "file_count": extracted,
                    "size_bytes": _ota_dir_size_bytes(dest_dir, use_cache=False),
                }
                _ota_queue_or_apply_persistent(voice_rec=(pack_id, v_rec))
                _ota_invalidate_dir_size_cache(dest_dir)
                if os.path.isfile(tmp_zip):
                    try:
                        os.remove(tmp_zip)
                    except Exception:
                        pass
                _ota_bump(
                    save_persistent=True,
                    downloading=False,
                    downloading_voice_id=None,
                    step=4,
                    progress=1.0,
                    status=f"可选语音包「{title}」已就绪（共 {extracted} 条语音）！",
                    error="",
                )
            except ValueError as verr:
                if os.path.isfile(tmp_zip):
                    try:
                        os.remove(tmp_zip)
                    except Exception:
                        pass
                _ota_bump(
                    downloading=False,
                    downloading_voice_id=None,
                    step=2,
                    progress=0.0,
                    status=f"语音包「{title}」校验未通过，请重试",
                    error=str(verr),
                )
            except Exception as exc:
                _ota_bump(
                    downloading=False,
                    downloading_voice_id=None,
                    step=2,
                    progress=0.0,
                    status=f"语音包「{title}」下载中断，已保留断点可切换线路续传",
                    error=str(exc),
                )

        threading.Thread(target=_worker, daemon=True).start()
        return None

    def ota_delete_voice_pack(pack_id):
        """删除已下载的可选日语语音包以释放手机空间，不影响剧情与存档。"""
        ota_flush_pending_persistent()
        if _reading.shelf and (ota_is_busy() or store.ota_in_episode or pack_id not in _reading.media["voice"]):
            renpy.notify("请先结束阅读或下载，再清理扩展包。")
            return None
        pdir = ota_voice_pack_dir(pack_id)
        try:
            if os.path.isdir(pdir):
                shutil.rmtree(pdir, ignore_errors=True)
            if _reading.shelf:
                _reading.media["voice"].pop(pack_id, None)
            _ota_invalidate_dir_size_cache(pdir)
            installed = dict(persistent.installed_voice_packs or {})
            if pack_id in installed:
                installed.pop(pack_id, None)
                persistent.installed_voice_packs = installed
                try:
                    renpy.save_persistent()
                except Exception:
                    pass
            renpy.notify("已删除该可选日语语音包，手机空间已释放")
            renpy.restart_interaction()
        except Exception as exc:
            renpy.notify(f"删除语音包失败：{exc}")
        return None

    def ota_find_voice_file(filename):
        """在已下载的 savedir/ota_voice/ 中查找匹配的本地日语语音文件；未下载则返回 None 静默无报错。"""
        if not filename:
            return None
        vroot = os.path.join(config.savedir, "ota_voice")
        if not _reading.shelf and not os.path.isdir(vroot):
            return None
        raw_name = str(filename).strip().replace("\\", "/")
        bn = os.path.basename(raw_name)
        rel_candidates = [raw_name, bn]
        if raw_name.startswith("audio/voice/"):
            rel_candidates.append(raw_name[len("audio/voice/"):])
        elif raw_name.startswith("voice/"):
            rel_candidates.append(raw_name[len("voice/"):])
        if "." not in bn:
            for ext in (".ogg", ".mp3", ".wav", ".opus"):
                rel_candidates.append(raw_name + ext)
                rel_candidates.append(bn + ext)

        if _reading.shelf:
            idx = _reading.active_media.get("voice") if store.ota_in_episode else None
            if idx is None:
                idx = _reading.media_index("voice")
            for rel in rel_candidates:
                path = idx.get(rel.casefold())
                if path:
                    try:
                        with open(path, "rb") as fp:
                            return AudioData(fp.read(), os.path.basename(path))
                    except OSError:
                        continue
            return None

        try:
            pack_dirs = [
                os.path.join(vroot, d)
                for d in os.listdir(vroot)
                if os.path.isdir(os.path.join(vroot, d)) and not d.startswith(".")
            ]
        except Exception:
            return None

        for pdir in pack_dirs:
            for rel in rel_candidates:
                cand = os.path.join(pdir, rel)
                if os.path.isfile(cand):
                    try:
                        with open(cand, "rb") as f:
                            data = f.read()
                        return AudioData(data, os.path.basename(cand))
                    except Exception:
                        continue
        return None

    ## -----------------------------------------------------------------------
    ## 共享换装/多表情/新角色季包（savedir/ota_assets/{pack_id}/）
    ## -----------------------------------------------------------------------
    def ota_assets_root():
        root = os.path.join(config.savedir, "ota_assets")
        try:
            os.makedirs(root, exist_ok=True)
        except Exception:
            pass
        return root

    def ota_asset_pack_dir(pack_id):
        if _reading.shelf:
            return str(_reading.media_dir("art", pack_id))
        safe_id = "".join(c for c in str(pack_id) if c.isalnum() or c in ("_", "-"))
        return os.path.join(ota_assets_root(), safe_id)

    def ota_get_asset_packs():
        """合并云端可选共享素材季包（场景/多表情/换装）与本地已安装季包。"""
        snap = ota_snapshot()
        manifest = _reading.catalog or snap.get("manifest") or _ota_effective_cached_manifest() or {}
        installed_map = {} if _reading.shelf else _ota_effective_installed_asset_packs()
        items = []
        seen = set()
        for ap in manifest.get("asset_packs") or []:
            if not isinstance(ap, _py_builtins.dict):
                continue
            pid = str(ap.get("id") or "").strip()
            if not pid or pid in seen:
                continue
            seen.add(pid)
            rec = dict(ap)
            pdir = ota_asset_pack_dir(pid)
            rec["builtin"] = pid in _reading.assets
            is_inst = pid in _reading.media["art"] if _reading.shelf else bool(pid in installed_map and os.path.isdir(pdir))
            rec["is_installed"] = is_inst
            sz_remote = int(ap.get("size_bytes") or 0)
            rec["remote_size_str"] = ota_format_size(sz_remote) if sz_remote > 0 else "敬请期待"
            rec["local_size_str"] = ota_format_size(_ota_dir_size_bytes(pdir)) if is_inst else "0 字节"
            status_val = str(ap.get("status") or ("ready" if ap.get("url") else "coming_soon")).strip().lower()
            rec["status"] = status_val
            items.append(rec)
        return items

    def ota_count_pending_asset_packs():
        """返回尚未下载的可用（status == 'ready'）美术扩展包数量。"""
        cnt = 0
        for ap in ota_get_asset_packs():
            if ap.get("status") == "ready" and ap.get("url") and not ap.get("is_installed"):
                cnt += 1
        return cnt

    def ota_refresh_shared_asset_index():
        """扫描 savedir/ota_assets/ 一次性构建 O(1) 内存路径索引，消除逐句台词的磁盘 I/O。"""
        global _OTA_SHARED_ASSET_INDEX
        if _reading.shelf:
            with _ota_lock:
                _OTA_SHARED_ASSET_INDEX = _reading.media_index("art")
                return _OTA_SHARED_ASSET_INDEX
        aroot = os.path.join(config.savedir, "ota_assets")
        new_index = {}
        if os.path.isdir(aroot):
            try:
                pack_dirs = sorted(
                    [
                        os.path.join(aroot, d)
                        for d in os.listdir(aroot)
                        if os.path.isdir(os.path.join(aroot, d)) and not d.startswith(".")
                    ],
                    reverse=True,
                )
            except Exception:
                pack_dirs = []
            for pdir in pack_dirs:
                try:
                    for root, _dirs, files in os.walk(pdir):
                        for fn in files:
                            full_path = os.path.join(root, fn)
                            rel = os.path.relpath(full_path, pdir).replace("\\", "/").lstrip("/").lower()
                            if rel and rel not in new_index:
                                new_index[rel] = full_path
                except Exception:
                    pass
        for group in _reading.assets.values():
            for key, logical in group.items():
                new_index.setdefault(key, logical)
        with _ota_lock:
            _OTA_SHARED_ASSET_INDEX = new_index
        return new_index

    def ota_find_shared_asset(rel_candidates):
        """通过内存索引 O(1) 查找 savedir/ota_assets/{pack_id}/ 中的共享立绘/背景/CG（支持 str 或候选列表）。"""
        global _OTA_SHARED_ASSET_INDEX
        if not rel_candidates:
            return None
        with _ota_lock:
            idx = _OTA_SHARED_ASSET_INDEX
            if _reading.shelf and store.ota_in_episode:
                idx = _reading.active_media.get("art", idx)
        if idx is None:
            idx = ota_refresh_shared_asset_index()
        if not idx:
            return None
        if isinstance(rel_candidates, _py_builtins.str):
            cands = (rel_candidates,)
        else:
            cands = rel_candidates
        for rel in cands:
            key = str(rel or "").replace("\\", "/").lstrip("/").lower()
            hit = idx.get(key)
            if hit:
                return hit
        return None

    def ota_delete_asset_pack(pack_id):
        """删除已下载的美术扩展包以释放手机空间，刷新内存索引与缓存，不影响剧情与存档。"""
        ota_flush_pending_persistent()
        if ota_is_busy():
            renpy.notify("正在同步或下载其他资源，请稍候…")
            return None
        if _reading.shelf and (store.ota_in_episode or pack_id in _reading.assets or pack_id not in _reading.media["art"]):
            renpy.notify("内置资源或阅读中的素材将保留。")
            return None
        pdir = ota_asset_pack_dir(pack_id)
        try:
            freed = _ota_dir_size_bytes(pdir, use_cache=False) if os.path.isdir(pdir) else 0
            if os.path.isdir(pdir):
                shutil.rmtree(pdir, ignore_errors=True)
            if _reading.shelf:
                _reading.media["art"].pop(pack_id, None)
            installed = dict(persistent.installed_asset_packs or {})
            info = installed.pop(pack_id, None)
            persistent.installed_asset_packs = installed
            try:
                renpy.save_persistent()
            except Exception:
                pass
            _ota_invalidate_dir_size_cache(pdir)
            ota_refresh_shared_asset_index()
            title = (info.get("title") if isinstance(info, _py_builtins.dict) else "") or pack_id
            msg = f"已删除美术扩展包「{title}」，释放 {ota_format_size(freed)}"
            _ota_bump(status=msg, error="")
            renpy.notify(msg)
            renpy.restart_interaction()
        except Exception as exc:
            renpy.notify(f"删除美术扩展包失败：{exc}")
        return None

    def _ota_download_single_asset_pack_sync(target, batch_label="", base_progress=0.0, progress_span=1.0):
        """同步下载、SHA-256 校验并安全解压单个共享美术扩展包（支持 Range 206 断点续传与实时进度上报）。"""
        pack_id = str(target.get("id") or "").strip()
        title = target.get("title") or pack_id
        expected_sha = str(target.get("sha256") or "")
        expected_size = int(target.get("size_bytes") or 0)
        url_candidates = _ota_build_url_candidates(
            target.get("url"),
            (target.get("fallback_urls") or []) + (target.get("mirrors") or []),
        )
        prefix = f"{batch_label} " if batch_label else ""
        tmp_zip = os.path.join(ota_assets_root(), f".tmp_{pack_id}.zip")
        try:
            _ota_bump(
                downloading=True,
                downloading_asset_id=pack_id,
                step=3,
                downloaded_bytes=0,
                total_bytes=expected_size,
                status=f"{prefix}正在下载「{title}」…",
                error="",
            )

            def _on_prog(done, total, mirror_lbl):
                eff_tot = total if total > 0 else (expected_size or done)
                sub_pct = min(0.92, (done / float(eff_tot)) * 0.90) if eff_tot > 0 else 0.45
                overall_pct = min(0.98, base_progress + sub_pct * progress_span)
                _ota_bump(
                    active_mirror=mirror_lbl,
                    downloaded_bytes=done,
                    total_bytes=eff_tot,
                    progress=overall_pct,
                )

            _done, _used_lbl = _ota_stream_download_with_resume(
                url_candidates,
                tmp_zip,
                expected_size=expected_size,
                expect_zip=True,
                expected_sha256=expected_sha,
                timeout=35,
                on_progress=_on_prog,
            )
            _ota_bump(
                progress=min(0.98, base_progress + 0.94 * progress_span),
                status=f"{prefix}正在校验并解压「{title}」…",
            )
            if _reading.shelf:
                dest_dir, actual_sha, _ = _reading.install_media(pack_id, tmp_zip, expected_sha, "art")
            else:
                h = hashlib.sha256()
                with open(tmp_zip, "rb") as rf:
                    for chunk in iter(lambda: rf.read(65536), b""):
                        h.update(chunk)
                actual_sha = h.hexdigest().lower()
                if expected_sha and actual_sha != expected_sha.strip().lower():
                    raise ValueError("扩展包校验不通过")
                dest_dir = ota_asset_pack_dir(pack_id)
                tmp_dir = dest_dir + ".tmp_extract"
                if os.path.isdir(tmp_dir):
                    shutil.rmtree(tmp_dir, ignore_errors=True)
                os.makedirs(tmp_dir, exist_ok=True)
                tmp_real = os.path.realpath(tmp_dir)
                allowed_ext = (".webp", ".png", ".jpg", ".jpeg", ".json", ".ogg", ".mp3", ".wav")
                with zipfile.ZipFile(tmp_zip, "r") as zf:
                    for member in zf.infolist():
                        if member.is_dir():
                            continue
                        norm = os.path.normpath(member.filename)
                        if norm.startswith("..") or os.path.isabs(norm) or not norm.lower().endswith(allowed_ext):
                            continue
                        dst = os.path.realpath(os.path.join(tmp_dir, norm))
                        if not dst.startswith(tmp_real + os.sep):
                            continue
                        os.makedirs(os.path.dirname(dst), exist_ok=True)
                        with zf.open(member, "r") as sf, open(dst, "wb") as df:
                            shutil.copyfileobj(sf, df, 65536)
                if os.path.isdir(dest_dir):
                    shutil.rmtree(dest_dir, ignore_errors=True)
                os.replace(tmp_dir, dest_dir)
            a_rec = {
                "id": pack_id,
                "title": title,
                "sha256": actual_sha,
                "size_bytes": _ota_dir_size_bytes(dest_dir, use_cache=False),
            }
            _ota_queue_or_apply_persistent(asset_rec=(pack_id, a_rec))
            _ota_invalidate_dir_size_cache(dest_dir)
            ota_refresh_shared_asset_index()
            return True, ""
        except Exception as exc:
            return False, str(exc) or "所有下载线路均未响应"
        finally:
            if os.path.isfile(tmp_zip):
                try:
                    os.remove(tmp_zip)
                except Exception:
                    pass

    def ota_download_asset_pack_async(pack_id):
        """后台按需下载并安全解压单个共享美术扩展包到 savedir/ota_assets/{pack_id}/。"""
        if ota_is_busy():
            renpy.notify("正在同步或下载其他资源，请稍候…")
            return None
        target = None
        for ap in ota_get_asset_packs():
            if ap.get("id") == pack_id:
                target = ap
                break
        if not target or not target.get("url"):
            renpy.notify("未找到对应美术扩展包下载链接")
            return None
        title = target.get("title") or pack_id
        expected_size = int(target.get("size_bytes") or 0)

        _ota_bump(
            downloading=True,
            downloading_asset_id=pack_id,
            step=3,
            progress=0.05,
            downloaded_bytes=0,
            total_bytes=expected_size,
            status=f"正在下载美术扩展包「{title}」…",
            error="",
        )

        def _worker():
            ok, err = _ota_download_single_asset_pack_sync(target)
            if ok:
                _ota_bump(
                    save_persistent=True,
                    downloading=False,
                    downloading_asset_id=None,
                    step=4,
                    progress=1.0,
                    status=f"美术扩展包「{title}」已安装生效，全剧集通用！",
                    error="",
                )
            else:
                _ota_bump(
                    downloading=False,
                    downloading_asset_id=None,
                    step=2,
                    progress=0.0,
                    status=f"美术扩展包「{title}」下载未完成",
                    error=err,
                )

        threading.Thread(target=_worker, daemon=True).start()
        return None

    def ota_download_all_ready_asset_packs_async():
        """顺序一键下载全部 status == 'ready' 且尚未安装的美术扩展包，带实时进度反馈。"""
        if ota_is_busy():
            renpy.notify("正在同步或下载其他资源，请稍候…")
            return None
        pending = [
            ap for ap in ota_get_asset_packs()
            if ap.get("status") == "ready" and ap.get("url") and not ap.get("is_installed")
        ]
        if not pending:
            renpy.notify("全部可用美术扩展包已是最新，无需重复下载")
            return None

        total_packs = len(pending)
        first_size = int(pending[0].get("size_bytes") or 0)
        _ota_bump(
            downloading=True,
            downloading_asset_id=pending[0].get("id"),
            step=3,
            progress=0.02,
            downloaded_bytes=0,
            total_bytes=first_size,
            status=f"准备一键下载 {total_packs} 个美术扩展包（全量常驻，全剧集通用）…",
            error="",
        )

        def _worker():
            ok_cnt = 0
            failed = []
            span = 1.0 / float(total_packs)
            for idx, ap in enumerate(pending):
                title = ap.get("title") or ap.get("id")
                batch_lbl = f"[{idx + 1}/{total_packs}]"
                ok, err = _ota_download_single_asset_pack_sync(
                    ap,
                    batch_label=batch_lbl,
                    base_progress=idx * span,
                    progress_span=span,
                )
                if ok:
                    ok_cnt += 1
                    _ota_bump(
                        save_persistent=True,
                        progress=min(0.99, (idx + 1) * span),
                        status=f"{batch_lbl} 「{title}」已安装生效！",
                    )
                else:
                    failed.append(f"{title}({err})")
            if not failed:
                _ota_bump(
                    save_persistent=True,
                    downloading=False,
                    downloading_asset_id=None,
                    step=4,
                    progress=1.0,
                    status=f"已一键安装全部 {ok_cnt} 个美术扩展包，全剧集立即生效！",
                    error="",
                )
            else:
                _ota_bump(
                    save_persistent=True,
                    downloading=False,
                    downloading_asset_id=None,
                    step=2,
                    progress=(ok_cnt / float(total_packs)),
                    status=f"已完成 {ok_cnt}/{total_packs} 个扩展包，部分包下载未完成",
                    error="；".join(failed),
                )

        threading.Thread(target=_worker, daemon=True).start()
        return None

    ## -----------------------------------------------------------------------
    ## 「汐见手账」陪伴收集页数据聚合（四季印章 / 7+1 押花书签 / 角色与书单 / 汐见日历）
    ## -----------------------------------------------------------------------
    def ota_reading_affection(catalog, ep_id, include_current=False):
        """好感只按本季当前集之前的已完成记录累计。续播时本集快照由播放器单独恢复。"""
        values = {who: 0 for who in HEROINE_META}
        if _reading.catalog:
            catalog = [item for item in ota_get_catalog(include_retired=True) if item.get("kind", "story") == "story"]
        current = next((item for item in catalog if item["id"] == ep_id), None)
        if not current:
            return values
        progress = persistent.ota_progress or {}
        for item in catalog:
            eid = item["id"]
            if eid == ep_id and not include_current:
                break
            rec = progress.get(eid) or {}
            if item.get("season") == current.get("season") and (rec.get("completed") or eid == ep_id):
                for who, delta in (rec.get("affection_applied") or {}).items():
                    if who in values:
                        values[who] += int(delta)
            if eid == ep_id:
                break
        return values

    def get_shiomi_journal_data():
        catalog = ota_get_catalog()
        unlocked_cgs = persistent.unlocked_cgs or set()
        aff = getattr(store, "affection", {}) or {}

        # 连载下载完成不代表玩家已读。主菜单优先最近阅读记录，旧版只有已读标志时取最后已读集。
        progress = persistent.ota_progress or {}
        in_menu = getattr(store, "main_menu", True)
        current_ep = None
        if in_menu:
            current_ep = max(
                (ep for ep in reversed(catalog) if ep.get("is_watched") or ep["id"] in progress),
                key=lambda ep: float((progress.get(ep["id"]) or {}).get("ts") or 0), default=None)
            if current_ep:
                aff = ota_reading_affection(catalog, current_ep["id"], include_current=True)
        elif getattr(store, "ota_in_episode", False):
            current_ep = next((ep for ep in catalog if ep["id"] == store.ota_active_ep_id), None)

        cleared_count = sum(
            1 for flag in (
                getattr(persistent, "clear_hina", False),
                getattr(persistent, "clear_shiori", False),
                getattr(persistent, "clear_honoka", False),
                getattr(persistent, "clear_rion", False),
            ) if flag
        )
        watched_eps = [ep for ep in catalog if ep.get("is_watched")]
        has_s2 = bool(watched_eps or any(ep["id"] in progress for ep in catalog))
        ep01_done = ota_is_episode_watched("s2_ep01")
        ep02_done = ota_is_episode_watched("s2_ep02")
        w03_ep05_done = ota_is_episode_watched("w03_ep05")
        w04_ep06_done = ota_is_episode_watched("w04_ep06")
        w05_ep02_done = ota_is_episode_watched("w05_ep02")
        w05_ep05_done = ota_is_episode_watched("w05_ep05")
        w05_ep06_done = ota_is_episode_watched("w05_ep06")
        has_winter_ep = any(
            ota_get_episode_month(ep)[0][5:7] in ("12", "01", "02")
            for ep in watched_eps
        )
        saved_stamps = set(getattr(persistent, "unlocked_journal_stamps", None) or ())
        saved_bookmarks = set(getattr(persistent, "unlocked_journal_bookmarks", None) or ())

        ## ① 四季印章：4 枚汐见临海电车四季印章格
        stamps = [
            {
                "id": "summer",
                "season": "夏之章",
                "title": "夏 · 琉璃风铃",
                "station": "汐见临海电车 · 盛夏始发站",
                "desc": "旧玻璃花房的琉璃风铃在海风里清脆作响，盛夏的约定由此启程。",
                "unlocked": True,
                "unlock_hint": "开启《汐见风铃与盛夏微光》自动点亮",
                "accent": "#66D2FF",
            },
            {
                "id": "autumn",
                "season": "秋之章",
                "title": "秋 · 红叶书本",
                "station": "汐见旧书阁 · 初秋藏书站",
                "desc": "秋樱押花夹进三十年前的《海风诗抄》，斜阳下的书页泛起暖金微光。",
                "unlocked": bool(has_s2 or ("autumn" in saved_stamps)),
                "unlock_hint": "在「追更剧场」开始阅读任意一集后点亮",
                "accent": "#FFB070",
            },
            {
                "id": "winter",
                "season": "冬之章",
                "title": "冬 · 初雪暖灯",
                "station": "汐见海角站 · 冬夜暖灯站",
                "desc": "海风带着初雪的微凉，玻璃窗内温热的红茶与并肩自习的灯光最是安心。",
                "unlocked": bool(cleared_count >= 2 or has_winter_ep or ("winter" in saved_stamps)),
                "unlock_hint": "通关任意 2 位女主路线，或观看至冬季连载点亮",
                "accent": "#B4D8FF",
            },
            {
                "id": "spring",
                "season": "春之章",
                "title": "春 · 樱道花笺",
                "station": "汐见樱花坡道 · 春日约定站",
                "desc": "樱瓣穿过薄荷色电车窗棂，写满心愿的花笺终将在来年春天如约重逢。",
                "unlocked": bool(all_routes_cleared() or getattr(persistent, "seen_true_epilogue", False) or ("spring" in saved_stamps)),
                "unlock_hint": "全通四位女主路线或解锁终章彩蛋「盛夏微光」点亮",
                "accent": "#FFB6D0",
            },
        ]

        ## ② 押花书签：7 + 1 枚记忆押花书签收集墙
        bookmarks = [
            {
                "num": "第 1 枚",
                "title": "秋樱初笺 · 借书卡之约",
                "poem": "「风停在旧书阁窗台时，三十年前的浅蓝字迹替我们翻开了第一页。」",
                "origin": "初秋书阁 · 9月2日（第二季第 1 集）",
                "unlocked": bool(ep01_done or ("cg_common_opening" in unlocked_cgs) or ("bm_1" in saved_bookmarks)),
                "hint": "观看本篇序章或第二季第 1 集后收藏",
                "special": False,
            },
            {
                "num": "第 2 枚",
                "title": "白桃奶冻 · 斜阳自习室",
                "poem": "「西窗白纱帘被海风吹起一角，偷渡的甜点香气和猫爪印一起落在草稿纸上。」",
                "origin": "斜阳自习室 · 9月3日（第二季第 2 集）",
                "unlocked": bool(ep02_done or ("cg_honoka_dessert" in unlocked_cgs) or ("bm_2" in saved_bookmarks)),
                "hint": "观看第二季第 2 集或解锁穗花午后回忆后收藏",
                "special": False,
            },
            {
                "num": "第 3 枚",
                "title": "向日葵信 · 旧胶片与碧海坡道",
                "poem": "「拧开柠檬汽水的瞬间，三十年前向日葵胶片里的阳光也顺着坡道滚进了海面。」",
                "origin": "向日葵坡道 · 8月盛夏 / 海猫旧书店 · 10月20日（W03·EP.05）",
                "unlocked": bool(w03_ep05_done or getattr(persistent, "clear_hina", False) or ("cg_hina_sunflower" in unlocked_cgs) or ("bm_3" in saved_bookmarks)),
                "hint": "观看连载 W03·EP.05 抢救向日葵胶片书签，或通关日向阳菜线后收藏",
                "special": False,
            },
            {
                "num": "第 4 枚",
                "title": "雨燕蓝花 · 旧账本与汐砂微光",
                "poem": "「晚秋细雨敲打旧书店屋檐时，蓝布账本夹层里的雨燕蓝花再度苏醒。」",
                "origin": "旧玻璃花房 · 8月星夜 / 海猫旧书店 · 11月4日（W05·EP.02）",
                "unlocked": bool(w05_ep02_done or getattr(persistent, "clear_shiori", False) or ("cg_shiori_repair" in unlocked_cgs) or ("bm_4" in saved_bookmarks)),
                "hint": "观看连载 W05·EP.02 寻获雨燕蓝花书签，或通关白露栞线后收藏",
                "special": False,
            },
            {
                "num": "第 5 枚",
                "title": "红枫与樱瓣 · 第114页花笺",
                "poem": "「暖灯映出焦糖红枫叶背的十月落款，我们把新压的花瓣夹进第一百一十四页。」",
                "origin": "阶梯花圃 · 8月午后 / 暖灯书阁 · 11月14日（W05·EP.05）",
                "unlocked": bool(w05_ep05_done or getattr(persistent, "clear_honoka", False) or ("cg_honoka_flowers" in unlocked_cgs) or ("bm_5" in saved_bookmarks)),
                "hint": "观看连载 W05·EP.05 第114页红枫约定，或通关浅羽穗花线后收藏",
                "special": False,
            },
            {
                "num": "第 6 枚",
                "title": "夜星紫罗兰 · 观星架与白灯塔夜风",
                "poem": "「翻开四季观星入门的封底，深紫花瓣与海湾星海一同替嘴硬的旋律打着拍子。」",
                "origin": "白灯塔海角 · 8月夏夜 / 汐见书阁 · 11月17日（W05·EP.06）",
                "unlocked": bool(w05_ep06_done or getattr(persistent, "clear_rion", False) or ("cg_rion_flute" in unlocked_cgs) or ("bm_6" in saved_bookmarks)),
                "hint": "观看连载 W05·EP.06 寻获夜星紫罗兰书签，或通关星野凛音线后收藏",
                "special": False,
            },
            {
                "num": "第 7 枚",
                "title": "花火与书祭 · 汐见守望之夜",
                "poem": "「无论是夏祭海面的璀璨烟火，还是蓝色透光帘下的秋风读书祭，心愿都留了下来。」",
                "origin": "汐见海岸夏祭 / 海风秋日读书祭 · 10月31日（W04·EP.06）",
                "unlocked": bool(w04_ep06_done or ("cg_common_festival" in unlocked_cgs) or cleared_count >= 1 or ("bm_7" in saved_bookmarks)),
                "hint": "观看连载 W04·EP.06 赢下汐见书阁永久保留，或经历夏祭/通关任一路线后收藏",
                "special": False,
            },
            {
                "num": "特别笺 +1",
                "title": "盛夏与来年 · 终章星辰押花",
                "poem": "「四季电车会一站站驶向远方，而你写下的每一页，都会被风铃稳稳接住。」",
                "origin": "终章彩蛋 · 盛夏微光",
                "unlocked": bool(getattr(persistent, "seen_true_epilogue", False) or ("cg_true_epilogue" in unlocked_cgs)),
                "hint": "全通四线并抵达终章彩蛋「盛夏微光」后点亮特别纪念书签",
                "special": True,
            },
        ]

        ## ③ 角色与书单：4 位女主好感、阶段、代表小物与共读书单/里程碑
        def _stage_label(val, cleared):
            if cleared:
                return "盛夏恋人 · 心愿圆满"
            if val >= 8:
                return "心意相通 · 彼此倾心"
            if val >= 4:
                return "渐生默契 · 悄悄靠近"
            return "初遇微风 · 汐见相识"

        heroines = [
            {
                "id": "hina",
                "name": "日向 阳菜",
                "badge": "gui/textbox/badge_hina.png",
                "color": "#FFB066",
                "affection": int(aff.get("hina", 0) or 0),
                "cleared": bool(getattr(persistent, "clear_hina", False)),
                "stage": _stage_label(int(aff.get("hina", 0) or 0), bool(getattr(persistent, "clear_hina", False))),
                "item": "柠檬汽水弹珠与向日葵发卡",
                "book": "《临海电车摄影手记》",
                "milestone": "已共赴碧海坡道向日葵告白" if getattr(persistent, "clear_hina", False) else "期待在向日葵坡道并肩吹海风",
            },
            {
                "id": "shiori",
                "name": "白露 栞",
                "badge": "gui/textbox/badge_shiori.png",
                "color": "#78D2FF",
                "affection": int(aff.get("shiori", 0) or 0),
                "cleared": bool(getattr(persistent, "clear_shiori", False)),
                "stage": _stage_label(int(aff.get("shiori", 0) or 0), bool(getattr(persistent, "clear_shiori", False))),
                "item": "三十年前的汐砂琉璃风铃",
                "book": "《海风诗抄》（初代图书委员藏本）",
                "milestone": "已共同点亮星夜百枚琉璃风铃齐鸣" if getattr(persistent, "clear_shiori", False) else "等待在玻璃花房听见风铃深处的回响",
            },
            {
                "id": "honoka",
                "name": "浅羽 穗花",
                "badge": "gui/textbox/badge_honoka.png",
                "color": "#FFB3C6",
                "affection": int(aff.get("honoka", 0) or 0),
                "cleared": bool(getattr(persistent, "clear_honoka", False)),
                "stage": _stage_label(int(aff.get("honoka", 0) or 0), bool(getattr(persistent, "clear_honoka", False))),
                "item": "秋樱押花书签与白桃红茶罐",
                "book": "《季节押花与小镇甜点图鉴》",
                "milestone": "已在阶梯花圃交换樱瓣书签誓约" if getattr(persistent, "clear_honoka", False) else "期待午后在书阁分享限定草莓白桃奶冻",
            },
            {
                "id": "rion",
                "name": "星野 凛音",
                "badge": "gui/textbox/badge_rion.png",
                "color": "#A8B4FF",
                "affection": int(aff.get("rion", 0) or 0),
                "cleared": bool(getattr(persistent, "clear_rion", False)),
                "stage": _stage_label(int(aff.get("rion", 0) or 0), bool(getattr(persistent, "clear_rion", False))),
                "item": "星形手写错题笔记与木制竖笛",
                "book": "《汐见海岸星座观测指南》",
                "milestone": "已在白灯塔星空下定格合奏之约" if getattr(persistent, "clear_rion", False) else "期待放学后在自习室听她轻声讲星轨",
            },
        ]

        ## ④ 汐见日历：故事内世界日期季节天气 + 现实考研陪伴日签
        if current_ep:
            _, world_month_lbl = ota_get_episode_month(current_ep)
        else:
            month = str(getattr(store, "current_date_num", "") or "").split(".")[0]
            world_month_lbl = "2026年7月 · 盛夏风铃" if month in ("7", "07") else "2026年8月 · 盛夏风铃"
        if in_menu and current_ep:
            record = progress.get(current_ep["id"]) or {}
            world_date = "故事内 " + record["scene_date"] if record.get("scene_date") else ota_format_story_date(current_ep)
            world_weather = record.get("scene_weather") or "未记录"
            world_place = record.get("scene_location") or "未记录"
        else:
            world_date = f"故事内 {getattr(store, 'current_date_num', '08.15')}"
            world_weather = str(getattr(store, "current_weather", "晴") or "晴")
            world_place = str(getattr(store, "current_raw_location", "") or getattr(store, "current_location", "汐见町 · 临海电车坡道") or "汐见町 · 临海电车坡道")

        ky_today = get_kaoyan_daily_note()
        # 为 4 位女主各取一句今日暖心鼓励
        today_ord = datetime.date.today().toordinal()
        heroine_notes = []
        for hid in ("hina", "shiori", "honoka", "rion"):
            pool = [item for item in KAOYAN_DAILY_NOTES if item[0] == hid]
            pick = pool[(today_ord + int(store.kaoyan_note_offset)) % len(pool)]
            heroine_notes.append({
                "id": pick[0],
                "name": pick[1],
                "badge": pick[2],
                "color": pick[3],
                "quote": pick[4],
            })

        # 持久化记录已解锁的印章与书签，确保老玩家已取得的收藏永久保留
        new_stamps = saved_stamps | {s["id"] for s in stamps if s.get("unlocked")}
        new_bookmarks = saved_bookmarks | {f"bm_{idx + 1}" for idx, b in enumerate(bookmarks) if b.get("unlocked")}
        if not (_reading.blocked or reader_previewing()) and (new_stamps != saved_stamps or new_bookmarks != saved_bookmarks):
            persistent.unlocked_journal_stamps = new_stamps
            persistent.unlocked_journal_bookmarks = new_bookmarks
            try:
                renpy.save_persistent()
            except Exception:
                pass

        return {
            "stamps": stamps,
            "stamps_unlocked": sum(1 for s in stamps if s["unlocked"]),
            "bookmarks": bookmarks,
            "bookmarks_unlocked": sum(1 for b in bookmarks if b["unlocked"]),
            "heroines": heroines,
            "world_month_lbl": world_month_lbl,
            "world_date": world_date,
            "world_weather": world_weather,
            "world_place": world_place,
            "kaoyan": ky_today,
            "heroine_notes": heroine_notes,
        }

init 1 python:
    if not _reading.blocked:
        ota_hotpatch_boot_guard()
        ota_mount_hotpatch_searchpath()
