## ============================================================================
## 桌面端遗留热补丁加载前守卫（利用 priority=2 + python early 在加载 _hotpatch/* 之前拦截并清理）
## 根治旧版桌面热补丁残留在 game/_hotpatch/ 导致引擎扫描双份脚本报重复对白 ID 的问题。
## ============================================================================

python early:
    import os as _hp_early_os
    import tempfile as _hp_early_temp

    def _shiomi_quarantine_desktop_patch():
        if getattr(renpy, "android", False):
            return
        # 原件移至引擎搜索路径之外。只读安装目录下仍有下方的加载过滤器兜底。
        try:
            gamedir = getattr(renpy.config, "gamedir", "") or _hp_early_os.path.join(renpy.config.basedir, "game")
            source = _hp_early_os.path.join(gamedir, "_hotpatch")
            if not _hp_early_os.path.isdir(source) or _hp_early_os.path.islink(source):
                return
            root = _hp_early_os.path.join(renpy.config.basedir, "disabled-patches")
            _hp_early_os.makedirs(root, exist_ok=True)
            dest = _hp_early_temp.mkdtemp(prefix="legacy-", dir=root)
            _hp_early_os.rename(source, _hp_early_os.path.join(dest, "_hotpatch"))
        except OSError:
            return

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

        _shiomi_quarantine_desktop_patch()

    _shiomi_early_guard_desktop_hotpatch()
