## ============================================================================
## 《汐见风铃与盛夏微光》 — 1920×1080 主题视觉配色、字体与布局参数
## 主调：晴海天蓝 #58A6E8 / 暖阳奶油白 #FFF8EE / 淡樱霞粉 #F29AB8
##       深海琉璃靛 #1A2B4C / 香槟日光金 #E9C88B
## ============================================================================

init offset = -2

init python:
    gui.init(1920, 1080)

    def _safe_gui_sfx(path):
        return path if renpy.loadable(path) else None

    gui.sfx_hover = _safe_gui_sfx("audio/sfx/sfx_ui_hover.ogg")
    gui.sfx_click = _safe_gui_sfx("audio/sfx/sfx_ui_click.ogg")
    gui.sfx_confirm = _safe_gui_sfx("audio/sfx/sfx_ui_confirm.ogg")
    gui.sfx_cancel = _safe_gui_sfx("audio/sfx/sfx_ui_cancel.ogg")
    gui.sfx_choice_hover = _safe_gui_sfx("audio/sfx/sfx_ui_choice_hover.ogg")
    gui.sfx_choice_pick = _safe_gui_sfx("audio/sfx/sfx_ui_choice_pick.ogg")
    gui.sfx_save = _safe_gui_sfx("audio/sfx/sfx_ui_save.ogg")
    gui.sfx_load = _safe_gui_sfx("audio/sfx/sfx_ui_load.ogg")
    gui.sfx_tab = _safe_gui_sfx("audio/sfx/sfx_ui_tab.ogg")
    gui.sfx_slider = _safe_gui_sfx("audio/sfx/sfx_ui_slider.ogg")
    gui.sfx_page = _safe_gui_sfx("audio/sfx/sfx_page_turn.ogg")
    gui.sfx_notify = _safe_gui_sfx("audio/sfx/sfx_ui_notify.ogg")

define gui.language = "unicode"
define config.check_conflicting_properties = True

## 核心色彩体系
define gui.accent_color = '#58A6E8'
define gui.idle_color = '#C6DCF4'
define gui.idle_small_color = '#B8D4F0'
define gui.hover_color = '#FCE8BA'
define gui.selected_color = '#FFF8EE'
define gui.insensitive_color = '#7C93B088'
define gui.muted_color = '#243C66'
define gui.hover_muted_color = '#3A5E96'

define gui.text_color = '#FFF8EE'
define gui.interface_text_color = '#EEF6FF'
define gui.sakura_accent = '#F29AB8'
define gui.gold_accent = '#E9C88B'
define gui.deep_indigo = '#1A2B4C'

## 字体配置（完整简体中文 + 日文假名支持）
define gui.text_font = "fonts/NotoSansSC-Regular.ttf"
define gui.name_text_font = "fonts/NotoSerifSC-Bold.ttf"
define gui.interface_text_font = "fonts/NotoSansSC-Regular.ttf"
define gui.title_text_font = "fonts/NotoSerifSC-Bold.ttf"
define gui.bold_text_font = "fonts/NotoSansSC-Bold.ttf"

## 字号体系（1920×1080 手机端护眼放大阅读比例）
define gui.text_size = 36
define gui.name_text_size = 36
define gui.interface_text_size = 30
define gui.label_text_size = 36
define gui.notify_text_size = 28
define gui.title_text_size = 70

## 主菜单与系统界面背景
define gui.main_menu_background = "gui/main_menu_bg.png"
define gui.game_menu_background = "gui/game_menu_bg.png"

## 对话框与无框磨砂名签布局（匹配 1780×326 旧玻璃花房彩窗 textbox_base.png，兼容 1.40x 超大字号）
define gui.textbox_height = 326
define gui.textbox_yalign = 1.0

define gui.name_xpos = 148
define gui.name_ypos = 0
define gui.name_xalign = 0.0
define gui.namebox_width = 480
define gui.namebox_height = 88
define gui.namebox_borders = Borders(0, 0, 0, 0)
define gui.namebox_tile = False

define gui.dialogue_xpos = 178
define gui.dialogue_ypos = 84
define gui.dialogue_width = 1320
define gui.dialogue_text_xalign = 0.0

## 按钮与选项尺寸
define gui.button_width = None
define gui.button_height = None
define gui.button_borders = Borders(8, 6, 8, 6)
define gui.button_tile = False
define gui.button_font = gui.interface_text_font
define gui.button_size = gui.interface_text_size
define gui.button_text_font = gui.interface_text_font
define gui.button_text_size = gui.interface_text_size
define gui.button_text_idle_color = gui.idle_color
define gui.button_text_hover_color = gui.hover_color
define gui.button_text_selected_color = '#FFF8EE'
define gui.button_text_insensitive_color = gui.insensitive_color
define gui.button_text_xalign = 0.0

define gui.radio_button_borders = Borders(24, 6, 12, 6)
define gui.check_button_borders = Borders(24, 6, 12, 6)
define gui.confirm_button_text_xalign = 0.5
define gui.page_button_borders = Borders(16, 8, 16, 8)
define gui.quick_button_borders = Borders(8, 4, 8, 4)
define gui.quick_button_text_size = 24
define gui.quick_button_text_idle_color = '#C6DCF4'
define gui.quick_button_text_selected_color = '#FCE8BA'

