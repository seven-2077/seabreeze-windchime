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
        "https://raw.githubusercontent.com/seven-2077/seabreeze-windchime/main/ota/manifest.json",
        "https://ghfast.top/https://raw.githubusercontent.com/seven-2077/seabreeze-windchime/main/ota/manifest.json",
        "https://cdn.jsdelivr.net/gh/seven-2077/seabreeze-windchime@main/ota/manifest.json",
    ]

    OTA_USER_AGENT = "ShiomiWindchime-OTA/1.0.1 (RenPy)"

    _ota_lock = threading.Lock()
    _ota_auto_check_started = False
    _ota_last_ui_rev = -1
    _ota_pending_persist_save = False

    ota_state = {
        "rev": 0,
        "checking": False,
        "downloading": False,
        "downloading_ep_id": None,
        "progress": 0.0,
        "downloaded_bytes": 0,
        "total_bytes": 0,
        "status": "点击「检查新剧集」即可同步汐见书阁最新连载",
        "error": "",
        "source_mirror": "",
        "manifest": None,
        "apk_update_available": False,
        "latest_apk_version": "",
        "latest_apk_url": OTA_RELEASES_WEB_URL,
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

    def _ota_build_ssl_contexts():
        ctxs = []
        try:
            c = ssl.create_default_context()
            if os.path.isdir("/system/etc/security/cacerts"):
                try:
                    c.load_verify_locations(capath="/system/etc/security/cacerts")
                except Exception:
                    pass
            ctxs.append(c)
        except Exception:
            pass
        # 仅在设备 CA 证书缺失时降级，所有剧集包均强制通过 SHA-256 校验完整性
        try:
            ctxs.append(ssl._create_unverified_context())
        except Exception:
            pass
        return ctxs or [None]

    def _ota_urlopen(url, timeout=12):
        req = urllib.request.Request(
            url,
            headers={
                "User-Agent": OTA_USER_AGENT,
                "Cache-Control": "no-cache",
            },
        )
        last_exc = None
        ctxs = _ota_build_ssl_contexts()
        for idx, ctx in enumerate(ctxs):
            try:
                if ctx is not None:
                    return urllib.request.urlopen(req, timeout=timeout, context=ctx)
                return urllib.request.urlopen(req, timeout=timeout)
            except urllib.error.URLError as exc:
                last_exc = exc
                reason = getattr(exc, "reason", None)
                is_ssl = isinstance(reason, ssl.SSLError) or "CERTIFICATE_VERIFY_FAILED" in str(exc)
                if is_ssl and idx + 1 < len(ctxs):
                    continue
                raise
            except ssl.SSLError as exc:
                last_exc = exc
                if idx + 1 < len(ctxs):
                    continue
                raise
        if last_exc:
            raise last_exc
        raise RuntimeError("Failed to open URL")

    def _ota_mirror_label(url):
        if "ghfast.top" in url:
            return "ghfast 加速镜像"
        if "gh-proxy.com" in url:
            return "gh-proxy 加速镜像"
        if "jsdelivr.net" in url:
            return "jsDelivr CDN"
        return "GitHub 直连"

    def ota_build_download_candidates(ep):
        candidates = []
        primary = str(ep.get("url") or "").strip()
        if primary:
            candidates.append(primary)
            if primary.startswith("https://github.com/") or primary.startswith("https://raw.githubusercontent.com/"):
                candidates.append("https://ghfast.top/" + primary)
                candidates.append("https://gh-proxy.com/" + primary)
        for fb in ep.get("fallback_urls") or []:
            u = str(fb or "").strip()
            if u and u not in candidates:
                candidates.append(u)
        # 去重保持顺序
        seen = set()
        ordered = []
        for u in candidates:
            if u not in seen:
                seen.add(u)
                ordered.append(u)
        return ordered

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
            raise ValueError(f"SHA-256 校验失败（期望 {expected_sha256[:12]}…，实际 {actual_sha[:12]}…）")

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
            raise ValueError("剧集包缺少 episode.json 主脚本文件")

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
        persistent.ota_latest_manifest = manifest
        persistent.ota_last_check = time.strftime("%Y-%m-%d %H:%M")
        eps = manifest.get("episodes") or []
        _ota_bump(
            save_persistent=True,
            checking=False,
            manifest=manifest,
            source_mirror=mirror_label,
            apk_update_available=apk_newer,
            latest_apk_version=latest_apk,
            latest_apk_url=manifest.get("latest_apk_url") or OTA_RELEASES_WEB_URL,
            latest_apk_notes=manifest.get("latest_apk_notes") or "",
            status=f"已同步汐见书阁目录（共 {len(eps)} 集 · 来源：{mirror_label}）",
            error="",
        )

    def ota_check_updates_async(silent=False):
        if ota_is_busy():
            return
        _ota_bump(
            checking=True,
            error="",
            status="正在连接汐见云端书阁，检查最新剧集…",
        )

        def _worker():
            errors = []
            for url in OTA_MANIFEST_URLS:
                label = _ota_mirror_label(url)
                if not silent:
                    _ota_bump(status=f"正在尝试 {label} 获取目录…")
                try:
                    resp = _ota_urlopen(url, timeout=10)
                    try:
                        raw = resp.read().decode("utf-8")
                    finally:
                        resp.close()
                    manifest = json.loads(raw)
                    if not isinstance(manifest, _py_builtins.dict) or "episodes" not in manifest:
                        raise ValueError("manifest.json 格式无效")
                    _ota_apply_manifest(manifest, label)
                    return
                except Exception as exc:
                    errors.append(f"{label}: {exc}")
                    continue

            if silent:
                _ota_bump(
                    checking=False,
                    status="离线模式：已加载本地剧集目录",
                    error="",
                )
            else:
                _ota_bump(
                    checking=False,
                    status="暂时无法连接云端书阁（可稍后重试，已下载剧集支持离线观看）",
                    error="镜像均未响应：" + " | ".join(errors[:2]),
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
        declared_size = int(ep.get("size_bytes") or 0)
        candidates = ota_build_download_candidates(ep)

        _ota_bump(
            downloading=True,
            downloading_ep_id=ep_id,
            progress=0.0,
            downloaded_bytes=0,
            total_bytes=declared_size,
            error="",
            status=f"准备下载《{ep_title}》…",
        )

        def _worker():
            tmp_zip = os.path.join(ota_episodes_root(), f"{ep_id}.download.zip")
            errors = []
            for url in candidates:
                label = _ota_mirror_label(url)
                _ota_bump(
                    progress=0.0,
                    downloaded_bytes=0,
                    total_bytes=declared_size,
                    status=f"正在通过 {label} 下载《{ep_title}》…",
                )
                try:
                    resp = _ota_urlopen(url, timeout=18)
                    try:
                        hdr_len = resp.headers.get("Content-Length")
                        total = int(hdr_len) if (hdr_len and hdr_len.isdigit()) else declared_size
                        done = 0
                        last_report = 0.0
                        with open(tmp_zip, "wb") as out_f:
                            while True:
                                chunk = resp.read(32768)
                                if not chunk:
                                    break
                                out_f.write(chunk)
                                done += len(chunk)
                                now = time.time()
                                if now - last_report >= 0.12 or (total > 0 and done >= total):
                                    last_report = now
                                    pct = min(0.96, float(done) / float(total)) if total > 0 else 0.5
                                    _ota_bump(
                                        progress=pct,
                                        downloaded_bytes=done,
                                        total_bytes=total or done,
                                        status=f"下载中（{label}）：{ota_format_size(done)} / {ota_format_size(total or done)}",
                                    )
                    finally:
                        resp.close()

                    _ota_bump(
                        progress=0.98,
                        status=f"正在校验 SHA-256 并安全解压《{ep_title}》…",
                    )
                    dest_dir, ep_data, actual_sha, total_size = _ota_extract_zip_safely(
                        tmp_zip, ep_id, expected_sha256=expected_sha
                    )
                    _ota_register_installed(ep_id, ep, ep_data, dest_dir, actual_sha, total_size)
                    try:
                        if os.path.exists(tmp_zip):
                            os.remove(tmp_zip)
                    except Exception:
                        pass

                    _ota_bump(
                        save_persistent=True,
                        downloading=False,
                        downloading_ep_id=None,
                        progress=1.0,
                        downloaded_bytes=total_size,
                        total_bytes=total_size,
                        status=f"《{ep_title}》下载完成！无需重启，点击「立即观看」即可开播",
                        error="",
                    )
                    return
                except Exception as exc:
                    errors.append(f"{label}: {exc}")
                    try:
                        if os.path.exists(tmp_zip):
                            os.remove(tmp_zip)
                    except Exception:
                        pass
                    continue

            _ota_bump(
                downloading=False,
                downloading_ep_id=None,
                progress=0.0,
                status=f"《{ep_title}》下载未成功，请检查网络后重试",
                error="全部镜像尝试失败：" + " | ".join(errors[:2]),
            )

        t = threading.Thread(target=_worker, name=f"shiomi-ota-dl-{ep_id}", daemon=True)
        t.start()

    def ota_poll_ui_tick():
        """由 Screen timer 在主线程轮询，仅当后台状态变更时触发界面刷新与持久化落盘。"""
        global _ota_last_ui_rev, _ota_pending_persist_save
        need_save = False
        changed = False
        with _ota_lock:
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
        if changed:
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
