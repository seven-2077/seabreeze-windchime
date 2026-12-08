## ============================================================================
## 《汐见风铃与盛夏微光》 — 项目元信息与核心引擎配置 (Ren'Py 8.5.3)
## 音频响度与纯日语配音避让参数严格对齐 STYLE_BIBLE.json 与 ENGINE_CONTRACT.md
## ============================================================================

define config.name = _("汐见风铃与盛夏微光")
define gui.show_name = True
define config.version = "1.0.1"

define gui.about = _p("""
《汐见风铃与盛夏微光》（潮見風鈴と真夏の微光 / Shiomi Windchime & Midsummer Shimmer）

在临海电车穿过夏色坡道、旧玻璃花房的琉璃风铃随潮风轻响的小镇——
倾听风铃映出的心愿微光，以轻松高甜的夏日日常与专一纯爱，共赴只属于两个人的盛夏之约。

文字显示：支持「日文+中文双语 / 纯中文 / 纯日文」三档实时切换
配音规格：纯原创日语配音（48kHz / -16 LUFS，发声时自动柔压 BGM）
引擎：Ren'Py 8.5.3（进阶光影演出与手工主题 UI 旗舰版）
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
            if filename and renpy.loadable(filename):
                return _orig_store_voice(filename, tag=tag, **kwargs)
            return None
        store.voice = _safe_shiomi_voice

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

## 窗口图标与存档目录
define config.window_icon = "gui/window_icon.png"
define config.save_directory = "ShiomiWindchime-1768001"
define config.window = "auto"
define config.window_show_transition = Dissolve(0.22)
define config.window_hide_transition = Dissolve(0.22)

## 默认阅读偏好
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
