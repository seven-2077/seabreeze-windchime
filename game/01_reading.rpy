## 长期记录与 Ren'Py 的交界。文件、线程和目录状态存在 Python 模块中，不跟随回退栈。
python early:
    import renpy as _reader_engine
    import shiomi.runtime as _reading
    import shiomi.content as _reader_content
    import shiomi.ledger as _reader_book
    import shiomi.mainstory as _reader_main
    from shiomi.dialogue import DialogueLine as _ReaderLine
    (renpy.register_sl_displayable("shiomi_line", _ReaderLine, style="dialogue", nchildren=0,
                                   scope=True, replaces=True)
          .add_positional("raw").add_positional("visible").add_property_group("text"))
    _reading.install_guard(_reader_engine)

default reader_preview = False
default reader_session = 0
default reader_anchor_id = ""
default reader_anchor_vars = {}
default reader_position = ""
default reader_credited_chapter = ""
default reader_episode_sha = ""

init -2 python:
    import builtins as _reader_types

    def reader_previewing():
        return bool(_reading.preview or getattr(store, "reader_preview", False))

    def reader_set_mode(replay=False):
        if _reading.auto_flags is None:
            _reading.auto_flags = (config.has_autosave, config.save_on_mobile_background,
                                   config.autosave_on_choice, config.autosave_on_quit)
        _reading.restoring_main = False
        store.reader_preview = _reading.preview = bool(replay)
        off = bool(replay or _reading.blocked)
        flags = (False, False, False, False) if off else _reading.auto_flags
        config.has_autosave, config.save_on_mobile_background, config.autosave_on_choice, config.autosave_on_quit = flags
        store.reader_session = _reading.begin_session()
        return None

    def reader_old_main():
        candidates = []
        for slot in renpy.list_slots(r"^(?:1-1|(?:auto|quick)-\d+|_reload-1)$"):
            info = renpy.slot_json(slot) or {}
            if info.get("shiomi_kind") == "episode" or info.get("reader_preview"):
                continue
            if slot != "1-1" and info.get("shiomi_kind") != "main":
                continue
            if renpy.can_load(slot):
                candidates.append((float(info.get("_ctime") or 0), slot, info))
        if not candidates:
            return {}
        _, slot, info = max(candidates, key=lambda x: x[0])
        return {"slot":slot, "chapter":info.get("_save_name") or persistent.main_checkpoint_label or "旧版记录",
                "anchor":info.get("reader_anchor") or "", "build":info.get("reader_build") or "",
                "variables":info.get("reader_variables") or {}, "legacy":True}

    def reader_start():
        reader_set_mode(False)
        if _reading.blocked:
            return
        try:
            if _reading.db is None:
                _reading.load_base(renpy)
                _reading.open_book(renpy, persistent, reader_old_main())
                _reading.finish_restore(_reader_engine, persistent)
                if _reading.catalog:
                    with _ota_lock:
                        ota_state["manifest"] = _reading.catalog
                    ota_refresh_shared_asset_index()
                if _reading.db.degraded:
                    _reading.notice = reader_recovery_text(_reading.db.data)
                if _reading.notice:
                    renpy.notify(_reading.notice)
            # 系统恢复只接受本次程序、阅读位置及内容均匹配的正式现场。
            if renpy.session.get("_reload_slot") == "_reload-1":
                if reader_slot_matches("_reload-1"):
                    _reading.load_info = renpy.slot_json("_reload-1")
                else:
                    renpy.session.pop("_reload_slot", None)
        except Exception as exc:
            renpy.log("读取进度失败 " + repr(exc))
            _reading.stop_writes(_reader_engine, "阅读记录校验未通过。已保留原档，请检查备份或更新应用。")

    def reader_slot_metadata():
        data = _reading.db.data
        return {
            "reader_build": _reading.active_build, "reader_revision": data["revision"],
            "reader_route_revision": data["routes"].get(store.active_route or "main", {}).get("revision"),
            "reader_route": getattr(store, "active_route", None) or "main",
            "reader_chapter": str(getattr(store, "current_chapter", "") or ""),
            "reader_preview": reader_previewing(),
            "reader_episode": store.ota_active_ep_id if store.ota_in_episode else "",
            "reader_content": getattr(store, "reader_episode_sha", "") if store.ota_in_episode else "",
            "reader_anchor": getattr(store, "reader_anchor_id", ""),
            "reader_variables": dict(getattr(store, "reader_anchor_vars", {}) or {}),
        }

    def reader_slot_matches(slot):
        if not slot or not renpy.can_load(slot) or not _reading.db:
            return False
        info = renpy.slot_json(slot) or {}
        if info.get("reader_preview") or info.get("reader_build") != _reading.active_build:
            return False
        if info.get("reader_revision") != _reading.db.data["revision"]:
            return False
        if info.get("shiomi_kind") == "episode":
            eid = info.get("reader_episode")
            return (_reading.db.data["focus"] == "serial" and eid == _reading.db.data["serial"] and eid not in _reading.retired
                    and info.get("reader_content") == reader_content_id(eid))
        return (_reader_main.native_allowed(info, _reading.active_build) and _reading.db.data["focus"] == "main"
                and info["reader_route"] == _reading.db.data["route"])

    def reader_content_id(eid):
        info = ota_get_installed_info(eid) or {}
        return info.get("script_sha256") or info.get("sha256") or info.get("version") or ""

    def reader_home(serial_only=False):
        if _reading.blocked:
            return {"action":"blocked"}
        if not _reading.db:
            return {"action":"start"}
        items = ota_get_catalog(include_retired=True) if serial_only or _reading.db.data["focus"] == "serial" else []
        online = not bool(ota_snapshot().get("offline"))
        return _reader_book.decide(_reading.db.data, items, synced=_reading.last_synced,
                                   online=online, serial_only=serial_only)

    def reader_write(callback, *args, **kwargs):
        if _reading.pending or _reading.blocked or reader_previewing() or _reading.db is None:
            return False
        if store.reader_session and store.reader_session != _reading.session_id:
            return False
        try:
            result = callback(*args, **kwargs)
            _reading.pending = None
            _reading.save_error = ""
            return result
        except (OSError, ValueError, TypeError) as exc:
            renpy.log("阅读进度尚未写入 " + repr(exc))
            _reading.pending = (callback, args, kwargs)
            _reading.save_error = "进度尚未保存。请检查可用空间后重试。"
            return False

    def reader_quit_incomplete():
        config.save_on_mobile_background = config.autosave_on_quit = config.has_autosave = False
        config.save_persistent = False
        renpy.quit()

    def reader_retry_write():
        if _reading.pending:
            request, _reading.pending = _reading.pending, None
            fn, args, kwargs = request
            if reader_write(fn, *args, **kwargs):
                _reading.sync_progress(persistent)
                try:
                    renpy.save_persistent()
                except Exception as exc:
                    renpy.log("设置未能同步，正式记录已经写入 " + repr(exc))
            elif not _reading.pending and _reading.save_error:
                _reading.pending = request
        return None

    def reader_record_episode(rec):
        if not _reading.db or reader_previewing():
            return False
        rec["option_ids"] = {key:fp[3:] for key,fp in (rec.get("choice_fps") or {}).items()
                             if fp and fp.startswith("id:")}
        rec["content_revision"] = store.reader_episode_sha
        state = _reading.db.data
        unlocks = _reading.make_unlocks(persistent)
        previous = state["episodes"].get(rec["id"], {})
        if (not _reading.pending and state["focus"] == "serial" and state["serial"] == rec["id"]
                and not _reading.db.degraded and state["unlocks"] == unlocks
                and all(previous.get(k) == v for k, v in rec.items() if k not in ("ts", "updated_at"))):
            return True
        if reader_write(_reading.db.record, rec, unlocks=unlocks):
            _reading.sync_progress(persistent)
            return True
        return False

    def reader_guard_pause():
        while _reading.pending:
            renpy.call_screen("reader_retry")

    def reader_boot_note():
        if _reading.blocked:
            return "原进度已保护"
        if _reading.notice:
            return _reading.notice
        return ""

