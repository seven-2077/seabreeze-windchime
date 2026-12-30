## 续写夏风接上最近一次阅读，拾光记忆保留原版明信片并提供分线记录。
init python:
    def reader_short(value, n=16):
        value = str(value or "").split("||")[-1].replace("\n", " ").strip()
        return value if len(value) <= n else value[:n-1] + "…"

    def reader_number(eid):
        if _reading.catalog:
            order = _reading.catalog["story_order"]
            if eid in order:
                return "第 %d 集" % (order.index(eid) + 1)
        return ota_format_episode_badge({"id":eid}) if eid else "连载"

    def reader_shelf_number(ep):
        if ep.get("kind") == "extra":
            return "番外"
        if not _reading.catalog:
            return ota_format_episode_badge(ep)
        number = reader_number(ep["id"])
        week, part = _ota_parse_week_ep(ep)
        if week and part:
            return "%s  ·  第 %d 周" % (number, week)
        return number

    def reader_month_name(month):
        key = month["key"]
        if len(key) == 7 and key[4] == "-" and key[:4].isdigit() and key[5:].isdigit():
            return "%s 年 %d 月" % (key[:4], int(key[5:]))
        return reader_short(month.get("label") or key, 7)

    def reader_filter(episodes, show_all):
        return list(episodes) if show_all else [e for e in episodes if not e.get("is_watched")]

    def reader_memory(state):
        # 只有读者打开拾光记忆才显示旧句。不披露未读内容或试读分支。
        eid = state.get("serial")
        rec = state.get("episodes", {}).get(eid, {})
        if not rec or rec.get("completed") or eid in _reading.retired:
            return ""
        sentence = str(rec.get("preview") or "").strip()
        if not sentence or sentence in ("剧情分支选择", "剧情分支", "本集完"):
            return ""
        excerpt = renpy.filter_text_tags(sentence, allow=[]).strip()
        # 旧档短摘录可能只保留了半边引号。只移除最外层，保留句内引用。
        for opening, closing in (("「", "」"), ("“", "”"), ("『", "』"), ('"', '"')):
            if excerpt.startswith(opening):
                excerpt = excerpt[1:]
                if excerpt.endswith(closing):
                    excerpt = excerpt[:-1]
                break
        return "上次读到   「%s」" % reader_short(excerpt, 29) if excerpt else ""

    def reader_sync_text(short=False):
        # 旧目录的时间不能说明新版书架已同步。
        stamp = str(getattr(persistent, "reader_last_sync", "") or "")
        if len(stamp) != 16 or not all(c in "0123456789- :" for c in stamp):
            return "尚未同步"
        return stamp[5:].replace("-", ".") + " 同步" if short else "上次同步 " + stamp

    def reader_recovery_text(book):
        focus = book.get("focus")
        if focus == "serial" and book.get("serial"):
            where = reader_number(book["serial"])
        elif focus == "main":
            row = book.get("routes", {}).get(book.get("route"), {})
            where = reader_short(row.get("chapter") or "本篇书签", 18)
        elif focus == "ending":
            where = "本篇结局"
        else:
            return "一份记录无法读取，已找回完整记录。请在拾光记忆确认位置。"
        return "一份记录无法读取，已恢复至「%s」。" % where

    def reader_endnote(plan):
        number = reader_number(plan.get("id"))
        return {
            "play": "书签已放好。下次打开，接着读" + number + "。",
            "assets": "本集已记下。补齐下一集的美术包就能继续。",
            "download": "本集已记下，下载" + number + "后就能继续。",
            "offline": "本集已记下，联网后可下载" + number + "。",
            "upgrade": "本集已记下。更新应用后就能继续阅读。",
            "missing": "本集已记下。请检查连载目录。",
            "revoked": "下一集暂不可用，你的阅读位置会保留。",
            "caught": "已经读到最新一集。下次海风来时，我们再见。",
            "waiting": "本集已记下。联网后会再检查新集。  " + reader_sync_text(),
        }.get(plan["action"], "这段夏日的记忆已经收好。")

    def reader_display_place(eid, rec, fallback):
        place = str(rec.get("scene_location") or "")
        # 兼容早期只记录整集行程的断点，不改写原记录。屏幕重复求值时只展开一次。
        if (eid and rec.get("step_id") and ("→" in place or place.count("·") > 1 or "分支" in place
                or rec.get("content_revision") != reader_content_id(eid))):
            token = (eid, rec.get("step_id"), str(rec.get("branch_path")), reader_content_id(eid))
            if _reading.display_place[0] != token:
                result = ""
                version, cp, reason = reader_resolve_resume(eid, rec)
                if version and cp.get("step_id"):
                    _, data = ota_load_episode_data(eid, version)
                    steps = (data or {}).get("script", [])
                    executed = _ota_collect_executed_prefix(steps, _ota_locate_resume_pc(steps, cp),
                        choice_history=cp.get("choice_history"), branch_path=cp.get("branch_path"),
                        choice_fps=cp.get("choice_fps"))
                    result = next((s.get("location") for s in reversed(executed) if s.get("location")), "")
                _reading.display_place = token, result
            place = _reading.display_place[1] or place
        if len(place) > 12 and "·" in place:
            place = place.rsplit("·", 1)[-1].strip()
        return place or fallback or ""

    def reader_caption(plan):
        kind = plan["action"]
        cp = plan.get("checkpoint") or {}
        ep = plan.get("episode") or {}
        number = reader_number(plan.get("id"))
        if kind == "play":
            if cp:
                place = reader_display_place(plan.get("id"), cp, ep.get("title"))
                date = str(cp.get("scene_date") or "").strip().replace("/", ".")
                detail = "分支中" if cp.get("branch_path") else reader_short(date, 5)
                return ("继续" + number, reader_short((detail + "   " if detail else "") + str(place or ""), 17))
            return ("开始" + number, reader_short(ep.get("title")))
        if kind == "main":
            row = plan.get("main") or {}
            label = "继续" + READER_ROUTES.get(plan.get("route"), "本篇")
            return (label, reader_short(row.get("chapter") or "回到上次的阅读位置"))
        if kind in ("waiting", "caught"):
            last = (plan.get("last") or {}).get("id")
            text = ("已追至" if kind == "caught" else "上次读至") + reader_number(last)
            if not last:
                text = "查看连载"
            available = plan.get("last") or {}
            if available.get("is_installed") and not available.get("missing_assets") and not available.get("revoked") and not available.get("requires_upgrade"):
                return (text, "重温本集   ·   " + (reader_sync_text(True) if kind == "waiting" else "保留原选择"))
            return (text, "打开追更剧场查看连载")
        return {
            "start":("开启盛夏", "共通篇   单节电车与蝉鸣初夏"),
            "ending":("选择下一段", "读连载，或回到另一条路线"),
            "choose":("接着读哪一段", "本篇与连载都为你保留了位置"),
            "blocked":("恢复阅读", "原存档已保留，查看详情"),
            "revoked":(number + "暂不可用", "保留进度   检查更新"),
            "upgrade":("更新后继续", number + "需要更新阅读器"),
            "missing":("原位置已保留", "更新目录后继续"),
            "offline":("联网后继续", number + ("缺少美术包" if ep.get("missing_assets") else "尚未下载")),
            "assets":("下载美术后继续", number + "需要补齐美术包"),
            "download":("下载后继续", number + "  " + ota_format_size(ep.get("size_bytes", 0))),
        }.get(kind, ("查看记录", "选择想读的故事"))

    def reader_route_detail(route, row):
        label = str(row.get("chapter") or "").strip()
        prefix = READER_ROUTES.get(route) or ""
        if prefix and label.startswith(prefix):
            label = label[len(prefix):].strip(" ·")
        return reader_short(label or "回到上次的阅读位置", 20)

    def reader_shelf_action(entry, current=None):
        if entry.get("is_watched"):
            return "继续旧回顾" if entry.get("legacy_replay") else "回顾本集"
        if not _reading.db:
            return "开始阅读"
        if current is None:
            current = reader_home(True).get("id", "")
        if entry["id"] == current:
            return "开始阅读"
        return "试读本集"

    def reader_preview_name():
        if ota_is_episode_watched(getattr(store, "ota_active_ep_id", "")):
            return "回顾中"
        return "试读中"

    def reader_confirm_play(eid, resume, replay, displayed_sha=""):
        # 屏幕预测可能早于真正点击，在跳转前重新验证目标。
        if _reading.blocked or _reading.pending:
            renpy.notify("请先处理尚未保存的进度。")
            return
        entry = next((e for e in ota_get_catalog() if e["id"] == eid), None)
        if (not entry or not entry["is_installed"] or entry.get("requires_upgrade") or entry.get("missing_assets")
                or (displayed_sha and displayed_sha != reader_content_id(eid))):
            renpy.notify("内容状态已变化，请重新选择。")
            renpy.restart_interaction()
            return
        if resume and not replay and _reading.shelf:
            checkpoint = ota_get_episode_checkpoint(eid)
            if checkpoint:
                pin, _, note = reader_resolve_resume(eid, checkpoint)
                if not pin:
                    _reading.notice = note
                    renpy.notify(note)
                    renpy.restart_interaction()
                    return
        if not getattr(store, "main_menu", False) and not reader_previewing():
            save_latest_checkpoint()
            if _reading.pending:
                return
        current = reader_home(True)
        has_saved = bool(resume and ota_get_episode_checkpoint(eid))
        is_replay = replay or (current.get("id") != eid and not has_saved) or entry["is_watched"]
        reader_set_mode(is_replay)
        store.ota_active_ep_id = eid
        store.ota_resume_from_checkpoint = bool(resume and (not is_replay or entry.get("legacy_replay")))
        if renpy.context_nesting_level():
            renpy.jump_out_of_context("play_ota_episode")
        else:
            renpy.jump("play_ota_episode")

    def reader_playlist_next(eid):
        if reader_previewing():
            return None
        if not _reading.db:
            return ota_get_next_episode(eid)
        plan = reader_home(True)
        if plan["action"] not in ("play", "download", "offline", "assets") or plan.get("id") == eid:
            return None
        return dict(plan["episode"], has_checkpoint=bool(plan.get("checkpoint")))

    def reader_file_ready():
        return bool(_reading.db and not (_reading.pending or _reading.blocked or
                     _reading.document_pending or reader_previewing() or ota_is_busy()) and store.main_menu)

    def reader_open_file(saving):
        if not reader_file_ready():
            renpy.notify("请在首页等待下载结束后再操作。")
            return
        try:
            from shiomi import portable
            from jnius import autoclass
            document = autoclass("org.renpy.android.ReaderDocuments")
            text = portable.dump(_reading.db.data, _reading.make_unlocks(persistent)) if saving else ""
            if not document.begin(saving, text):
                renpy.notify("未打开文件选择器，请稍后再试。")
                return
            _reading.document_pending = True
        except _reader_book.Damaged as error:
            renpy.notify(str(error))
        except Exception:
            renpy.notify("暂时无法打开系统文件，请保留本机备份。")

    def reader_finish_file():
        if not _reading.document_pending:
            return
        try:
            from jnius import autoclass
            reply = autoclass("org.renpy.android.ReaderDocuments").take()
            if not reply:
                return
        except Exception:
            reply = "error"
        _reading.document_pending = False
        renpy.restart_interaction()
        if reply == "saved":
            renpy.notify("阅读记录已另存到你选择的位置。")
        elif reply.startswith("read:"):
            reader_preview_file(reply[5:])
        elif reply != "cancel":
            renpy.notify("文件读写未完成。本机进度没有改变。")

    def reader_preview_file(text):
        from shiomi import portable
        if not reader_file_ready():
            renpy.notify("请回到首页并等待下载完成，再选择文件。")
            return
        try:
            book = portable.load(text)
            catalog = ota_get_catalog(include_retired=True)
            before = reader_backup_position(_reading.db.data, catalog)
            after = reader_backup_position(book, catalog)
            message = ("本机    " + before + "\n文件    " + after +
                       "\n\n用文件中的进度替换本机阅读位置？\n本篇从章首继续，保留已有收藏和手动档。")
            renpy.run(Confirm(message, Function(reader_apply_file, book, _reading.db.data["revision"])))
        except _reader_book.Newer:
            renpy.notify("文件来自较新版本，请先更新应用。")
        except (ValueError, KeyError, TypeError, OverflowError, RecursionError):
            renpy.notify("无法验证这份阅读文件。本机进度没有改变。")

    def reader_apply_file(book, revision):
        from shiomi import portable
        if not reader_file_ready():
            renpy.notify("当前状态已变化，请稍后重试。")
            return
        try:
            _reading.db = portable.apply(config.savedir, _reading.db, book,
                                         _reading.make_unlocks(persistent), revision)
        except (OSError, ValueError, TypeError, KeyError):
            renpy.notify("未能取回记录。请检查存储空间和本机进度后重试。")
            return
        _reading.sync_progress(persistent)
        reader_set_mode(False)
        renpy.hide_screen("prefs_maintenance_modal")
        renpy.hide_screen("reading_records")
        renpy.notify("已取回阅读记录。原进度已在本机备份。")
        renpy.restart_interaction()

    def reader_change_source(n):
        try:
            _reading.select_root(n)
            renpy.notify("已记下选择。请关闭应用后重新打开。")
        except (OSError, ValueError):
            renpy.notify("目录暂不可用，请检查存储权限。")

    def reader_replay_back():
        if _reading.db and _reading.db.data.get("focus") == "serial":
            item = reader_home()
            if item.get("action") == "play" and item.get("checkpoint"):
                return "回到" + reader_number(item.get("id"))
        return "回到首页"

    def reader_go_back():
        plan = reader_home()
        if plan.get("action") == "play" and plan.get("checkpoint"):
            return Function(reader_confirm_play, plan["id"], True, False)
        return MainMenu(confirm=False)

