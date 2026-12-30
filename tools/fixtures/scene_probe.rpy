# 仅注入临时副本。通过引擎真实启动及交互循环验收，不向成品内置测试指令。
init 990 python:
    import os as _inspect_os
    import time as _inspect_time
    import json as _inspect_json
    from pathlib import Path as _InspectPath
    import builtins as _inspect_builtins
    _inspect_dest = _InspectPath(_inspect_os.environ["SHIOMI_INSPECT"])
    _inspect_case = _inspect_os.environ["SHIOMI_SCENE"]
    _inspect_qa = _inspect_builtins.dict(stage=0, ready=0, capture=[], last=None, began=_inspect_time.monotonic())
    config.physical_width = 1920
    config.physical_height = 1080

    def _inspect_feed(url, timeout=8, extra_headers=None):
        import copy, io, zipfile
        assert "/ota/v2/" in url
        _inspect_qa["calls"].append(url)
        eid = "w06_ep01"
        if url.endswith("manifest.json"):
            catalog = copy.deepcopy(_reading.catalog)
            if eid not in catalog["story_order"]:
                raw = _reader_book.encode({"id":eid,"script":[{"id":"s","op":"say","text":"验收第 36 集"}]})
                payload = io.BytesIO()
                with zipfile.ZipFile(payload, "w") as archive:
                    archive.writestr("episode.json",raw)
                body = payload.getvalue()
                digest = _reader_book.digest(body)
                _inspect_qa["payload"] = body
                info = dict(catalog["episodes"][-1], id=eid, title="新的一天", week=6, episode=1, version="1.0.0",
                    url="https://raw.githubusercontent.com/seven-2077/seabreeze-windchime/main/ota/v2/episodes/" + eid + "-" + digest[:20] + ".zip",
                    size_bytes=len(body), sha256=digest, script_sha256=_reader_book.digest(raw))
                catalog["episodes"].append(info)
                catalog["story_order"].append(eid)
                catalog["revision"] += 1
            return io.BytesIO(_reader_book.encode(catalog))
        assert "w06_ep01-" in url and url.endswith(".zip")
        body = _inspect_qa["payload"]
        response = io.BytesIO(body)
        response.status = 200
        response.headers = {"Content-Length":str(len(body))}
        return response

    if _inspect_case == "arrival":
        _inspect_qa["calls"] = []
        _inspect_qa["wifi"] = False
        store._ota_urlopen = _inspect_feed
        store.ota_is_on_wifi = lambda: _inspect_qa["wifi"]
        store.ota_is_network_connected = lambda: True
        _inspect_os.environ["SHIOMI_SKIP_AUTO_OTA"] = "0"

    if _inspect_case == "home":
        _inspect_qa["shelf_draws"] = []
        _inspect_months = ota_get_months

        def _inspect_count_shelf():
            _inspect_qa["shelf_draws"].append(_inspect_time.monotonic())
            return _inspect_months()

        store.ota_get_months = _inspect_count_shelf

    def _inspect_done(error=""):
        report = {"assets":_inspect_qa.get("assets"), "images":_inspect_qa["capture"], "error":error, "stage":_inspect_qa["stage"],
                  "version":config.version, "build":_reading.active_build, "focus":reader_home()["action"],
                  "save":config.savedir, "idle_redraws":_inspect_qa.get("idle_redraws")}
        (_inspect_dest / (_inspect_case + ".json")).write_text(_inspect_json.dumps(report, ensure_ascii=False), encoding="utf8")
        renpy.quit()

    def _inspect_ready(name, seconds=0.8):
        state = _inspect_qa
        if name and not renpy.get_screen(name):
            return False
        if state["last"] != state["stage"]:
            state["last"] = state["stage"]
            state["ready"] = _inspect_time.monotonic() + seconds
            return False
        if _inspect_time.monotonic() < state["ready"]:
            return False
        state["stage"] += 1
        return True

    def _inspect_home_click():
        # 经原版车票或蓝色按钮进入，避免绕过界面绑定而误判续读正确。
        fresh = reader_home()["action"] == "start"
        resume = renpy.get_widget("main_menu", "home_resume")
        start = renpy.get_widget("main_menu", "home_start")
        assert start and start.action and resume
        assert bool(resume.action) != fresh
        renpy.run((start if fresh else resume).action)

    def _inspect_snap(name):
        path = _inspect_dest / (name + ".png")
        assert renpy.screenshot(str(path)), name
        _inspect_qa["capture"].append(name)
        print("SHIOMI_SCENE", name, flush=True)

    def _inspect_seed(mode):
        db = _reading.db
        assert db, _reading.blocked
        assert len(ota_get_catalog()) >= 35
        persistent.text_mode = {"trial":"ja", "end":"bilingual", "main":"bilingual"}.get(mode, "zh")
        persistent.font_scale = 1.4
        if mode == "guard":
            _reading.stop_writes(_reader_engine, "这份进度来自更新版本，请先更新应用。原文件已保留。")
            return
        if mode == "home":
            # Windows 将内置扩展美术收入 RPA。通过成品引擎验证每个逻辑文件能实际读取。
            count = 0
            for group in _reading.assets.values():
                for name in group.values():
                    assert renpy.loadable(name), name
                    with renpy.file(name) as asset:
                        assert len(asset.read(32)) == 32, name
                    count += 1
            assert count == 72, count
            _inspect_qa["assets"] = count
        if mode in ("home", "main", "native", "save_retry", "save_reopen"):
            return
        eid = {"teaser":"w02_ep04", "last":ota_get_catalog()[-1]["id"]}.get(mode,"s2_ep01")
        if eid != "s2_ep01":
            entries = ota_get_catalog()
            taken = [e["id"] for e in entries]
            db.commit(episodes={k:{"id":k, "completed":True} for k in taken[:taken.index(eid)]})
        folder, ep = ota_load_episode_data(eid)
        steps = ep["script"]
        if mode in ("end", "cancel", "suspended", "teaser", "last"):
            persistent.reader_autoplay = True
            item = next(step for step in reversed(steps) if step["op"] == "say")
            rec = {"id":eid, "idx":338, "step_id":item["id"]}
        else:
            choice = next(step for step in steps if step["op"] == "choice")
            opt = choice["options"][1]
            key = choice["id"]
            fp = _ota_option_fingerprint(opt)
            rec = dict(id=eid, step_id=key, idx=116, total=338, choice_history={key:1}, choice_fps={key:fp},
                       branch_path=[{"choice_key":key,"option_idx":1,"option_fp":fp, "sub_pc":2,
                                     "sub_step_id":opt["steps"][2]["id"]}],
                       affection_applied={"shiori":1}, applied_affection_ids=["choice_aff@%s:%s" % (key, opt["id"])],
                       scene_location="汐见电车 · 碧海坡道 · 汐见书阁", preview="风铃响起来的时候，我们正站在车站前的坡道上。")
        if mode == "old_replay":
            previous = _reader_book.from_legacy({eid:rec}, {}, watched=[eid])
            db.commit(**previous)
            assert reader_home()["id"] == "s2_ep02"
            assert reader_shelf_action(ota_get_catalog()[0]) == "继续旧回顾"
        else:
            db.record(rec)
        if mode == "routes":
            routes = {k:{"chapter":desc + " · 玻璃花房与海风的约定", "anchor":READER_ANCHORS[k][0],
                         "finished":k in ("rion", "hina"), "variables":{"affection":{}}}
                      for k, desc in READER_ROUTES.items()}
            db.commit(focus="choose", routes=routes)
            _reading.notice = reader_recovery_text(db.data)
        if mode == "waiting":
            persistent.reader_last_sync = "2026-12-27 18:37"
            db.commit(focus="serial", serial="", episodes={
                item["id"]: {"id":item["id"], "completed":True} for item in ota_get_catalog()})
        _reading.sync_progress(persistent)
        _inspect_qa["original"] = _reader_book.encode(db.data)

    def _inspect_line():
        return _reader_book.digest(str(renpy.get_widget("say", "what").text[0]).encode("utf8"))

    def _inspect_action():
        state = _inspect_qa
        step = state["stage"]
        mode = _inspect_case
        if renpy.get_screen("_exception") or _inspect_time.monotonic() - state["began"] > 75:
            _inspect_snap(mode + "-timeout")
            _inspect_done("引擎异常" if renpy.get_screen("_exception") else "等待画面超时")
        if mode == "arrival" and step == 1:
            if _inspect_ready("main_menu", 3):
                assert not _reading.blocked and _reading.last_synced, "未能从首页自动取得新目录"
                assert len(state["calls"]) == 1 and state["calls"][0].endswith("manifest.json"), state["calls"]
                assert ota_snapshot()["auto_next"] == "wifi" and not ota_get_installed_info("w06_ep01")
                done = {key:{"id":key,"completed":True} for key in _reading.catalog["story_order"][:-1]}
                _reading.db.commit(focus="serial", serial="", episodes=done)
                _reading.sync_progress(persistent)
                assert reader_home()["action"] == "download"
                state["old"] = _reader_book.encode(_reading.db.data)
                renpy.restart_interaction()
            return
        if mode == "arrival" and step == 2:
            if _inspect_ready("main_menu", 1.0):
                _inspect_snap("arrival-mobile")
                state["wifi"] = True
            return
        if mode == "arrival" and step == 3:
            if _inspect_ready("main_menu", 8.5):
                assert len(state["calls"]) == 2, state["calls"]
                assert reader_home()["action"] == "play" and reader_home()["id"] == "w06_ep01"
                assert _reader_book.encode(_reading.db.data) == state["old"]
                _inspect_snap("arrival-wifi")
                _inspect_done()
            return
        if step == 0 and _inspect_ready("main_menu", 1.65):
            if mode == "arrival":
                return
            assert not _reading.blocked, _reading.blocked
            if mode == "rebuild":
                _inspect_snap("rebuild-cover")
                row = _reading.db.data["routes"]["main"]
                assert row["build"] != _reading.active_build, "重新编译后仍然误认同包"
                assert row["anchor"] == "common_ch01" and reader_main_slot("main", row) is None
                _inspect_home_click()
                return
            if mode == "legacy_read":
                _inspect_snap("legacy-cover")
                assert reader_home()["action"] == "main" and _reading.db.data["routes"]["main"]["legacy"]
                assert renpy.can_load("1-2")
                data = renpy.get_save_data("1-2")
                assert data and data.get("current_chapter", "").startswith("第1章")
                assert "affection" in data, "旧版未初始化好感变量"
                state["old_stamp"] = renpy.slot_json("1-2")["_ctime"]
                _inspect_home_click()
                return
            if mode.startswith("native"):
                _inspect_snap(mode + "-return")
                assert reader_home()["action"] == "main"
                slot = reader_main_slot("main", _reading.db.data["routes"]["main"])
                assert slot, _reading.db.data["routes"]["main"]
                state["before_revision"] = _reading.db.data["revision"]
                _inspect_home_click()
                return
            _inspect_seed(mode)
            ota_state["offline"] = True
            _reading.last_synced = False
            renpy.restart_interaction()
        elif step == 1:
            if mode in ("legacy_read", "rebuild"):
                if _inspect_ready("reader_anchor_ask"):
                    _inspect_snap(mode + "-confirm")
                    action = renpy.get_widget("reader_anchor_ask", "reader_restore_action")
                    assert action
                    renpy.run(action.action)
            elif mode.startswith("native"):
                if _inspect_ready("say"):
                    _inspect_snap(mode + "-restored")
                    assert _reading.db.data["revision"] == state["before_revision"], "重开当前现场不能改变进度"
                    assert not _reading.restoring_main, "正常阅读未恢复保存"
                    assert reader_main_slot("main", _reading.db.data["routes"]["main"]), "再次启动将丢失现场"
                    config.autosave_on_quit = False
                    proof = "deep" if mode == "native_deep" else "first"
                    assert (_inspect_dest / (proof + ".digest")).read_text("ascii") == _inspect_line(), "现场恢复的台词不一致"
                    if mode == "native_again":
                        state["lines"] = [_inspect_line()]
                        renpy.end_interaction(True)
                    else:
                        _inspect_done()
            elif _inspect_ready("main_menu", 1.1):
                _inspect_snap(mode + "-cover")
                if mode == "guard":
                    _inspect_done()
                elif mode == "waiting":
                    assert reader_home()["action"] == "waiting"
                    _inspect_home_click()
                elif mode == "backup":
                    renpy.run(renpy.get_widget("main_menu", "home_load").action)
                elif mode in ("home", "routes"):
                    renpy.show_screen("reading_records")
                    renpy.restart_interaction()
                elif mode.startswith("trial"):
                    renpy.run(ota_play_action("s2_ep02"))
                elif mode == "old_replay":
                    renpy.run(ota_play_action("s2_ep01", resume=True, restart=True))
                else:
                    _inspect_home_click()
        elif mode == "native_again" and 2 <= step <= 5:
            if _inspect_ready("say", 0.53):
                line = _inspect_line()
                assert line not in state["lines"]
                state["lines"].append(line)
                if step == 5:
                    _inspect_snap("deep-checkpoint")
                    (_inspect_dest / "deep.digest").write_text(line, "ascii")
                    save_latest_checkpoint()
                    _inspect_done()
                else:
                    renpy.end_interaction(True)
        elif mode == "save_retry" and 2 <= step <= 5:
            if _inspect_ready("say", 0.8):
                if step == 2:
                    state["before_text"] = _inspect_line()
                    save_latest_checkpoint()
                    row = _reading.db.data["routes"]["main"]
                    state["old_slot"] = reader_main_slot("main", row)
                    assert state["old_slot"]
                    state["old_stamp"] = renpy.slot_json(state["old_slot"])["_ctime"]
                    state["before"] = _reader_book.encode(_reading.db.data)
                if step < 5:
                    renpy.end_interaction(True)
                else:
                    assert state["before_text"] != _inspect_line()
                    state["retry_text"] = _inspect_line()
                    safe = renpy.save
                    def full(*args, **kwargs):
                        raise OSError("模拟空间用尽")
                    try:
                        renpy.save = full
                        save_latest_checkpoint()
                        assert _reading.pending, "写入失败被吞掉"
                        assert _reader_book.encode(_reading.db.data) == state["before"], "账本已指向无效现场"
                        assert renpy.slot_json(state["old_slot"])["_ctime"] == state["old_stamp"]
                    finally:
                        renpy.save = safe
                    renpy.restart_interaction()
        elif mode == "save_retry" and step == 6:
            if _inspect_ready("night_eye_care_overlay", 1.2):
                _inspect_snap("save_retry-prompt")
                btn = renpy.get_widget("night_eye_care_overlay", "reader_save_retry")
                assert btn, "缺少重试入口"
                renpy.run(btn.action)
        elif mode == "save_retry" and step == 7:
            if _inspect_ready("say", 1.1):
                assert not _reading.pending and not _reading.save_error
                assert state["retry_text"] == _inspect_line(), "重试时不能跳过正文"
                assert reader_main_slot("main", _reading.db.data["routes"]["main"])
                (_inspect_dest / "retry.digest").write_text(_inspect_line(), "ascii")
                config.autosave_on_quit = False
                _inspect_snap("save_retry-complete")
                _inspect_done()
        elif step == 2:
            if mode == "rebuild":
                if _inspect_ready("say", 1.2):
                    assert _inspect_line() == (_inspect_dest / "first.digest").read_text("ascii")
                    assert store.reader_anchor_id == "common_ch01"
                    assert _reading.db.data["routes"]["main"]["build"] == _reading.active_build
                    _inspect_snap("rebuild-recovered")
                    _inspect_done()
            elif mode == "legacy_read":
                if _inspect_ready("say", 1.4):
                    assert store.reader_anchor_id == "common_ch01"
                    assert renpy.slot_json("1-2")["_ctime"] == state["old_stamp"]
                    assert not _reading.db.data["routes"]["main"].get("legacy")
                    assert list(_InspectPath(config.savedir).glob("reading-backups/legacy-*/1-1*.save"))
                    _inspect_snap("legacy-recovered")
                    _inspect_done()
            elif mode == "waiting":
                assert not reader_previewing() and not store.ota_in_episode, "续写车票在无新集时擅自重播末集"
                if _inspect_ready("reading_records"):
                    assert _reader_book.encode(_reading.db.data) == state["original"]
                    _inspect_snap("waiting-records")
                    _inspect_done()
            elif mode == "backup":
                if not state.get("postcard") and _inspect_ready("load"):
                    assert not renpy.get_screen("reading_records"), "明信片应直接进入六格读档"
                    _inspect_snap("backup-load")
                    assert renpy.get_widget("load", "reader_backup_open")
                    state["postcard"] = True
                    state["stage"] = 2
                    state["last"] = None
                    renpy.run(renpy.get_widget("load", "reader_records_open").action)
                elif state.get("postcard") and _inspect_ready("reading_records"):
                    open_backup = renpy.get_widget("reading_records", "backup_open")
                    assert open_backup, "拾光记忆缺少备份入口"
                    renpy.run(open_backup.action)
            elif mode in ("home", "routes"):
                if _inspect_ready("reading_records"):
                    _inspect_snap(mode + "-records")
                    renpy.hide_screen("reading_records")
                    if mode == "routes":
                        _inspect_done()
                    renpy.run(ShowMenu("ota_theater"))
            elif mode.startswith("trial") and renpy.get_screen("ota_recap_card"):
                if mode == "trial_back":
                    assert reader_previewing()
                    assert _reader_book.encode(_reading.db.data) == state["original"]
                    _inspect_snap("trial_back-recap")
                    state["stage"] += 1
                    renpy.run(renpy.get_widget("ota_recap_card", "reader_return_action").action)
                    return
                _inspect_snap("trial-recap")
                assert renpy.get_widget("ota_recap_card", "reader_return_action")
                result = renpy.run(renpy.get_widget("ota_recap_card", "reader_enter_action").action)
                assert result is True
                renpy.end_interaction(result)
            elif _inspect_ready("say", 1.4):
                widget = renpy.get_widget("say", "what")
                assert widget and widget.text[0] == store.shiomi_last_say_what
                assert widget.visible_line == split_bilingual(widget.text[0])[1 if persistent.text_mode == "zh" else 0]
                _inspect_snap(mode + "-dialogue")
                if mode == "trial":
                    assert reader_previewing()
                    assert store.current_raw_location == "海风学园 · 教室", store.current_raw_location
                    assert renpy.get_widget("say", "reader_quicksave") is None
                    assert _reader_book.encode(_reading.db.data) == state["original"]
                    renpy.run(reader_go_back())
                elif mode == "old_replay":
                    assert reader_previewing() and reader_preview_name() == "回顾中"
                    assert reader_home()["id"] == "s2_ep02"
                    assert store.ota_slot_checkpoint["branch_path"][0]["sub_step_id"] == "c003_o2_s02"
                    assert _reader_book.encode(_reading.db.data) == state["original"]
                    _inspect_done()
                elif mode in ("end", "cancel", "suspended", "teaser", "last"):
                    renpy.end_interaction(True)
                elif mode == "save_reopen":
                    assert (_inspect_dest / "retry.digest").read_text("ascii") == _inspect_line()
                    _inspect_done()
                elif mode == "main":
                    (_inspect_dest / "first.digest").write_text(_inspect_line(), "ascii")
                    save_latest_checkpoint()
                    assert renpy.can_load("_reading-main") and renpy.can_load("1-1")
                    _inspect_done()
                else:
                    assert store.ota_slot_checkpoint["branch_path"][0]["sub_step_id"] == "c003_o2_s02"
                    assert store.current_raw_location == "海风学园 · 海景走廊", store.current_raw_location
                    _inspect_done()
        elif step == 3:
            if mode == "backup" and _inspect_ready("prefs_maintenance_modal"):
                _inspect_snap("backup-open")
                renpy.run(renpy.get_widget("prefs_maintenance_modal", "backup_export").action)
                assert _reader_book.encode(_reading.db.data) == state["original"]
                import zipfile as backups
                with backups.ZipFile(_InspectPath(ota_get_public_dir()) / "shiomi_saves_backup.zip") as archive:
                    copies = [_reader_book.parse(archive.read(f)) for f in _reader_book.FILES if f in archive.namelist()]
                    assert max(copies, key=lambda r:r["revision"]) == _reading.db.data
                renpy.run(renpy.get_widget("prefs_maintenance_modal", "backup_restore").action)
            elif mode.startswith("trial") and not reader_previewing() and _inspect_ready("say", 1.5):
                _inspect_snap(mode + "-returned")
                assert store.ota_active_ep_id == "s2_ep01"
                assert store.ota_slot_checkpoint["branch_path"]
                _inspect_done()
            elif mode in ("cancel", "suspended", "teaser", "last") and _inspect_ready("ota_episode_endcard", 1.3):
                sc = renpy.get_screen("ota_episode_endcard")
                _inspect_snap(mode + "-finish")
                assert not reader_previewing()
                if mode == "last":
                    assert reader_home()["action"] == "waiting", reader_home()["action"]
                    assert not renpy.get_widget("ota_episode_endcard", "reader_stop_autoplay")
                    _inspect_done()
                elif mode == "cancel":
                    renpy.run(renpy.get_widget("ota_episode_endcard", "reader_stop_autoplay").action)
                elif mode == "suspended":
                    renpy.set_screen_variable("_tick", sc.scope["_tick"] - 80.0, screen="ota_episode_endcard")
                else:
                    renpy.run(renpy.get_widget("ota_episode_endcard", "reader_read_teaser").action)
            elif mode == "end" and _inspect_ready("ota_episode_endcard", 1.1):
                assert reader_home()["id"] == "s2_ep02"
                assert 1 <= renpy.get_screen("ota_episode_endcard").scope["_seconds"] < 6
                _inspect_snap("end-next")
            elif mode == "home" and _inspect_ready("ota_theater", 2.8):
                _inspect_snap("home-shelf")
                # 入场过渡结束后，静止的书架不应每个轮询周期都重建全部卡片。
                draws = state["shelf_draws"]
                assert draws
                state["idle_redraws"] = sum(_inspect_time.monotonic() - t < 1.5 for t in draws)
                assert state["idle_redraws"] <= 2, state["idle_redraws"]
                store.ui_ota_tab = "system"
                renpy.restart_interaction()
        elif step == 4 and mode == "backup" and _inspect_ready("confirm"):
            _inspect_snap("backup-confirm")
            assert _reader_book.encode(_reading.db.data) == state["original"]
            _inspect_done()
        elif step == 4:
            if mode in ("cancel", "teaser", "suspended") and _inspect_ready("ota_episode_endcard", 6.3):
                sc = renpy.get_screen("ota_episode_endcard")
                assert sc.scope["_auto_allowed"] is False or not persistent.reader_autoplay
                if mode == "teaser":
                    assert sc.scope["_details"] and store.ota_active_ep_id == "w02_ep04"
                else:
                    assert reader_home()["id"] == "s2_ep02" and store.ota_active_ep_id == "s2_ep01"
                _inspect_snap(mode + "-after")
                _inspect_done()
            elif mode == "home" and _inspect_ready("ota_theater", 1.6):
                _inspect_snap("home-updates")
                _inspect_done()
            elif mode == "end" and store.ota_active_ep_id == "s2_ep02":
                if renpy.get_screen("ota_recap_card"):
                    renpy.end_interaction(True)
                elif _inspect_ready("say", 1.3):
                    assert reader_home()["id"] == "s2_ep02"
                    _inspect_snap("end-playing-next")
                    _inspect_done()

    def _inspect_tick():
        import traceback
        try:
            _inspect_action()
        except (AssertionError, ValueError, OSError, TypeError, KeyError, IndexError, AttributeError, NameError):
            error = traceback.format_exc()
            _inspect_done(error)

    config.always_shown_screens.append("shiomi_inspect")

screen shiomi_inspect():
    zorder 3000
    timer 0.16 repeat True action Function(_inspect_tick, _update_screens=False)
