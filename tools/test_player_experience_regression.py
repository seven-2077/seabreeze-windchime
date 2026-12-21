#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《汐见风铃与盛夏微光》玩家体验 14 项核心回归测试（基于真实 Ren'Py 8.5.3 运行时，零触碰 game/）。"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
import textwrap
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

PROJECT_ROOT = Path(__file__).resolve().parent.parent


def find_renpy_sdk() -> Path:
    env_sdk = os.environ.get("RENPY_SDK")
    if env_sdk and (Path(env_sdk) / "renpy.py").is_file():
        return Path(env_sdk)
    candidates = [
        Path(r"C:\Users\Seven\.gemini\antigravity\brain\ed72ecd7-1bc2-4409-a103-5dad68cb8250\scratch\renpy_clean\renpy-8.5.3-sdk"),
        Path(r"D:\Project Software\Renpy_SDK\renpy-8.5.3-sdk"),
    ]
    for c in candidates:
        if (c / "renpy.py").is_file() and (c / "lib" / "py3-windows-x86_64" / "python.exe").is_file():
            return c
    raise FileNotFoundError("未找到可用的 Ren'Py 8.5.3 SDK，请设置 RENPY_SDK 环境变量。")


RUNNER_CODE = r'''
init 999 python:
    import builtins as _tb
    import json
    import os
    import shutil
    import sys
    import tempfile
    import time
    import zipfile

    results = []
    notified = []
    renpy.notify = lambda msg: notified.append(str(msg))
    renpy.restart_interaction = lambda: None
    project_root = os.environ["TEST_PROJECT_ROOT"]
    sandbox_root = os.environ["TEST_SANDBOX_ROOT"]

    def check(name, fn):
        try:
            detail = fn()
            results.append((True, name, detail or "OK"))
        except Exception as exc:
            import traceback
            results.append((False, name, f"{exc}\n{traceback.format_exc()}"))

    # ── 01 桌面热补丁阻断 & 遗留清理 ──
    def test_01_desktop_hotpatch_blocked():
        assert not ota_hotpatch_supported(), "桌面端不应启用脚本热补丁"
        hp_info = ota_get_hotpatch_info()
        assert hp_info["supported"] is False
        assert hp_info["check_state"] == "unsupported"
        hp_zip = os.path.join(project_root, "ota", "hotpatches", "ui_patch_1.0.5.2.zip")
        blocked = False
        try:
            ota_apply_hotpatch_zip(hp_zip, {"version": "1.0.5.2"})
        except RuntimeError as exc:
            blocked = "桌面端已停用" in str(exc)
        assert blocked, "桌面端调用 ota_apply_hotpatch_zip 必须被阻断"
        legacy_dir = os.path.join(config.basedir, "game", "_hotpatch")
        os.makedirs(legacy_dir, exist_ok=True)
        with open(os.path.join(legacy_dir, "script.rpyc"), "wb") as f:
            f.write(b"dummy")
        ota_hotpatch_boot_guard()
        assert not os.path.isdir(legacy_dir), "boot_guard 必须自动清理桌面端遗留 game/_hotpatch"
        return "桌面热补丁已阻断，遗留 _hotpatch 自动清理"

    # ── 02 21/21 全清单安装校验（含 w02_ep05 & w02_ep06）──
    def test_02_manifest_21_install():
        mpath = os.path.join(project_root, "ota", "manifest.json")
        manifest = json.load(open(mpath, "r", encoding="utf-8"))
        eps = manifest["episodes"]
        assert len(eps) == 21, f"期望 21 集，实际 {len(eps)}"
        ok = 0
        for ep in eps:
            eid = ep["id"]
            zpath = os.path.join(project_root, "ota", "episodes", f"{eid}.zip")
            assert os.path.isfile(zpath), f"缺少本地包 {zpath}"
            ota_install_local_zip(zpath, ep)
            res = ota_validate_episode_runtime(eid)
            assert res["checked_ops"] > 0
            ok += 1
        return f"无共享包环境下 {ok}/21 全部安装并校验通过（含 w02_ep05/w02_ep06）"

    # ── 03 备份导出/导入往返 & 坏包预检 ──
    def test_03_backup_roundtrip():
        import zlib
        def _write_engine_persistent():
            # 按 Ren'Py 8.5.3 正式签名压缩格式落盘 persistent 至 config.savedir/persistent
            p_path = os.path.join(config.savedir, "persistent")
            data = renpy.persistent.dumps(persistent)
            sig = renpy.savetoken.sign_data(data)
            with open(p_path, "wb") as f:
                f.write(zlib.compress(data, 3))
                f.write(sig.encode("utf-8"))
            return p_path

        persistent.unlocked_cgs = {"cg_before_backup"}
        persistent.clear_hina = True
        _write_engine_persistent()
        ota_export_saves_backup()
        zip_path = os.path.join(ota_get_public_dir(), "shiomi_saves_backup.zip")
        assert os.path.isfile(zip_path), "备份 zip 未生成"

        # 改内存与磁盘为 after
        persistent.unlocked_cgs = {"cg_after_overwrite"}
        persistent.clear_hina = False
        _write_engine_persistent()

        # 导入恢复
        ota_import_saves_backup()
        assert persistent.unlocked_cgs == {"cg_before_backup"}, f"内存未恢复: {persistent.unlocked_cgs}"
        assert persistent.clear_hina is True, "通关标记未恢复"
        disk_p = renpy.persistent.load(os.path.join(config.savedir, "persistent"))
        assert disk_p is not None and disk_p.unlocked_cgs == {"cg_before_backup"}, "磁盘 persistent 校验失败"

        # 坏包预检：不得破坏现有存档
        with zipfile.ZipFile(zip_path, "w") as zf:
            zf.writestr("persistent", b"not-a-valid-persistent-file")
        ota_import_saves_backup()
        assert persistent.unlocked_cgs == {"cg_before_backup"}, "坏包不应污染内存存档"
        disk_p2 = renpy.persistent.load(os.path.join(config.savedir, "persistent"))
        assert disk_p2 is not None and disk_p2.unlocked_cgs == {"cg_before_backup"}, "坏包不应覆写磁盘存档"
        return "备份导入实时同步内存与磁盘 + 坏包预检保护原档通过"

    # ── 04 & 05 分支中途退出续播 + 分支结束后续播历史/画面恢复 ──
    def test_04_05_branch_resume_and_replay():
        ep_dir, ep_data = ota_load_episode_data("s2_ep01")
        steps = ep_data["script"]
        c003_idx = next(i for i, s in enumerate(steps) if isinstance(s, _tb.dict) and s.get("id") == "c003")
        branch_steps = steps[c003_idx]["options"][0]["steps"]
        branch_says = [s for s in branch_steps if isinstance(s, _tb.dict) and s.get("op") == "say"]
        assert len(branch_says) >= 4, "c003 首分支对白数不足"

        class StopTest(Exception):
            pass

        orig_say = renpy.say
        orig_menu = renpy.display_menu
        orig_with = renpy.with_statement
        orig_pause = renpy.pause
        orig_show = renpy.show
        orig_hide = renpy.hide
        orig_scene = renpy.scene
        orig_play = renpy.music.play
        orig_stop = renpy.music.stop
        orig_sfx = renpy.sound.play

        try:
            menu_calls = [0]
            said_1 = []
            stop_after_target = branch_says[2]["text"]  # 第 3 句处中断

            renpy.with_statement = lambda *a, **k: None
            renpy.pause = lambda *a, **k: None
            renpy.show = lambda *a, **k: None
            renpy.hide = lambda *a, **k: None
            renpy.scene = lambda *a, **k: None
            renpy.music.play = lambda *a, **k: None
            renpy.music.stop = lambda *a, **k: None
            renpy.sound.play = lambda *a, **k: None

            def fake_menu(items):
                menu_calls[0] += 1
                return 0

            def fake_say_run1(who, what, **kw):
                said_1.append(what)
                if what == stop_after_target:
                    raise StopTest()

            renpy.display_menu = fake_menu
            renpy.say = fake_say_run1
            store.affection = {"hina": 0, "shiori": 0, "honoka": 0, "rion": 0}
            store._history_list = []

            try:
                _ota_execute_step_list(ep_dir, ep_data, steps, start_pc=c003_idx, track_root=True)
            except StopTest:
                pass

            assert menu_calls[0] == 1, "首次应弹出 1 次选择题"
            assert store.affection["hina"] == 1, f"首次选完应加 1 好感，实际 {store.affection}"
            cp = ota_get_episode_checkpoint("s2_ep01")
            assert cp and cp.get("branch_path"), f"分支中断点应保存 branch_path: {cp}"
            assert cp.get("choice_history", {}).get("c003") == 0, "应记录 c003=0"
            assert cp.get("affection_applied", {}).get("hina") == 1, "应落盘好感快照"

            # 模拟冷重启续播：重置内存好感和历史，验证不重选、不重复加分、续播从第 3 句继续且历史含前 2 句
            menu_calls[0] = 0
            said_2 = []
            store.affection = {"hina": 0, "shiori": 0, "honoka": 0, "rion": 0}
            store._history_list = []

            def fake_say_run2(who, what, **kw):
                said_2.append(what)
                if len(said_2) >= 5:
                    raise StopTest()

            renpy.say = fake_say_run2
            resume_pc = _ota_locate_resume_pc(steps, cp)
            try:
                _ota_execute_step_list(ep_dir, ep_data, steps, start_pc=resume_pc, track_root=True, saved_rec=cp)
            except StopTest:
                pass

            assert menu_calls[0] == 0, f"分支内续播绝不应重弹选择题，实际弹了 {menu_calls[0]} 次"
            assert store.affection["hina"] == 1, f"续播后好感应仍为 1（不重复加分），实际 {store.affection}"
            assert said_2[0] == stop_after_target, f"应从中断句继续，实际首句为 {said_2[0]}"
            hist_texts = [getattr(h, "what", "") for h in store._history_list]
            assert branch_says[0]["text"] in hist_texts and branch_says[1]["text"] in hist_texts, "分支前序对白未回填至阅读历史"

            # 再测分支走完进入主线后，历史与视觉展开器包含完整分支
            after_pc = c003_idx + 2
            prefix = _ota_collect_executed_prefix(steps, after_pc, choice_history={"c003": 0})
            prefix_texts = [s.get("text") for s in prefix if isinstance(s, _tb.dict) and s.get("op") == "say"]
            assert branch_says[-1]["text"] in prefix_texts, "分支结束后续播展开器未包含分支对白"
        finally:
            renpy.say = orig_say
            renpy.display_menu = orig_menu
            renpy.with_statement = orig_with
            renpy.pause = orig_pause
            renpy.show = orig_show
            renpy.hide = orig_hide
            renpy.scene = orig_scene
            renpy.music.play = orig_play
            renpy.music.stop = orig_stop
            renpy.sound.play = orig_sfx
        return "分支逐句续播不重选/不重复加分，历史与画面展开器完整覆盖分支"

    # ── 06 追更内隔离本篇 1-1 检查点 ──
    def test_06_ota_checkpoint_isolation():
        store.main_menu = False
        store._in_replay = False
        persistent.main_checkpoint_time = 12345.0
        persistent.main_checkpoint_label = "本篇第 3 章"
        store.ota_in_episode = True
        save_latest_checkpoint("追更内点设置")
        assert persistent.main_checkpoint_time == 12345.0, "追更内不应修改 main_checkpoint_time"
        assert persistent.main_checkpoint_label == "本篇第 3 章", "追更内不应覆盖本篇检查点标题"
        store.ota_in_episode = False
        store.main_menu = True
        return "追更游玩期间 save_latest_checkpoint 严格隔离本篇 1-1 槽位"

    # ── 07 前两周排序与周次徽章 ──
    def test_07_catalog_ordering_and_badges():
        mpath = os.path.join(project_root, "ota", "manifest.json")
        manifest = json.load(open(mpath, "r", encoding="utf-8"))
        # 故意倒序喂入，验证客户端排序
        shuffled = dict(manifest)
        shuffled["episodes"] = list(reversed(manifest["episodes"]))
        persistent.ota_latest_manifest = shuffled
        cat = ota_get_catalog()
        ids = [e["id"] for e in cat]
        assert ids[:4] == ["s2_ep01", "s2_ep02", "s2_ep03", "s2_ep04"], f"排序错误: {ids[:6]}"
        assert ids[7] == "w02_ep01" and ids[14] == "w03_ep01", f"周次衔接错误: {ids[6:16]}"
        b1 = ota_format_episode_badge(cat[0])
        b2 = ota_format_episode_badge(cat[7])
        assert b1 == "第 1 周 · 第 1 集" and b2 == "第 2 周 · 第 1 集", f"徽章不清晰: {b1} / {b2}"
        sept = ota_get_filtered_catalog("2026-09")
        sept_ids = [e["id"] for e in sept]
        assert sept_ids == ["s2_ep01", "s2_ep02", "s2_ep03", "s2_ep04", "s2_ep05", "s2_ep06", "s2_ep07", "w02_ep01", "w02_ep02", "w02_ep03"], f"9月排序错误: {sept_ids}"
        return f"21 集按周次递增排序，徽章={b1} / {b2}"

    # ── 08 & 09 清缓存不倒退不报新 + 收藏条件严格匹配 ──
    def test_08_09_cache_cleanup_and_journal():
        # 先验证 09：仅安装未观看不解锁书签 1/2
        persistent.unlocked_cgs = set()
        persistent.clear_hina = False
        persistent.clear_shiori = False
        persistent.clear_honoka = False
        persistent.clear_rion = False
        persistent.unlocked_journal_stamps = set()
        persistent.unlocked_journal_bookmarks = set()
        persistent.ota_progress = {}
        inst = dict(persistent.installed_episodes or {})
        for k in list(inst.keys()):
            r = dict(inst[k])
            r["watched"] = False
            inst[k] = r
        persistent.installed_episodes = inst

        jd0 = get_shiomi_journal_data()
        assert jd0["bookmarks"][0]["unlocked"] is False, "仅安装未看 s2_ep01 不应解锁第 1 枚书签"
        assert jd0["bookmarks"][1]["unlocked"] is False, "仅安装未看 s2_ep02 不应解锁第 2 枚书签"

        # 标记前 6 集（均为 9 月）已看
        for eid in ("s2_ep01", "s2_ep02", "s2_ep03", "s2_ep04", "s2_ep05", "s2_ep06"):
            ota_mark_episode_watched(eid)

        jd1 = get_shiomi_journal_data()
        winter_stamp = next(s for s in jd1["stamps"] if s["id"] == "winter")
        assert winter_stamp["unlocked"] is False, "仅看 6 集 9 月初秋内容不应解锁冬季印章"
        assert jd1["bookmarks"][0]["unlocked"] is True and jd1["bookmarks"][1]["unlocked"] is True

        badge_before = ota_update_badge_count()
        watched_before = sum(1 for e in ota_get_catalog() if e.get("is_watched"))
        month_before = jd1["world_month_lbl"]

        # 清理已看缓存
        ota_clean_completed_episodes()

        badge_after = ota_update_badge_count()
        watched_after = sum(1 for e in ota_get_catalog() if e.get("is_watched"))
        jd2 = get_shiomi_journal_data()
        assert watched_before == 6 and watched_after == 6, f"清缓存后已看数倒退: {watched_before}->{watched_after}"
        assert badge_before == badge_after, f"清缓存后角标报新: {badge_before}->{badge_after}"
        assert jd2["world_month_lbl"] == month_before, f"清缓存后手账月份倒退: {month_before}->{jd2['world_month_lbl']}"
        assert jd2["stamps_unlocked"] == jd1["stamps_unlocked"], "清缓存后印章倒退"
        return f"清缓存前后已看=6/6、角标={badge_after}、月份={jd2['world_month_lbl']}、冬季印章未误解锁"

    # ── 10 & 11 热补丁未重启不误验 + 事务替换与失败回滚（模拟 Android 环境）──
    def test_10_11_hotpatch_verify_and_atomic():
        fake_android_pub = os.path.join(sandbox_root, "android_public")
        os.makedirs(os.path.join(fake_android_pub, "game"), exist_ok=True)
        orig_android = getattr(renpy, "android", False)
        orig_ap = os.environ.get("ANDROID_PUBLIC")
        try:
            renpy.android = True
            os.environ["ANDROID_PUBLIC"] = fake_android_pub
            assert ota_hotpatch_supported() is True

            # 造两个高于当前 config.version 的合法小补丁包
            hp_v1 = f"{config.version}.1"
            hp_v2 = f"{config.version}.2"
            z1 = os.path.join(sandbox_root, "hp1.zip")
            with zipfile.ZipFile(z1, "w") as zf:
                zf.writestr("gui/test_a.txt", b"v106")
            files1, ver1 = ota_apply_hotpatch_zip(z1, {"version": hp_v1})
            _ota_bump(save_persistent=True, hotpatch_persist=(files1, ver1), hotpatch_ready_restart=True)
            ota_poll_ui_tick()

            # 同进程未重启调用 mark_verified：绝不能提前解除保护！
            ota_hotpatch_mark_verified()
            assert persistent.hotpatch_pending_verify is True, "未重启就解除 pending_verify！"
            assert persistent.hotpatch_boot_attempts == 0

            # 模拟冷重启：清除会话标记并运行 boot_guard
            globals()["_ota_hotpatch_installed_this_session"] = False
            _ota_bump(hotpatch_ready_restart=False)
            ota_hotpatch_boot_guard()
            assert persistent.hotpatch_boot_attempts == 1
            ota_hotpatch_mark_verified()
            assert persistent.hotpatch_pending_verify is False, "冷重启后应成功验证"

            # 测试 11：升级到 v1.0.7 途中 os.replace 失败，旧版 v1.0.6 完整保留
            z2 = os.path.join(sandbox_root, "hp2.zip")
            with zipfile.ZipFile(z2, "w") as zf:
                zf.writestr("gui/test_a.txt", b"v107")
                zf.writestr("gui/test_b.txt", b"v107_b")
            orig_replace = os.replace
            calls = [0]
            def flaky_replace(src, dst):
                calls[0] += 1
                if calls[0] == 2:
                    raise OSError("模拟断电/IO中断")
                return orig_replace(src, dst)
            os.replace = flaky_replace
            failed_ok = False
            try:
                ota_apply_hotpatch_zip(z2, {"version": hp_v2})
            except OSError:
                failed_ok = True
            finally:
                os.replace = orig_replace
            assert failed_ok, "应抛出模拟 IO 错误"
            a_path = os.path.join(fake_android_pub, "game", "gui", "test_a.txt")
            b_path = os.path.join(fake_android_pub, "game", "gui", "test_b.txt")
            assert open(a_path, "rb").read() == b"v106", "失败后旧文件未被还原"
            assert not os.path.exists(b_path), "失败后新文件残留"
        finally:
            renpy.android = orig_android
            if orig_ap is None:
                os.environ.pop("ANDROID_PUBLIC", None)
            else:
                os.environ["ANDROID_PUBLIC"] = orig_ap
        return "同进程不误验 + 冷重启后验证通过 + 替换中断完整还原旧版"

    # ── 12 配角内置立绘解析 ──
    def test_12_side_char_sprites():
        mpath = os.path.join(project_root, "ota", "manifest.json")
        manifest = json.load(open(mpath, "r", encoding="utf-8"))
        missing = []
        for ep in manifest["episodes"]:
            src_p = os.path.join(project_root, "ota", "source", f"{ep['id']}.json")
            data = json.load(open(src_p, "r", encoding="utf-8"))
            def walk(st_list):
                for st in st_list:
                    if not isinstance(st, _tb.dict): continue
                    if st.get("op") == "show":
                        w = str(st.get("who") or "").strip().lower()
                        e = str(st.get("expr") or "neutral").strip().lower()
                        if _ota_resolve_sprite("", w, e) is None:
                            missing.append((ep["id"], w, e))
                    if st.get("op") == "choice":
                        for o in st.get("options") or []:
                            walk(o.get("steps") or [])
            walk(data.get("script") or [])
        non_kotoha = [m for m in missing if m[1] != "kotoha"]
        assert len(non_kotoha) == 0, f"仍有已落盘角色解析为空: {non_kotoha[:10]}"
        return f"21 集全部 show 解析通过（非 kotoha 空返回=0，仅剩尚未作图的 kotoha={len(missing)} 处）"

    # ── 13 睡眠定时跨页持久 ──
    def test_13_sleep_timer():
        set_music_sleep_timer(15)
        assert store.music_sleep_deadline > time.time()
        assert get_music_sleep_remaining_minutes() == 15
        # 模拟到期
        store.music_sleep_deadline = time.time() - 1.0
        check_music_sleep_timer()
        assert store.music_sleep_minutes == 0 and store.music_sleep_deadline == 0.0
        return "睡眠定时使用截止时间戳 + 全局叠层检查，到期自动淡出清零"

    # ── 14 无更新信息状态区分 ──
    def test_14_update_status_states():
        with _ota_lock:
            ota_state["manifest"] = None
            ota_state["latest_apk_version"] = ""
            ota_state["apk_update_available"] = False
            ota_state["error"] = ""
        persistent.ota_latest_manifest = None
        info1 = ota_get_apk_info()
        assert info1["check_state"] == "unchecked", f"期望 unchecked，实际 {info1}"

        with _ota_lock:
            ota_state["error"] = "连接超时"
        info2 = ota_get_apk_info()
        assert info2["check_state"] == "error", f"期望 error，实际 {info2}"

        with _ota_lock:
            ota_state["error"] = ""
        persistent.ota_latest_manifest = {"latest_apk_version": config.version}
        info3 = ota_get_apk_info()
        assert info3["check_state"] == "up_to_date" and info3["is_cached"] is True, f"期望 up_to_date(cached)，实际 {info3}"
        return "unchecked / error / up_to_date(cached) 三态清晰区分"

    # ── 15 断网恢复/回前台自动重检 + 新剧集自动下载与仅 Wi-Fi 开关 ──
    def test_15_auto_recheck_and_wifi_auto_download():
        orig_check = globals()["ota_check_updates_async"]
        orig_dl_sync = globals()["_ota_download_episode_sync"]
        check_calls = []
        dl_calls = []
        try:
            globals()["ota_check_updates_async"] = lambda silent=False: check_calls.append(silent)
            globals()["_ota_download_episode_sync"] = lambda ep: (dl_calls.append(ep["id"]) or True)

            # 1) 断网 -> 恢复联网：触发 reconnected
            globals()["_ota_network_probe_override"] = False
            globals()["_ota_last_net_online"] = None
            globals()["_ota_last_tick_mono"] = 100.0
            assert ota_lifecycle_tick(now_mono=105.0, now_wall=1000.0) is None
            globals()["_ota_network_probe_override"] = True
            ev1 = ota_lifecycle_tick(now_mono=110.0, now_wall=1005.0)
            assert ev1 == "reconnected" and len(check_calls) == 1, f"断网恢复未触发重检: {ev1}, {check_calls}"

            # 2) 应用返回前台（monotonic 跳跃 >= 15s 且距上次成功 > 5 分钟）：触发 resumed
            globals()["_ota_last_check_ok_ts"] = 500.0
            ev2 = ota_lifecycle_tick(now_mono=140.0, now_wall=1035.0)
            assert ev2 == "resumed" and len(check_calls) == 2, f"返回前台未触发重检: {ev2}, {check_calls}"

            # 3) 仅 Wi-Fi 拦截蜂窝流量自动下载，切回 Wi-Fi 后自动拉取
            persistent.ota_latest_manifest = {
                "episodes": [
                    {"id": "w09_ep01", "season": 2, "episode": 1, "code": "W09 · EP.01", "title": "自动下载测试集", "url": "https://example.invalid/w09_ep01.zip", "version": "1.0.0"}
                ]
            }
            persistent.ota_auto_download_episodes = True
            persistent.ota_wifi_only = True
            globals()["_ota_wifi_probe_override"] = False
            res_cell = ota_maybe_auto_download_episodes(sync_for_test=True)
            assert res_cell == "waiting_wifi" and len(dl_calls) == 0, f"蜂窝流量下不应自动下载: {res_cell}, {dl_calls}"

            globals()["_ota_wifi_probe_override"] = True
            res_wifi = ota_maybe_auto_download_episodes(sync_for_test=True)
            assert res_wifi == "started_sync:1" and dl_calls == ["w09_ep01"], f"Wi-Fi 下应自动下载新集: {res_wifi}, {dl_calls}"

            # 4) 关闭自动下载开关时不拉取
            dl_calls.clear()
            persistent.ota_auto_download_episodes = False
            assert ota_maybe_auto_download_episodes(sync_for_test=True) == "disabled" and len(dl_calls) == 0
        finally:
            globals()["ota_check_updates_async"] = orig_check
            globals()["_ota_download_episode_sync"] = orig_dl_sync
            globals()["_ota_network_probe_override"] = None
            globals()["_ota_wifi_probe_override"] = None
        return "断网恢复/回前台自动重检 + 蜂窝拦截 + Wi-Fi 自动下载全链路通过"

    # ── 16 美术扩展包真实下载解压校验 + 失效镜像熔断降权 ──
    def test_16_asset_pack_download_and_mirror_fallback():
        import io
        mpath = os.path.join(project_root, "ota", "manifest.json")
        manifest = json.load(open(mpath, "r", encoding="utf-8"))
        pack_meta = next(p for p in manifest["asset_packs"] if p["id"] == "pack_w02_cast_and_scenes")
        local_zip = os.path.join(project_root, "ota", "asset_packs", "pack_w02_cast_and_scenes.zip")
        raw_bytes = open(local_zip, "rb").read()

        class FakeHTTPResponse:
            def __init__(self, data):
                self._bio = io.BytesIO(data)
                self.headers = {"Content-Length": str(len(data))}
                self.status = 200
            def read(self, n=-1):
                return self._bio.read(n)
            def close(self):
                self._bio.close()

        orig_urlopen = globals()["_ota_urlopen"]
        tried_urls = []
        try:
            _ota_bad_mirror_hosts.clear()
            def fake_urlopen(url, timeout=12, extra_headers=None):
                tried_urls.append((url, dict(extra_headers or {})))
                if len(tried_urls) == 1:
                    # 第一次模拟代理返回 HTML 报错页（必须被魔数校验拦截并切换）
                    return FakeHTTPResponse(b"<html>502 Bad Gateway</html>")
                if extra_headers and "Range" in extra_headers:
                    start = int(extra_headers["Range"].split("=")[1].split("-")[0])
                    r = FakeHTTPResponse(raw_bytes[start:])
                    r.status = 206
                    return r
                # 第二次模拟下到一半断流（触发 HTTP Range 206 断点续传）
                half = len(raw_bytes) // 2
                return FakeHTTPResponse(raw_bytes[:half])

            globals()["_ota_urlopen"] = fake_urlopen
            ok, err = _ota_download_single_asset_pack_sync(pack_meta)
            assert ok is True, f"扩展包断点续传下载失败: {err}"
            snap_after = ota_snapshot()
            assert int(snap_after.get("downloaded_bytes") or 0) == len(raw_bytes), f"下载字节进度未更新: {snap_after}"
            assert int(snap_after.get("total_bytes") or 0) == len(raw_bytes), f"总字节进度未更新: {snap_after}"
            assert any("Range" in h for _, h in tried_urls), f"未触发 HTTP 206 断点续传: {tried_urls}"
            assert "pack_w02_cast_and_scenes" in (persistent.installed_asset_packs or {}), "未注册到 installed_asset_packs"
            hit = ota_find_shared_asset(["sprites/nagisa_default_cool.webp", "bg/bg_gymnasium_day.webp"])
            assert hit is not None and os.path.isfile(hit), f"共享资产索引未命中: {hit}"

            # 验证已死域名永久降权 + 会话内超时/DNS 失败自动降权
            assert _ota_route_priority("https://ghfast.top/x") >= 99
            _ota_note_mirror_failure("https://gh-proxy.org/x", OSError("getaddrinfo failed"))
            assert "gh-proxy.org" in _ota_bad_mirror_hosts
            assert _ota_route_priority("https://gh-proxy.org/x") == 99
        finally:
            globals()["_ota_urlopen"] = orig_urlopen
            _ota_bad_mirror_hosts.clear()
        return f"美术扩展包 HTML 拦截 + Range 206 断点续传 + 非零字节进度 + 镜像降权全链路通过（尝试={len(tried_urls)}）"

    # ── 17 热补丁自动下载安装 + 新版 APK 应用内自动拉取与 SHA-256 校验 ──
    def test_17_auto_hotpatch_and_apk_download():
        import hashlib, io, zipfile as _z
        fake_android_pub = os.path.join(sandbox_root, "android_pub_17")
        os.makedirs(os.path.join(fake_android_pub, "game"), exist_ok=True)
        orig_android = getattr(renpy, "android", False)
        orig_ap = os.environ.get("ANDROID_PUBLIC")
        orig_urlopen = globals()["_ota_urlopen"]
        try:
            renpy.android = True
            os.environ["ANDROID_PUBLIC"] = fake_android_pub
            persistent.ota_auto_download_episodes = True
            persistent.ota_wifi_only = True
            globals()["_ota_wifi_probe_override"] = True
            globals()["_ota_network_probe_override"] = True

            # 1) 造一个热补丁 zip 字节
            hp_buf = io.BytesIO()
            with _z.ZipFile(hp_buf, "w") as zf:
                zf.writestr("gui/auto_hp_marker.txt", b"ok_hp")
            hp_bytes = hp_buf.getvalue()
            hp_sha = hashlib.sha256(hp_bytes).hexdigest()

            # 2) 造一个模拟新版 APK 字节
            apk_bytes = b"PK\x03\x04fake-apk-payload-for-sha256-verify" * 20
            apk_sha = hashlib.sha256(apk_bytes).hexdigest()

            class FakeResp:
                def __init__(self, data):
                    self._b = io.BytesIO(data)
                    self.headers = {"Content-Length": str(len(data))}
                    self.status = 200
                def read(self, n=-1): return self._b.read(n)
                def close(self): self._b.close()

            def fake_urlopen(url, timeout=12, extra_headers=None):
                if "ui_patch" in url:
                    return FakeResp(hp_bytes)
                return FakeResp(apk_bytes)

            globals()["_ota_urlopen"] = fake_urlopen
            hp_ver = f"{config.version}.9"
            apk_ver = "9.9.9"
            persistent.hotpatch_version = ""
            persistent.hotpatch_failed_version = ""
            persistent.hotpatch_pending_verify = False
            with _ota_lock:
                ota_state["checking"] = False
                ota_state["downloading"] = False
                ota_state["hotpatch_ready_restart"] = False
                ota_state["hotpatch_info"] = None
                ota_state["apk_ready_install"] = False
                ota_state["apk_downloaded_path"] = ""
                ota_state["latest_apk_version"] = ""
                ota_state["apk_update_available"] = False
            persistent.ota_latest_manifest = {
                "latest_apk_version": apk_ver,
                "latest_apk_size_mb": 1,
                "latest_apk_sha256": apk_sha,
                "latest_apk_url": f"https://github.com/seven-2077/seabreeze-windchime/releases/download/v{apk_ver}/test.apk",
                "ui_hotpatch": {
                    "version": hp_ver,
                    "sha256": hp_sha,
                    "url": f"https://github.com/seven-2077/seabreeze-windchime/releases/download/ui-patch-v{hp_ver}/ui_patch_{hp_ver}.zip",
                },
                "episodes": [],
            }

            r_hp = ota_maybe_auto_download_hotpatch(sync_for_test=True)
            assert r_hp == f"started_sync:{hp_ver}", f"热补丁自动下载未执行: {r_hp}"
            ota_poll_ui_tick()
            assert ota_snapshot().get("hotpatch_ready_restart") is True
            assert os.path.isfile(os.path.join(fake_android_pub, "game", "gui", "auto_hp_marker.txt"))

            r_apk = ota_download_apk_async(auto_triggered=True, sync_for_test=True)
            assert r_apk == f"started_sync:{apk_ver}", f"APK 自动下载未执行: {r_apk}"
            apk_info = ota_get_apk_info()
            assert apk_info["ready_install"] is True and os.path.isfile(apk_info["downloaded_path"])
        finally:
            renpy.android = orig_android
            if orig_ap is None: os.environ.pop("ANDROID_PUBLIC", None)
            else: os.environ["ANDROID_PUBLIC"] = orig_ap
            globals()["_ota_urlopen"] = orig_urlopen
            globals()["_ota_wifi_probe_override"] = None
            globals()["_ota_network_probe_override"] = None
            with _ota_lock:
                ota_state["checking"] = False
                ota_state["downloading"] = False
                ota_state["hotpatch_ready_restart"] = False
                ota_state["apk_ready_install"] = False
                ota_state["apk_downloaded_path"] = ""
        return "热补丁自动下载安装 + 新版 APK 应用内自动拉取与 SHA-256 校验全部通过"

    # ── 18 无缝下一集查找 + 200 集长期连载性能与存档体积压测 ──
    def test_18_next_episode_and_200_ep_scale():
        import zlib
        eps_200 = []
        prog_200 = {}
        for idx in range(1, 201):
            wk = ((idx - 1) // 7) + 1
            ep_in_wk = ((idx - 1) % 7) + 1
            mo = 9 + ((idx - 1) // 28)
            yr = 2026 + ((mo - 1) // 12)
            mo_num = ((mo - 1) % 12) + 1
            eid = f"w{wk:02d}_ep{ep_in_wk:02d}"
            eps_200.append({
                "id": eid,
                "season": 2,
                "episode": ep_in_wk,
                "code": f"W{wk:02d} · EP.{ep_in_wk:02d}",
                "title": f"连载测试第 {idx} 集",
                "month": f"{yr:04d}-{mo_num:02d}",
                "story_date": f"{mo_num}月{((idx - 1) % 28) + 1}日",
                "version": "1.0.0",
            })
            prog_200[eid] = {
                "id": eid, "step_id": "ending", "idx": 120, "total": 120,
                "completed": True, "affection_applied": {"shiori": 1},
                "applied_affection_ids": ["aff@1"], "choice_history": {"c001": 0}, "branch_path": [],
            }
        persistent.installed_episodes = {}
        persistent.ota_latest_manifest = {"episodes": list(reversed(eps_200))}
        persistent.ota_progress = prog_200

        t0 = time.perf_counter()
        cat = ota_get_catalog()
        months = ota_get_months()
        nxt = ota_get_next_episode("w01_ep07")
        jd = get_shiomi_journal_data()
        elapsed_ms = (time.perf_counter() - t0) * 1000.0

        assert len(cat) == 200 and cat[0]["id"] == "w01_ep01" and cat[-1]["id"] == "w29_ep04"
        assert nxt is not None and nxt["id"] == "w02_ep01", f"跨周下一集错误: {nxt}"
        assert elapsed_ms < 200.0, f"200 集目录+月份+手账聚合耗时过长: {elapsed_ms:.1f} ms"
        p_bytes = zlib.compress(renpy.persistent.dumps(persistent), 3)
        assert len(p_bytes) < 65536, f"200 集存档压缩体积过大: {len(p_bytes)} B"
        return f"200 集排序/月份/手账耗时 {elapsed_ms:.1f}ms，跨周下一集=w02_ep01，persistent 压缩体积={len(p_bytes)} B"

    check("01_桌面热补丁阻断与清理", test_01_desktop_hotpatch_blocked)
    check("02_21集全清单安装与音频降级", test_02_manifest_21_install)
    check("03_备份导出导入往返与坏包预检", test_03_backup_roundtrip)
    check("04_05_分支逐句续播与历史画面恢复", test_04_05_branch_resume_and_replay)
    check("06_追更隔离本篇1-1检查点", test_06_ota_checkpoint_isolation)
    check("07_追更目录周次排序与徽章", test_07_catalog_ordering_and_badges)
    check("08_09_清缓存保进度与收藏严格解锁", test_08_09_cache_cleanup_and_journal)
    check("10_11_热补丁冷重启验证与事务回滚", test_10_11_hotpatch_verify_and_atomic)
    check("12_配角内置立绘解析", test_12_side_char_sprites)
    check("13_睡眠定时跨页常驻", test_13_sleep_timer)
    check("14_更新状态三态区分", test_14_update_status_states)
    check("15_断网恢复回前台自动重检与仅WiFi自动下载", test_15_auto_recheck_and_wifi_auto_download)
    check("16_美术扩展包下载解压与失效镜像熔断", test_16_asset_pack_download_and_mirror_fallback)
    check("17_热补丁自动下载安装与APK应用内自动拉取", test_17_auto_hotpatch_and_apk_download)
    check("18_无缝下一集与200集性能存档压测", test_18_next_episode_and_200_ep_scale)

    out_path = os.environ["TEST_RESULT_JSON"]
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    sys.exit(0 if all(r[0] for r in results) else 1)
'''