screen reader_story_row(side, heading, detail, selected_recent, badge, activation):
    button:
        style "reader_record"
        xsize 1176
        ysize (132 if renpy.mobile else 112)
        action activation
        fixed:
            xfill True
            yfill True
            if badge:
                add Transform(badge, fit="contain", xysize=(62, 68)) align (0.0, 0.5)
            text side xpos 86 yalign 0.5 font gui.name_text_font size 32 color "#ACDFFF"
            if selected_recent:
                text "最近" xpos 164 yalign 0.5 size 23 font gui.bold_text_font color "#FFD69C"
            text heading font gui.bold_text_font size 31 color "#FFF0C7" xpos 266 yalign 0.5
            text detail size 26 align (1.0, 0.5) xmaximum 516 text_align 1.0 color "#E2EDFF" substitute False

screen reading_records():
    modal True
    zorder 130
    # Android 的系统返回键默认用于逐句回退。弹层优先关闭自己，正文仍沿用原来行为。
    key "game_menu" action (Quit(confirm=True) if _reading.blocked else Hide("reading_records"))
    key "K_AC_BACK" action (Quit(confirm=True) if _reading.blocked else Hide("reading_records"))
    add Solid("#060D1ACC")
    frame:
        align (0.5, 0.5)
        xsize 1312
        background Frame("gui/prefs_card.png", 36, 36, 36, 36)
        padding (68, 44, 68, 54)
        vbox:
            xfill True
            spacing 20
            fixed:
                xsize 1176
                ysize (96 if renpy.mobile else 76)
                hbox:
                    yalign 0.5
                    spacing 14
                    add "gui/textbox/windchime_charm_small.png" yalign 0.5
                    text ("进度保护" if _reading.blocked else "续读记录") font gui.name_text_font size 36 color "#FCEABC" yalign 0.5
                if not _reading.blocked:
                    hbox:
                        align (1.0, 0.5)
                        spacing 18
                        button:
                            id "backup_open"
                            style "prefs_flat_tab"
                            xsize 230
                            ysize (94 if renpy.mobile else 64)
                            action Show("prefs_maintenance_modal")
                            text "存档备份" style "prefs_flat_tab_text" align (0.5, 0.5)
                        textbutton "关闭" style "prefs_flat_tab" xsize 172 ysize (94 if renpy.mobile else 64) action Hide("reading_records")
            if _reading.blocked:
                text _reading.blocked size 30 color "#FFF5DF"
                if _reading.candidates:
                    for _n, _folder in enumerate(_reading.candidates):
                        if _reader_book.player_files(_folder):
                            $ _where = ["原安装目录", "应用内部存储", "当前存档目录"][_n]
                            $ _count = len(_reader_book.player_files(_folder))
                            textbutton "[_where]    [_count] 份文件" style "ota_watch_btn" xsize 760 ysize 80 action Confirm("继续使用这份记录？其他目录仍会保留。", Function(reader_change_source, _n))
                text "请保留当前安装和存档，不要卸载或清除应用数据。" size 26 color "#C7E3FF"
                text "请从原下载渠道取回较新版本，直接覆盖安装。试读版和正式版的记录各自独立。" size 26 color "#C7E3FF" xmaximum 1140
                hbox:
                    spacing 22
                    textbutton "查看正式版本" style "prefs_flat_tab" xsize 360 ysize 96 action OpenURL(OTA_RELEASES_WEB_URL)
                    textbutton "退出游戏" style "prefs_flat_tab" xsize 280 ysize 96 action Quit(confirm=True)
            else:
                $ _book = _reading.db.data if _reading.db else {}
                $ _focus = _book.get("focus")
                $ _routes = _book.get("routes", {})
                $ _route = _book.get("route") or "main"
                $ _main = _routes.get(_route, {})
                $ _main_badge = HEROINE_META.get(_route, {}).get("badge", "gui/textbox/badge_default.png")
                $ _main_text = ("重温本章" if _main.get("finished") else ("查看旧档" if _main.get("legacy") else "继续" + READER_ROUTES.get(_route, "本篇"))) if _main else "开启共通篇"
                $ _main_detail = reader_route_detail(_route, _main) if _main else "单节电车与蝉鸣初夏"
                $ _serial = reader_home(True)
                $ _st, _sh = reader_caption(_serial)
                $ _memory = reader_memory(_book) if _focus == "serial" else ""
                if _focus == "ending":
                    text "这段故事已经读完。想继续连载，还是重温一个夏天？" color "#D5EAFF" size 27
                elif _memory:
                    text _memory font gui.text_font size 27 color "#E3EDFC" substitute False xmaximum 1160
                else:
                    text "本篇和连载分别记住位置。回顾时可以放心试选。" color "#D5EAFF" size 27
                if _reading.notice:
                    text _reading.notice size 24 color "#FFE5AC" xmaximum 1152
                use reader_story_row("本篇", _main_text, _main_detail, _focus in ("main", "ending"), _main_badge, [Hide("reading_records"), reader_resume_main(_route)])
                use reader_story_row("连载", _st, _sh, _focus == "serial", "gui/textbox/windchime_charm_small.png", [Hide("reading_records"), reader_action(_serial)])
                $ _rows = [(k, v) for k, v in READER_ROUTES.items() if k in _routes and k != _route]
                if _rows:
                    $ _row_h = 120 if renpy.mobile else 98
                    $ _capacity = 2 if renpy.mobile else 3
                    viewport:
                        xsize 1176
                        ysize min(_capacity, len(_rows)) * _row_h
                        scrollbars ("vertical" if len(_rows) > _capacity else None)
                        mousewheel True
                        draggable True
                        pagekeys True
                        vbox:
                            spacing 6
                            for _key, _caption in _rows:
                                $ _row = _routes[_key]
                                $ _name = reader_route_detail(_key, _row)
                                $ _stamp = HEROINE_META.get(_key, {}).get("badge", "gui/textbox/badge_default.png")
                                $ _button_label = "重温本章" if _row.get("finished") else "继续阅读"
                                button:
                                    style "reader_record"
                                    xsize (1136 if len(_rows) > _capacity else 1176)
                                    ysize (_row_h - 6)
                                    action [Hide("reading_records"), reader_resume_main(_key)]
                                    fixed:
                                        xfill True
                                        yfill True
                                        add _stamp yalign 0.5
                                        text _caption font gui.bold_text_font size 28 color "#99DCFF" xpos 70 yalign 0.5
                                        text _name size 27 color "#FFF5DC" xpos 262 yalign 0.5 substitute False
                                        text _button_label size 25 color "#E2EDFF" align (1.0, 0.5)
                hbox:
                    spacing 24
                    $ _feet = 106 if renpy.mobile else 78
                    textbutton "手动存档与旧记录" style "prefs_flat_tab" xsize (420 if _main else 576) ysize _feet action (Hide("reading_records") if renpy.get_screen("load") else [Hide("reading_records"), ShowMenu("load")])
                    textbutton "追更剧场" style "prefs_flat_tab" xsize (354 if _main else 576) ysize _feet action [Hide("reading_records"), ShowMenu("ota_theater")]
                    if _main:
                        textbutton "从头读本篇" style "prefs_flat_tab" xsize 354 ysize _feet action Confirm("重新开始共通篇？这会替换共通篇位置，其他路线、收藏与连载不变。", [Hide("reading_records"), Start()])

