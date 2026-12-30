# 仅放入隔离测试副本。用同一套数据、窗口和入口比对原版与现在的画面。
init 998 python:
    import builtins as _art_types
    import os as _art_os
    import time as _art_time
    import json as _art_json
    from pathlib import Path as _ArtPath
    _art_dest = _ArtPath(_art_os.environ["SHIOMI_INSPECT"])
    _art_state = _art_types.dict(index=0, next=0.0, images=[], error="")
    config.developer = False
    config.physical_width = 1920
    config.physical_height = 1080
    config.autosave_on_quit = False

    def _art_over(error=""):
        res = {"version":config.version,"error":error,"save":config.savedir,"images":_art_state["images"]}
        (_art_dest / "legacy_seed.json").write_text(_art_json.dumps(res,ensure_ascii=False), "utf8")
        renpy.quit()

    def _art_take(name):
        assert renpy.screenshot(str(_art_dest / (name+".png")))
        _art_state["images"].append(name)

    def _art_stage():
        data = _art_state
        now = _art_time.monotonic()
        idx = data["index"]
        if idx == 0 and not renpy.get_screen("main_menu"):
            return
        if idx == 8 and not renpy.get_screen("say"):
            return
        if not data["next"]:
            data["next"] = now + (3.6 if idx in (0,4) else 1.3)
            return
        if now < data["next"]:
            return
        data["next"] = 0
        data["index"] += 1
        if idx == 0:
            _art_take("home")
            with renpy.file("qa/manifest.json") as file:
                catalog = _art_json.loads(file.read().decode("utf8"))
            if not hasattr(store, "reader_home"):
                store.ota_state["manifest"] = catalog
            data["episode"] = catalog["episodes"][0]
            data["next_id"] = catalog["episodes"][1]["id"]
            renpy.show_screen("load", _tag="reference")
        elif idx == 1:
            _art_take("load")
            renpy.show_screen("preferences", _tag="reference")
        elif idx == 2:
            _art_take("settings")
            renpy.show_screen("prefs_maintenance_modal")
        elif idx == 3:
            _art_take("backup")
            renpy.hide_screen("prefs_maintenance_modal")
            renpy.show_screen("ota_theater", _tag="reference")
        elif idx == 4:
            _art_take("theater")
            store.ui_ota_tab = "system"
        elif idx == 5:
            _art_take("update")
            ep = data["episode"]
            renpy.hide_screen("reference")
            renpy.show_screen("ota_recap_card",title=ep["title"],recap_lines=ep.get("recap_lines"))
        elif idx == 6:
            _art_take("recap")
            renpy.hide_screen("ota_recap_card")
            ep = data["episode"]
            if hasattr(store, "reader_home"):
                # 模拟刚看完第一集。早期程序按清单取下一集，新版从已读记录推导。
                _reading.db.commit(episodes={ep["id"]:{"id":ep["id"], "completed":True}})
                assert reader_home(True).get("id") == data["next_id"]
            renpy.show_screen("ota_episode_endcard",info=dict(ep,ep_id=ep["id"]))
        elif idx == 7:
            _art_take("end")
            renpy.hide_screen("ota_episode_endcard")
            renpy.run(Start())
        elif idx == 8:
            _art_take("dialogue")
            _art_over()
        renpy.restart_interaction()

    def _art_tick():
        import traceback
        try:
            _art_stage()
        except (AssertionError, ValueError, KeyError, TypeError, OSError, IndexError, AttributeError, NameError):
            _art_over(traceback.format_exc())

    config.always_shown_screens.append("qa_art_probe")

screen qa_art_probe():
    zorder 3000
    timer 0.15 repeat True action Function(_art_tick, _update_screens=False)
