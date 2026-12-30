## ============================================================================
## 《汐见风铃与盛夏微光》 — 项目元信息与核心引擎配置 (Ren'Py 8.5.3)
## 音频响度与纯日语配音避让参数严格对齐 STYLE_BIBLE.json 与 ENGINE_CONTRACT.md
## ============================================================================

define config.name = _("汐见风铃与盛夏微光")
define config.language = "schinese"
define gui.show_name = True
define config.version = "1.1.0"

define gui.about = _p("""
《汐见风铃与盛夏微光》（汐見風鈴と真夏の微光）

在临海电车穿过夏色坡道、旧玻璃花房的琉璃风铃随潮风轻响的小镇——
倾听风铃映出的心愿微光，以轻松高甜的夏日日常与专一纯爱，共赴只属于两个人的盛夏之约。

文字显示：支持「日文+中译 / 纯简体中文 / 纯日文」三档切换与四档字体大小实时调节
配音规格：纯原创日语配音，角色发声时自动柔和压低背景音乐
自动保存：全程自动记录最新进度检查点，随时无缝续看盛夏故事与追更连载
""")

define build.name = "ShiomiWindchime"

## 音频配置（严格对齐 STYLE_BIBLE.json）
## - BGM 目标 -14 LUFS，运行时增益 -2.85 dB -> 0.72
## - 配音目标 -16 LUFS，运行时增益 -0.92 dB -> 0.90
## - 配音发声时 BGM 压低 -6.94 dB -> emphasize_audio_volume = 0.45
define config.has_sound = True
define config.has_music = True
define config.has_voice = True

define config.default_music_volume = 0.72
define config.default_sfx_volume = 0.80
define config.default_voice_volume = 0.90

define config.emphasize_audio_channels = ['voice']
define config.emphasize_audio_volume = 0.45
define config.emphasize_audio_time = 0.25

## 缺失音频容错：主菜单音乐与逐句日语配音在资产尚未落盘时安全静音不报错，一旦落盘立即自动生效
init 5 python:
    if renpy.loadable("audio/bgm/bgm_title.ogg"):
        config.main_menu_music = "audio/bgm/bgm_title.ogg"

    if hasattr(store, "voice") and callable(store.voice):
        _orig_store_voice = store.voice
        def _safe_shiomi_voice(filename, tag=None, **kwargs):
            if filename:
                try:
                    _finder = getattr(store, "ota_find_voice_file", None)
                    if callable(_finder):
                        _ext_voice = _finder(filename)
                        if _ext_voice is not None:
                            return _orig_store_voice(_ext_voice, tag=tag, **kwargs)
                except Exception:
                    pass
                if renpy.loadable(filename):
                    return _orig_store_voice(filename, tag=tag, **kwargs)
            return None
        store.voice = _safe_shiomi_voice

    ## 可选外挂日语语音包（voice_s1_jp）静态 Lint 契约校验：
    ## 当可选语音包尚未随轻量本体落盘时，校验路径是否符合 audio/voice/{hina|shiori|honoka|rion}/{line_id}.ogg 契约；
    ## 既杜绝 80 条可选包假阳性报错干扰门禁，又对非法目录/扩展名/拼写错误继续严格报错。
    import builtins as _opt_builtins
    import re as _opt_voice_re
    _OPT_VOICE_CONTRACT_RE = _opt_voice_re.compile(r"^audio/voice/(?:hina|shiori|honoka|rion)/[a-z0-9_]+\.ogg$")
    _voice_stmt_rec = renpy.statements.registry.get(("voice",))
    if isinstance(_voice_stmt_rec, _opt_builtins.dict) and callable(_voice_stmt_rec.get("lint")):
        _orig_voice_lint = _voice_stmt_rec["lint"]
        def _shiomi_optional_voice_lint(parsed):
            try:
                fn = renpy.python.py_eval(parsed)
            except Exception:
                return _orig_voice_lint(parsed)
            if isinstance(fn, _opt_builtins.str) and _OPT_VOICE_CONTRACT_RE.fullmatch(fn):
                if hasattr(store, "_voice"):
                    store._voice.seen_in_lint = True
                if renpy.loadable(fn):
                    return _orig_voice_lint(parsed)
                return None
            return _orig_voice_lint(parsed)
        _voice_stmt_rec["lint"] = _shiomi_optional_voice_lint

    def _shiomi_auto_unlock_playing_bgm():
        try:
            playing = renpy.music.get_playing(channel="music")
            if not playing or not hasattr(store, "MUSIC_ROOM_TRACKS"):
                return
            if isinstance(playing, str):
                for tid, _tn, _td, tfile in store.MUSIC_ROOM_TRACKS:
                    if tfile and (playing == tfile or playing.endswith(tfile)):
                        if persistent.unlocked_bgm is None:
                            persistent.unlocked_bgm = set()
                        if tid not in persistent.unlocked_bgm:
                            persistent.unlocked_bgm.add(tid)
                        break
        except Exception:
            pass

    if _shiomi_auto_unlock_playing_bgm not in config.interact_callbacks:
        config.interact_callbacks.append(_shiomi_auto_unlock_playing_bgm)

    def _safe_play_ui_sfx(path):
        if path and renpy.loadable(path):
            renpy.sound.play(path)

    def play_ui_sfx(kind="click"):
        mapping = {
            "hover": "audio/sfx/sfx_ui_hover.ogg",
            "click": "audio/sfx/sfx_ui_click.ogg",
            "confirm": "audio/sfx/sfx_ui_confirm.ogg",
            "cancel": "audio/sfx/sfx_ui_cancel.ogg",
            "choice_hover": "audio/sfx/sfx_ui_choice_hover.ogg",
            "choice_pick": "audio/sfx/sfx_ui_choice_pick.ogg",
            "save": "audio/sfx/sfx_ui_save.ogg",
            "load": "audio/sfx/sfx_ui_load.ogg",
            "tab": "audio/sfx/sfx_ui_tab.ogg",
            "slider": "audio/sfx/sfx_ui_slider.ogg",
            "notify": "audio/sfx/sfx_ui_notify.ogg",
            "page": "audio/sfx/sfx_page_turn.ogg",
            "chime": "audio/sfx/sfx_windchime_soft.ogg",
            "magic": "audio/sfx/sfx_windchime_magic.ogg",
            "door_chime": "audio/sfx/sfx_door_chime.ogg",
        }
        _safe_play_ui_sfx(mapping.get(kind))