## 选项条（1120×110 手机大字羽化璃光丝带票签）
define gui.choice_button_width = 1120
define gui.choice_button_height = 110
define gui.choice_button_tile = False
define gui.choice_button_borders = Borders(90, 16, 90, 16)
define gui.choice_button_text_font = gui.bold_text_font
define gui.choice_button_text_size = 32
define gui.choice_button_text_xalign = 0.5
define gui.choice_button_text_idle_color = '#DCEEFF'
define gui.choice_button_text_hover_color = '#FFF8EE'
define gui.choice_button_text_insensitive_color = '#7C93B088'
define gui.choice_spacing = 24

## 存读档明信片卡片网格（3×2，卡片 440×308）
define gui.file_slot_cols = 3
define gui.file_slot_rows = 2
define gui.slot_button_width = 440
define gui.slot_button_height = 308
define gui.slot_button_borders = Borders(18, 22, 18, 16)
define gui.slot_button_text_size = 25
define gui.slot_button_text_xalign = 0.5
define gui.slot_button_text_idle_color = '#D2E6FA'
define gui.slot_button_text_hover_color = '#FCE8BA'
define gui.slot_spacing = 24

define config.thumbnail_width = 376
define config.thumbnail_height = 182

## 导航与菜单间距（左右安全内距 >= 46px，防全面屏挖孔圆角裁切）
define gui.navigation_xpos = 46
define gui.skip_ypos = 24
define gui.notify_ypos = 72
define gui.navigation_spacing = 12
define gui.pref_spacing = 18
define gui.pref_button_spacing = 10
define gui.page_spacing = 12

## 通用框架与滚动条/滑块（手机粗大易拖滑块，严格不使用无效属性 pad_thumb）
define gui.frame_borders = Borders(42, 42, 42, 42)
define gui.confirm_frame_borders = Borders(54, 48, 54, 48)
define gui.skip_frame_borders = Borders(24, 10, 48, 10)
define gui.notify_frame_borders = Borders(42, 12, 56, 12)
define gui.frame_tile = False

define gui.bar_size = 32
define gui.scrollbar_size = 20
define gui.slider_size = 40
define gui.bar_tile = False
define gui.scrollbar_tile = False
define gui.slider_tile = False
define gui.bar_borders = Borders(8, 8, 8, 8)
define gui.scrollbar_borders = Borders(4, 4, 4, 4)
define gui.slider_borders = Borders(8, 8, 8, 8)
define gui.vbar_borders = Borders(8, 8, 8, 8)
define gui.vscrollbar_borders = Borders(4, 4, 4, 4)
define gui.vslider_borders = Borders(8, 8, 8, 8)
define gui.unscrollable = "hide"

## 历史记录手账卡片尺寸
define config.history_length = 250
define gui.history_height = None
define gui.history_spacing = 14
define gui.history_name_xpos = 24
define gui.history_name_ypos = 0
define gui.history_name_width = 240
define gui.history_name_xalign = 0.0
define gui.history_text_xpos = 278
define gui.history_text_ypos = 2
define gui.history_text_width = 980
define gui.history_text_xalign = 0.0

## NVL 模式预留
define gui.nvl_borders = Borders(48, 36, 48, 36)
define gui.nvl_list_length = 6
define gui.nvl_height = None
define gui.nvl_spacing = 18
define gui.nvl_name_xpos = 440
define gui.nvl_name_ypos = 0
define gui.nvl_name_width = 220
define gui.nvl_name_xalign = 1.0
define gui.nvl_text_xpos = 470
define gui.nvl_text_ypos = 0
define gui.nvl_text_width = 1020
define gui.nvl_text_xalign = 0.0
define gui.nvl_thought_xpos = 360
define gui.nvl_thought_ypos = 0
define gui.nvl_thought_width = 1180
define gui.nvl_thought_xalign = 0.0
define gui.nvl_button_xpos = 470
define gui.nvl_button_xalign = 0.0

## 自定义琉璃星羽光标（通过 pygame.mouse.set_cursor 安全初始化，不使用无效的 config.cursor）
init python:
    import os

    def _shiomi_apply_custom_cursor():
        try:
            if renpy.variant("touch") or getattr(renpy, "android", False):
                return
            import pygame
            if not pygame.get_init() or pygame.display.get_surface() is None:
                return
            cursor_path = os.path.join(config.gamedir, "gui", "cursor", "cursor.png")
            if os.path.exists(cursor_path):
                surf = pygame.image.load(cursor_path).convert_alpha()
                pygame.mouse.set_cursor((4, 4), surf)
        except Exception:
            pass

    if _shiomi_apply_custom_cursor not in config.start_callbacks:
        config.start_callbacks.append(_shiomi_apply_custom_cursor)
    if _shiomi_apply_custom_cursor not in config.after_load_callbacks:
        config.after_load_callbacks.append(_shiomi_apply_custom_cursor)