init 8 python:
    if reader_start not in config.start_callbacks:
        config.start_callbacks.append(reader_start)

screen reader_retry(overlay=False):
    modal True
    zorder 1100
    key "game_menu" action NullAction()
    key "rollback" action NullAction()
    key "dismiss" action NullAction()
    add Solid("#041425D9")
    frame:
        align (0.5, 0.5)
        xsize 1060
        background Frame("gui/frame.png", 46, 46, 46, 46)
        padding (68, 52)
        vbox:
            spacing 24
            text "这一页还没有保存" size 40 color "#FFE4AC" font gui.bold_text_font
            text _reading.save_error size 28 color "#F3F5F8"
            text "重试会留在这一页。退出后只能从上一次成功保存的地方继续。" size 26 color "#CDE6FF" xmaximum 920 line_spacing 6
            hbox:
                spacing 26
                button:
                    id "reader_save_retry"
                    style "ota_watch_btn"
                    xsize 436
                    ysize (132 if renpy.mobile else 94)
                    action (Function(reader_retry_write) if overlay else [Function(reader_retry_write), Return()])
                    text "重试保存" style "ota_watch_btn_text" align (0.5, 0.5)
                textbutton "退出游戏…" style "prefs_flat_tab" xsize 436 ysize (132 if renpy.mobile else 94) action Show("reader_retry_exit")

screen reader_retry_exit():
    modal True
    zorder 1200
    key "game_menu" action Hide("reader_retry_exit")
    key "K_AC_BACK" action Hide("reader_retry_exit")
    add Solid("#061326F5")
    frame:
        align (0.5, 0.5)
        background Frame("gui/frame.png", 46, 46, 46, 46)
        padding (62, 52)
        vbox:
            spacing 30
            text "退出会放弃尚未保存的这一段。" font gui.bold_text_font size 36 color "#FFE4AC"
            hbox:
                spacing 26
                textbutton "留下重试" style "ota_watch_btn" xsize 340 ysize 112 action Hide("reader_retry_exit")
                textbutton "保留上次进度并退出" style "prefs_flat_tab" xsize 428 ysize 112 action Function(reader_quit_incomplete)
