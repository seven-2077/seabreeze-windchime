# 仅用于隔离构建。真实运行上一版开场并生成引擎原生的旧档。
init 999 python:
    import os as _old_os
    import json as _old_json
    import time as _old_time
    from pathlib import Path as _OldPath
    import builtins as _old_builtins

    config.developer = False
    config.autosave_on_quit = False
    config.physical_width = 1920
    config.physical_height = 1080
    _old_state = _old_builtins.dict(began=_old_time.monotonic(), started=False, wait=0)
    def _old_tick():
        if renpy.get_screen("main_menu") and not _old_state["started"]:
            _old_state["started"] = True
            renpy.run(Start())
        if not renpy.get_screen("say"):
            return
        if not _old_state["wait"]:
            _old_state["wait"] = _old_time.monotonic() + 1.3
            return
        if _old_time.monotonic() < _old_state["wait"]:
            return
        dest = _OldPath(_old_os.environ["SHIOMI_INSPECT"])
        renpy.take_screenshot()
        save_latest_checkpoint()
        assert renpy.can_load("1-1")
        renpy.copy_save("1-1", "1-2")
        assert not (renpy.slot_json("1-2") or {}).get("reader_build")
        assert renpy.screenshot(str(dest / "legacy-opening.png"))
        report = {"images":["legacy-opening"], "error":"", "save":config.savedir, "version":config.version}
        (dest / "legacy_seed.json").write_text(_old_json.dumps(report, ensure_ascii=False), "utf8")
        renpy.quit()

    config.always_shown_screens.append("legacy_seed_screen")

screen legacy_seed_screen():
    zorder 3000
    timer 0.16 repeat True action Function(_old_tick, _update_screens=False)