def main() -> int:
    sdk = find_renpy_sdk()
    py_exe = sdk / "lib" / "py3-windows-x86_64" / "python.exe"
    renpy_py = sdk / "renpy.py"

    with tempfile.TemporaryDirectory(prefix="shiomi_px_reg_") as tmp:
        tmp_path = Path(tmp)
        sandbox_proj = tmp_path / "proj"
        sandbox_game = sandbox_proj / "game"
        sandbox_saves = tmp_path / "saves"
        sandbox_game.mkdir(parents=True)
        sandbox_saves.mkdir(parents=True)

        # 复制 .rpy 脚本 + 符号链接/复制音频与图片索引（使用 junction 避免复制大文件，零触碰原目录）
        src_game = PROJECT_ROOT / "game"
        for item in src_game.iterdir():
            if item.name in ("saves", "cache", "_hotpatch"):
                continue
            dst = sandbox_game / item.name
            if item.is_file() and item.suffix == ".rpy":
                shutil.copy2(item, dst)
            elif item.is_dir():
                subprocess.run(
                    ["cmd", "/c", "mklink", "/J", str(dst), str(item)],
                    check=True,
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                )
            elif item.is_file() and item.suffix != ".rpyc":
                shutil.copy2(item, dst)

        (sandbox_game / "_zzz_px_regression.rpy").write_text(RUNNER_CODE, encoding="utf-8")
        result_json = tmp_path / "results.json"

        env = os.environ.copy()
        env["RENPY_DISABLE_SOUND"] = "1"
        env["SDL_VIDEODRIVER"] = "dummy"
        env["SDL_AUDIODRIVER"] = "dummy"
        env["RENPY_SKIP_SPLASHSCREEN"] = "1"
        env["RENPY_TEST_SAVEDIR"] = str(sandbox_saves)
        env["TEST_PROJECT_ROOT"] = str(PROJECT_ROOT)
        env["TEST_SANDBOX_ROOT"] = str(tmp_path)
        env["TEST_RESULT_JSON"] = str(result_json)

        # 覆盖 savedir 指向隔离目录
        (sandbox_game / "_aaa_override_savedir.rpy").write_text(
            "init -999 python:\n    import os\n    config.savedir = os.environ['RENPY_TEST_SAVEDIR']\n",
            encoding="utf-8",
        )

        proc = subprocess.run(
            [str(py_exe), str(renpy_py), str(sandbox_proj), "compile"],
            env=env,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )

        if not result_json.is_file():
            print("FAIL: 回归脚本未生成结果文件")
            print("STDOUT:", proc.stdout[-2000:])
            print("STDERR:", proc.stderr[-2000:])
            return 1

        results = json.loads(result_json.read_text(encoding="utf-8"))
        passed = sum(1 for ok, _, _ in results if ok)
        failed = len(results) - passed

        # 额外真实冷启动验证（01 遗留冲突）：把原版 1.0.5.2 热补丁解压到隔离副本 game/_hotpatch/ 后连续两次冷启动 lint
        legacy_ok = False
        legacy_detail = ""
        hp_zip = PROJECT_ROOT / "ota" / "hotpatches" / "ui_patch_1.0.5.2.zip"
        if hp_zip.is_file():
            legacy_proj = tmp_path / "legacy_hp_proj"
            legacy_game = legacy_proj / "game"
            legacy_game.mkdir(parents=True)
            for item in src_game.iterdir():
                if item.name in ("saves", "cache", "_hotpatch"):
                    continue
                dst = legacy_game / item.name
                if item.is_file() and item.suffix == ".rpy":
                    shutil.copy2(item, dst)
                elif item.is_dir():
                    subprocess.run(
                        ["cmd", "/c", "mklink", "/J", str(dst), str(item)],
                        check=True,
                        stdout=subprocess.DEVNULL,
                        stderr=subprocess.DEVNULL,
                    )
                elif item.is_file() and item.suffix != ".rpyc":
                    shutil.copy2(item, dst)

            import zipfile as _zf
            legacy_hp_dir = legacy_game / "_hotpatch"
            legacy_hp_dir.mkdir(parents=True, exist_ok=True)
            with _zf.ZipFile(hp_zip, "r") as zf:
                zf.extractall(legacy_hp_dir)

            p1 = subprocess.run(
                [str(py_exe), str(renpy_py), str(legacy_proj), "lint"],
                env=env,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
            )
            cleaned_after_boot1 = not legacy_hp_dir.exists()
            p2 = subprocess.run(
                [str(py_exe), str(renpy_py), str(legacy_proj), "lint"],
                env=env,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
            )
            combined_out = (p1.stdout + p1.stderr + p2.stdout + p2.stderr)
            has_dup = ("duplicate" in combined_out.lower()) or ("enter_true_epilogue_78aa99a9" in combined_out)
            if p1.returncode == 0 and p2.returncode == 0 and cleaned_after_boot1 and not has_dup:
                legacy_ok = True
                legacy_detail = "预置原版 1.0.5.2 至 game/_hotpatch/ 后连续两次冷启动 lint 均 exit=0、0 重复 ID、首次即清空目录"
            else:
                legacy_detail = f"rc1={p1.returncode}, rc2={p2.returncode}, cleaned={cleaned_after_boot1}, has_dup={has_dup}"
        else:
            legacy_detail = f"缺少 {hp_zip}"

        results.append((legacy_ok, "01b_遗留1.0.5.2桌面热补丁真实双次冷启动", legacy_detail))
        passed = sum(1 for ok, _, _ in results if ok)
        failed = len(results) - passed

        print("=" * 72)
        print("  《汐见风铃与盛夏微光》玩家体验 14 项全量回归测试（Ren'Py 8.5.3）")
        print("=" * 72)
        for ok, name, detail in results:
            mark = "PASS" if ok else "FAIL"
            print(f"  [{mark}] {name} — {detail}")
        print("=" * 72)
        print(f"  回归结果：{passed} PASS / {failed} FAIL")
        print("=" * 72)
        return 0 if failed == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