style reader_record is button:
    xsize 1176
    ysize 84
    padding (32, 10)
    background Frame("gui/prefs_card.png", 28, 22, 28, 22)
    hover_background Frame("gui/pref_tab_hover.png", 24, 14, 24, 14)
    hover_sound gui.sfx_hover
    activate_sound gui.sfx_confirm

style reader_return is button:
    padding (30, 14)
    background Frame("gui/history_card.png", 24, 24)
    hover_background Frame("gui/menu_btn_hover.png", 24, 18)

style reader_return_text is gui_button_text:
    size 25
    font gui.bold_text_font
    color "#FFE5B6"
    hover_color "#FFFFFF"

screen reader_anchor_ask(route, row):
    modal True
    zorder 250
    key "game_menu" action Hide("reader_anchor_ask")
    key "K_AC_BACK" action Hide("reader_anchor_ask")
    add Solid("#06152DD8")
    frame:
        align (0.5, 0.5)
        xsize 1090
        background Frame("gui/frame.png", 46, 46, 46, 46)
        padding (70, 50, 70, 52)
        vbox:
            spacing 25
            xfill True
            $ _label = reader_short(row.get("chapter") or READER_ROUTES[route], 24)
            text "从章节开头继续" font gui.name_text_font size 42 color "#FCEABC" xalign 0.5
            text _label size 31 font gui.bold_text_font color "#CCEAFF" xalign 0.5 substitute False
            if row.get("variables", {}).get("credited"):
                text "这份旧档已结算本章好感。重读时可以重新选择，好感保留原值，不重复增加。" size 28 color "#FFF6E8" line_spacing 9
            else:
                text "保留进入本章时的路线和好感。本章内的选择需要重新进行，其他路线和连载不变。" size 28 color "#FFF6E8" line_spacing 9
            text "切换前会保留当前记录。" size 25 color "#C5DDF5"
            hbox:
                xalign 0.5
                spacing 36
                textbutton "取消" action Hide("reader_anchor_ask") default_focus True style "prefs_flat_tab" xsize 352 ysize 106
                button:
                    id "reader_restore_action"
                    style "ota_watch_btn"
                    xsize 442
                    ysize 106
                    action [Hide("reader_anchor_ask"), Function(reader_open_anchor, route, row)]
                    text "从章首重读" style "ota_watch_btn_text" align (0.5, 0.5)
