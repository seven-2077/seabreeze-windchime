## 本篇与个人线的恢复点。跨构建只使用已登记、能独立重建场景的章节入口。
default persistent.reader_autoplay = False

init -1 python:
    READER_ROUTES = _reader_main.ROUTES
    READER_ANCHORS = _reader_main.ANCHORS

    def reader_first_line(event, **kwargs):
        if event == "begin":
            _reading.restoring_main = False

    if reader_first_line not in config.all_character_callbacks:
        config.all_character_callbacks.append(reader_first_line)

    def reader_anchor(anchor):
        if not _reading.db or reader_previewing() or _reading.blocked:
            return
        route = getattr(store, "active_route", None) or "main"
        if anchor not in READER_ANCHORS.get(route, []):
            return
        store.reader_anchor_id = anchor
        if store.reader_credited_chapter != anchor:
            store.reader_credited_chapter = ""
        store.reader_anchor_vars = {"affection": dict(store.affection), "hud": True,
                                    "credited": store.reader_credited_chapter == anchor}
        if not _reading.restoring_main:
            reader_track_main()
            reader_guard_pause()

    def reader_commit_main(key, row, info):
        # 先将新现场写入另一槽并读回。账本切换成功之前，上次可加载的现场始终存在。
        current = _reading.db.data
        if row["revision"] != current["revision"] + 1:
            raise ValueError("记录已变化，不能写入旧现场")
        slot = row["slot"]
        if info:
            proof = {"reader_revision": row["revision"], "reader_route_revision": row["revision"]}
            try:
                renpy.save(slot, extra_info=info, extra_json=proof)
                saved = renpy.slot_json(slot) or {}
                if (not renpy.can_load(slot) or saved.get("reader_route") != key or
                        saved.get("reader_route_revision") != row["revision"] or
                        not _reader_main.native_allowed(saved, _reading.active_build)):
                    raise OSError("新检查点未能读回")
            except Exception as exc:
                raise OSError("现场保存失败") from exc
        routes = dict(current["routes"])
        routes[key] = row
        _reading.db.commit(focus="ending" if row["finished"] else "main", route=key,
                           routes=routes, unlocks=_reading.make_unlocks(persistent))
        if info:
            persistent.main_checkpoint_time = saved["_ctime"]
            persistent.main_checkpoint_label = info
            try:
                renpy.copy_save(slot, "1-1")
            except Exception as exc:
                renpy.log("旧版快捷槽未能同步，线路现场已保存 " + repr(exc))
                _reading.notice = "本篇位置已保存。快捷槽未同步，请从首页继续。"
        return True

    def reader_track_main(slot="", finished=False, source=None, info=None):
        if not _reading.db or reader_previewing() or store.ota_in_episode or _reading.blocked:
            return
        state = _reading.db.data
        key = store.active_route or "main"
        if key not in READER_ROUTES:
            return
        if info:
            if store.reader_anchor_id not in READER_ANCHORS[key] or state.get("focus") == "ending":
                return
            slot = "_reading-" + key
            if state["routes"].get(key, {}).get("slot") == slot:
                slot += "_prev"
        row = {"chapter":str(store.current_chapter), "anchor":store.reader_anchor_id,
               "variables":dict(store.reader_anchor_vars), "build":_reading.active_build, "slot":slot,
               "revision": state["revision"] + 1, "finished":bool(finished)}
        if source:
            row["source"] = source
        reader_write(reader_commit_main, key, row, info)

    def reader_finish():
        if _reading.db and not reader_previewing():
            reader_track_main(finished=True)
            reader_guard_pause()
            renpy.block_rollback()

    def reader_new_main():
        if _reading.db and _reading.db.data["routes"].get("main"):
            reader_write(_reader_book.snapshot, config.savedir, "before-start")
            reader_guard_pause()
        reader_set_mode(False)
        store.ota_in_episode = False
        store.ota_slot_checkpoint = None
        store.active_route = None
        store.affection = {key:0 for key in HEROINE_META}
        store._history_list = []
        store._history = True
        store.reader_anchor_id = ""
        store.reader_credited_chapter = ""
        store.reader_anchor_vars = {}
        renpy.block_rollback()

    def reader_restore_anchor(route, item=None):
        if item is None:
            item = _reading.db.data["routes"][route]
        anchor = item["anchor"]
        if anchor not in READER_ANCHORS.get(route, ()) or not renpy.has_label(anchor):
            raise ValueError("恢复入口已变更")
        reader_set_mode(False)
        store.ota_in_episode = False
        store.ota_slot_checkpoint = None
        store.active_route = None if route == "main" else route
        store._history_list = []
        store._history = True
        store.show_hud_ribbon = True
        store.reader_credited_chapter = anchor if item.get("variables", {}).get("credited") else ""
        saved = item.get("variables", {}).get("affection", {})
        store.affection = {key:int(saved.get(key, 0)) for key in HEROINE_META}
        return anchor

    def reader_main_slot(route, row):
        best = None
        if row.get("legacy"):
            return None
        expected = row.get("revision")
        for slot in renpy.list_slots(r"^(?:(?:auto|quick)-\d+|1-1|_reload-1|_reading-[a-z_]+)$"):
            if slot.startswith("_reading-") and slot != row.get("slot"):
                continue
            info = renpy.slot_json(slot) or {}
            if (info.get("reader_route") != route or info.get("reader_route_revision", info.get("reader_revision")) != expected
                    or not _reader_main.native_allowed(info, _reading.active_build) or not renpy.can_load(slot)):
                continue
            rank = (float(info.get("_ctime") or 0), slot)
            if best is None or rank > best:
                best = rank
        if best:
            return best[1]
        source = row.get("source") or {}
        slot = source.get("slot")
        if slot and renpy.can_load(slot):
            info = renpy.slot_json(slot) or {}
            if (info.get("_ctime") == source.get("time") and info.get("reader_route") == route
                    and _reader_main.native_allowed(info, _reading.active_build)):
                return slot
        return None

    def reader_loaded_main(info):
        route = store.active_route or "main"
        state = _reading.db.data
        row = state["routes"].get(route, {})
        # 当前现场重开不能推进修订号，否则杀进程后再开会误退回章首。
        if info and _reader_main.native_allowed(info, _reading.active_build) and not info.get("manual"):
            if row.get("revision") == info.get("reader_route_revision", info.get("reader_revision")) or (
                    row.get("source") and row["source"].get("slot") == info.get("slot")
                    and row["source"].get("time") == info.get("_ctime")):
                if state["focus"] != "main" or state["route"] != route:
                    reader_write(_reading.db.commit, focus="main", route=route)
                return
        source = {"slot":info["slot"], "time":info.get("_ctime")} if info and info.get("slot") else None
        reader_track_main(source=source)

    def reader_open_anchor(route, row):
        if _reading.blocked or _reading.pending:
            return
        try:
            _reader_book.snapshot(config.savedir, "before-anchor")
        except (OSError, ValueError):
            renpy.notify("当前进度尚未备份，请检查剩余空间后再切换。")
            return
        _reading.anchor_request = (route, row)
        if renpy.context_nesting_level():
            renpy.jump_out_of_context("reader_jump_anchor")
        else:
            renpy.jump("reader_jump_anchor")

    def reader_confirm_anchor(route, row):
        return Show("reader_anchor_ask", route=route, row=row)

    def reader_offer_legacy(slot):
        # 仅读者主动选择旧档时调用引擎的签名检查和变量读取接口。
        try:
            saved = renpy.get_save_data(slot)
            if not saved:
                return
            route, row = _reader_main.legacy_chapter(saved)
            if not renpy.has_label(row["anchor"]):
                raise ValueError("原章节不在当前版本中")
        except Exception:
            renpy.notify("暂时无法确认这份旧档的章节，原文件已保留。可尝试另一份记录。")
            return
        renpy.run(reader_confirm_anchor(route, row))


    def reader_resume_main(route):
        if not _reading.db:
            return Start()
        row = _reading.db.data["routes"].get(route)
        if not row:
            return Start()
        slot = reader_main_slot(route, row)
        if slot and not row.get("finished"):
            return Function(reader_load, slot)
        anchor = row.get("anchor")
        if anchor in READER_ANCHORS.get(route, ()) and renpy.has_label(anchor):
            return reader_confirm_anchor(route, row)
        if row.get("legacy") and row.get("slot") and renpy.can_load(row["slot"]):
            return Function(reader_offer_legacy, row["slot"])
        return ShowMenu("load")

    def reader_load(slot, manual=False):
        if _reading.blocked or _reading.pending or not renpy.can_load(slot):
            renpy.notify("未找到可用的存档。")
            return
        info = renpy.slot_json(slot) or {}
        if info.get("shiomi_kind") == "episode":
            eid = info.get("reader_episode")
            if (not eid or eid in _reading.retired or info.get("reader_preview") or not ota_get_installed_info(eid)
                    or info.get("reader_build") != _reading.active_build or info.get("reader_content") != reader_content_id(eid)
                    or _reading.db.data["episodes"].get(eid, {}).get("completed")):
                renpy.notify("连载状态已变化，请从剧场继续。")
                return
        elif not _reader_main.native_allowed(info, _reading.active_build):
            reader_offer_legacy(slot)
            return
        try:
            if _reading.db and (manual or not reader_slot_matches(slot)):
                _reader_book.snapshot(config.savedir, "before-load")
            _reading.load_info = dict(info, slot=slot, manual=manual)
            renpy.load(slot)
            _reading.load_info = None
        except Exception:
            _reading.load_info = None
            renpy.notify("旧档暂时无法加载。已保留当前进度，请从章节入口继续。")

    def reader_slot_action(index, is_save):
        if _reading.blocked or reader_previewing():
            return NullAction()
        if is_save or not _reading.db:
            return FileAction(index)
        name = "%s-%s" % (FileCurrentPage(), index)
        if not renpy.can_load(name):
            return NullAction()
        info = renpy.slot_json(name) or {}
        if info.get("shiomi_kind") == "episode":
            eid = info.get("reader_episode")
            if not eid or _reading.db.data["episodes"].get(eid, {}).get("completed"):
                if eid and ota_get_installed_info(eid):
                    return ota_play_action(eid, restart=True)
                if not eid:
                    return Confirm("旧版连载存档未记载集号。可从连载剧场按已保存的阅读位置继续。", ShowMenu("ota_theater"))
                return ShowMenu("ota_theater")
            if info.get("reader_build") != _reading.active_build or info.get("reader_content") != reader_content_id(eid):
                return Confirm("这集已有新版本，将按当前阅读记录定位。", ota_play_action(eid, resume=True))
        elif not _reader_main.native_allowed(info, _reading.active_build):
            route = info.get("reader_route")
            if info.get("reader_anchor") in READER_ANCHORS.get(route, ()) and info.get("reader_variables"):
                return reader_confirm_anchor(route, {"chapter":info.get("reader_chapter") or info.get("_save_name"),
                    "anchor":info["reader_anchor"], "variables":info["reader_variables"]})
            return Function(reader_offer_legacy, name)
        title = (info.get("_save_name") or "旧版记录").replace("[", "[[")
        return Confirm("载入「%s」？切换前会保留当前记录。" % title, Function(reader_load, name, True))

    def reader_action(plan):
        kind = plan["action"]
        if kind == "start":
            return Start()
        if kind == "main":
            return reader_resume_main(plan["route"])
        if kind == "play":
            return ota_play_action(plan["id"], resume=bool(plan["checkpoint"]))
        if kind in ("choose", "ending", "blocked"):
            return Show("reading_records")
        if kind in ("waiting", "caught"):
            last = plan.get("last") or {}
            if last.get("is_installed") and not last.get("missing_assets") and not last.get("revoked") and not last.get("requires_upgrade"):
                return ota_play_action(last["id"], restart=True)
            return ShowMenu("ota_theater")
        if kind == "assets":
            return [SetVariable("ui_ota_tab", "assets"), ShowMenu("ota_theater")]
        if kind == "download":
            return Function(ota_download_episode_async, plan["episode"])
        if kind == "upgrade":
            return [SetVariable("ui_ota_tab", "system"), ShowMenu("ota_theater")]
        return [Function(ota_check_updates_async), ShowMenu("ota_theater")]

label reader_jump_anchor:
    $ reader_position = reader_restore_anchor(*_reading.anchor_request)
    $ _reading.anchor_request = None
    $ renpy.block_rollback()
    jump expression reader_position