## 界面默认转场
define config.enter_transition = Dissolve(0.28)
define config.exit_transition = Dissolve(0.26)
define config.intra_transition = Dissolve(0.22)
define config.after_load_transition = Dissolve(0.38)
define config.end_game_transition = Fade(0.45, 0.25, 0.55, color="#FFF8EE")
define config.end_splash_transition = Dissolve(0.55)

## 窗口图标、存档目录（全版本/OTA 跨版本不可变契约，严禁随版本号修改）与自动检查点配置
define config.window_icon = "gui/window_icon.png"
define config.save_directory = "ShiomiWindchime-1768001"
define config.window = "auto"
define config.window_show_transition = Dissolve(0.22)
define config.window_hide_transition = Dissolve(0.22)

## 全面屏深海过渡底色、手机单手手势与自动保存检查点参数
define config.gl_clear_color = "#000000"
define config.gestures = {
    "w": "rollback",
    "n": "game_menu",
    "s": "hide_windows",
}
define config.has_autosave = True
define config.autosave_on_choice = True
define config.autosave_on_quit = True
define config.autosave_frequency = 15

## 手机端严格 16:9 等比沉浸适配（永不拉伸变形）+ 自动检查点（槽位 1-1）+ 全引擎纯中文弹窗覆盖
init 5 python:
    import time as _opt_time

    def _shiomi_adjust_view_size(width, height):
        """始终严格保持 16:9 等比缩放（1:1 比例锁定），彻底杜绝 20:9 / 21:9 全面屏横向拉伸人物与 UI。"""
        if width <= 0 or height <= 0:
            return (width, height)
        aspect = float(config.screen_width) / float(config.screen_height)
        if width / float(height) > aspect:
            return (int(round(height * aspect)), height)
        return (width, int(round(width / aspect)))

    config.adjust_view_size = _shiomi_adjust_view_size

    def _shiomi_sync_pillarbox_color():
        style = str(getattr(persistent, "mobile_pillarbox_style", "ocean") or "ocean")
        config.gl_clear_color = "#050810" if style == "cinema" else "#0C1830"
        return None

    if "night_eye_care_overlay" not in config.overlay_screens:
        config.overlay_screens.append("night_eye_care_overlay")

    def apply_mobile_pillarbox_style(style_name):
        """切换全面屏等比沉浸两侧过渡底色（始终保持 16:9 严格等比不拉伸）。返回 None 避免打断菜单交互。"""
        persistent.mobile_pillarbox_style = "cinema" if str(style_name) == "cinema" else "ocean"
        persistent.mobile_fill_screen = False
        _shiomi_sync_pillarbox_color()
        try:
            renpy.save_persistent()
        except Exception:
            pass
        renpy.notify(
            "已切换为「纯黑影院边栏」（16:9 严格等比不拉伸）"
            if persistent.mobile_pillarbox_style == "cinema"
            else "已切换为「深海沉浸边栏」（16:9 严格等比不拉伸）"
        )
        renpy.restart_interaction()
        return None

    def apply_mobile_screen_mode(fill_mode=False):
        """向后兼容旧版调用：彻底废除非等比拉伸，始终保持 16:9 严格等比缩放。"""
        persistent.mobile_fill_screen = False
        _shiomi_sync_pillarbox_color()
        try:
            renpy.save_persistent()
        except Exception:
            pass
        renpy.notify("已锁定「16:9 严格等比沉浸」显示（人物永不拉伸变形）")
        renpy.restart_interaction()
        return None

    def save_latest_checkpoint(extra_info=None):
        """静默将最新推进进度写入固定 1-1 检查点槽位（追更剧集内严格隔离，绝不覆盖本篇 1-1 检查点）。
        ⚠️ 必须返回 None：该函数通过 Function(save_latest_checkpoint) 挂在按钮动作链中，
        若返回 True/False（非 None）会导致 Ren'Py 的 ui.interact() 提前结束并吞掉后续 MainMenu()/ShowMenu() 弹窗！"""
        try:
            if getattr(store, "main_menu", True):
                return None
            if getattr(store, "_in_replay", False):
                return None
            # 追更剧集游玩期间由 persistent.ota_progress / ota_latest_checkpoint 独立承载断点，
            # 严禁覆盖本篇 1-1 槽位或刷新 main_checkpoint_time，防止主菜单「继续」误导回错误进度。
            if getattr(store, "ota_in_episode", False):
                try:
                    renpy.save_persistent()
                except Exception:
                    pass
                return None
            ctx = renpy.context()
            if getattr(ctx, "_main_menu", False):
                return None
            if getattr(renpy.game.log, "current", None) is None:
                return None
            info = str(extra_info or getattr(store, "current_chapter", "") or getattr(store, "current_location", "") or "自动检查点 · 最新进度")
            if _reading.blocked or reader_previewing() or (_reading.restoring_main and extra_info is not None):
                return None
            if _reading.db:
                reader_track_main(info=info)
            else:
                renpy.save("1-1", extra_info=info)
                persistent.main_checkpoint_time = _opt_time.time()
                persistent.main_checkpoint_label = info
        except Exception as exc:
            renpy.log("未能保存快捷进度 " + repr(exc))
            renpy.notify("本次保存没有完成，上一次进度仍然保留。")
        return None

    ## 100% 纯中文覆盖引擎内置确认提示与升级用户的语言偏好，杜绝英文弹窗蹦出
    if getattr(_preferences, "language", None) != "schinese":
        _preferences.language = "schinese"

    layout.ARE_YOU_SURE = "确定要执行此操作吗？"
    layout.DELETE_SAVE = "确定要删除这张夏日明信片存档吗？"
    layout.OVERWRITE_SAVE = "确定要覆盖这张夏日明信片存档吗？"
    layout.LOADING = "读取存档将离开当前未保存的进度，确定要读取吗？"
    layout.QUIT = "确定要告别盛夏、退出游戏吗？"
    layout.MAIN_MENU = "确定要返回主菜单吗？未保存的进度将会丢失。"
    layout.END_REPLAY = "确定要结束本次回忆回放吗？"
    layout.SLOW_SKIP = "确定要开始快进剧情吗？"
    layout.FAST_SKIP_SEEN = "确定要快进至下一个选项吗？"
    layout.FAST_SKIP_UNSEEN = "确定要跳过未读内容至下一个选项吗？"

## 默认阅读偏好与手机端贴图缓存/预读调优
## 显式设定 256MB 贴图缓存与 24 句预读，兼顾 40 场景 + 56 立绘流畅切换与内存安全，翻页零顿挫
define config.image_cache_size_mb = 256
define config.predict_statements = 24
default preferences.text_cps = 36
default preferences.afm_time = 12
default preferences.gl_tearing = False

## 打包分类规则
init python:
    build.classify('**~', None)
    build.classify('**.bak', None)
    build.classify('**/.**', None)
    build.classify('**/#**', None)
    build.classify('**/thumbs.db', None)
    build.classify('game/**.png', 'archive')
    build.classify('game/**.jpg', 'archive')
    build.classify('game/**.webp', 'archive')
    build.classify('game/**.ogg', 'archive')
    build.classify('game/**.mp3', 'archive')
    build.classify('game/**.wav', 'archive')
    build.classify('game/**.ttf', 'archive')
    build.classify('game/**.otf', 'archive')
    build.documentation('*.html')
    build.documentation('*.txt')
