## ============================================================================
## 桌面端遗留热补丁加载前守卫（利用 priority=2 + python early 在加载 _hotpatch/* 之前拦截并清理）
## 根治旧版桌面热补丁残留在 game/_hotpatch/ 导致引擎扫描双份脚本报重复对白 ID 的问题。
## ============================================================================

python early:
    import os as _hp_early_os
    import shutil as _hp_early_shutil

    def _shiomi_early_guard_desktop_hotpatch():
        # 仅拦截桌面端；Android 端热补丁位于 ANDROID_PUBLIC/game/，不走 game/_hotpatch/
        if getattr(renpy, "android", False) and _hp_early_os.environ.get("ANDROID_PUBLIC"):
            return

        # 1) 在 Script.load_script() 扫描到 priority=3 的 _hotpatch/* 之前拦截过滤
        _sc = getattr(renpy.game, "script", None)
        if _sc is not None and not getattr(_sc, "_shiomi_hotpatch_filter_wrapped", False):
            _orig_filter = _sc.script_filter

            def _wrapped_script_filter(fn, dir_):
                norm = str(fn or "").replace("\\", "/").lstrip("/")
                if norm == "_hotpatch" or norm.startswith("_hotpatch/"):
                    return False
                return _orig_filter(fn, dir_)

            _sc.script_filter = _wrapped_script_filter
            _sc._shiomi_hotpatch_filter_wrapped = True

        # 2) 同步清理磁盘上遗留的 game/_hotpatch 目录，防止后续启动再被扫描
        try:
            gamedir = getattr(renpy.config, "gamedir", "") or _hp_early_os.path.join(renpy.config.basedir, "game")
            legacy_hp = _hp_early_os.path.join(gamedir, "_hotpatch")
            if _hp_early_os.path.isdir(legacy_hp):
                _hp_early_shutil.rmtree(legacy_hp, ignore_errors=True)
        except Exception:
            pass

    _shiomi_early_guard_desktop_hotpatch()
