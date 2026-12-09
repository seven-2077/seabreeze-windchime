## ============================================================================
## 《汐见风铃与盛夏微光》 — v1.0.3 手机端全面屏大字纯中文旗舰界面 (1920×1080)
## 特性：
##   1. 全面屏安全内距（左右 >= 44px、上下 >= 18px），告别挖孔/圆角裁切
##   2. 100% 纯中文界面，零英文按钮/标题/弹窗
##   3. 默认 1.15 倍护眼大字 + 4 档字体大小实时调节（0.95/1.10/1.25/1.40）严格防超框
##   4. 手机横屏大拇指操作优化：7 键宽敞快捷栏 + 3 大页签设置页 + 340px 大字侧栏
##   5. 强可视化 4 步进度在线更新 + 软件本体一键更新卡片 + 1-1 自动检查点锁定保护
## 严守 Ren'Py 8.5.3 规范：零无效属性、零 screen 内 def、零 pad_thumb
## ============================================================================

init offset = -1

## ---------------------------------------------------------------------------
## 基础通用样式
## ---------------------------------------------------------------------------

style default:
    properties gui.text_properties()
    language gui.language

style input:
    properties gui.text_properties("input", accent=True)
    adjust_spacing False

style hyperlink_text:
    properties gui.text_properties("hyperlink", accent=True)
    hover_underline True

style gui_text:
    properties gui.text_properties("interface")

style button:
    properties gui.button_properties("button")
    hover_sound gui.sfx_hover
    activate_sound gui.sfx_click

style image_button:
    background None
    hover_sound gui.sfx_hover
    activate_sound gui.sfx_click

style button_text is gui_text:
    properties gui.text_properties("button")
    yalign 0.5

style label_text is gui_text:
    properties gui.text_properties("label", accent=True)

style prompt_text is gui_text:
    properties gui.text_properties("prompt")

style bar:
    ysize gui.bar_size
    left_bar Frame("gui/ota_progress_fill.png", 16, 8, 16, 8)
    right_bar Frame("gui/ota_progress_empty.png", 16, 8, 16, 8)

style vbar:
    xsize gui.bar_size
    top_bar Frame("gui/slider/vertical_idle_bar.png", gui.vbar_borders, tile=gui.bar_tile)
    bottom_bar Frame("gui/slider/vertical_idle_bar.png", gui.vbar_borders, tile=gui.bar_tile)

style scrollbar:
    ysize gui.scrollbar_size
    base_bar Frame("gui/scrollbar/horizontal_idle_bar.png", gui.scrollbar_borders, tile=gui.scrollbar_tile)
    thumb Frame("gui/scrollbar/horizontal_idle_thumb.png", gui.scrollbar_borders, tile=gui.scrollbar_tile)
    hover_thumb Frame("gui/scrollbar/horizontal_hover_thumb.png", gui.scrollbar_borders, tile=gui.scrollbar_tile)

style vscrollbar:
    xsize gui.scrollbar_size
    base_bar Frame("gui/scrollbar/vertical_idle_bar.png", gui.vscrollbar_borders, tile=gui.scrollbar_tile)
    thumb Frame("gui/scrollbar/vertical_idle_thumb.png", gui.vscrollbar_borders, tile=gui.scrollbar_tile)
    hover_thumb Frame("gui/scrollbar/vertical_hover_thumb.png", gui.vscrollbar_borders, tile=gui.scrollbar_tile)

style slider:
    ysize gui.slider_size
    base_bar Frame("gui/slider/horizontal_idle_bar.png", gui.slider_borders, tile=gui.slider_tile)
    hover_base_bar Frame("gui/slider/horizontal_hover_bar.png", gui.slider_borders, tile=gui.slider_tile)
    thumb "gui/slider/horizontal_idle_thumb.png"
    hover_thumb "gui/slider/horizontal_hover_thumb.png"

style vslider:
    xsize gui.slider_size
    base_bar Frame("gui/slider/vertical_idle_bar.png", gui.vslider_borders, tile=gui.slider_tile)
    hover_base_bar Frame("gui/slider/vertical_hover_bar.png", gui.vslider_borders, tile=gui.slider_tile)
    thumb "gui/slider/vertical_idle_thumb.png"
    hover_thumb "gui/slider/vertical_hover_thumb.png"

style frame:
    padding gui.frame_borders.padding
    background Frame("gui/frame.png", gui.frame_borders, tile=gui.frame_tile)

## ---------------------------------------------------------------------------
## 1. 核心双语对话框界面 (say) — 4 档可调字体严格防超框 + 无框名签 + 宽敞快捷栏
## ---------------------------------------------------------------------------

screen say(who, what):
    style_prefix "say"

    ## 左上角纯中文电影日历水签（留足挖孔屏安全边距 xpos 44）
    if show_hud_ribbon:
        fixed at location_ribbon_anim:
            xpos 44
            ypos 22
            xsize 540
            ysize 100
            add "gui/hud_location_mist.png"
            hbox:
                xpos 34
                ypos 12
                spacing 12
                text "[current_date_num]":
                    font gui.title_text_font
                    size 40
                    color "#FCEABC"
                    outlines [(2, "#0C1830CC", 0, 2)]
                text "/":
                    font gui.interface_text_font
                    size 34
                    color "#E9C88BCC"
                    yoffset 4
                add "gui/hud_sun_wave.png":
                    yoffset 10
                vbox:
                    yoffset 4
                    spacing 2
                    text "[current_location]" size 25 color "#FFF8EE" font gui.bold_text_font outlines [(2, "#0C1830CC", 0, 2)] xmaximum 350
                    text "[current_date]" size 19 color "#FCEABCE6" outlines [(1, "#0C1830CC", 0, 1)] xmaximum 350

    ## 底部核心对话框容器（1780×326 旧玻璃花房彩窗，兼容至 1.40x 超大字号绝不超框）
    window:
        id "window"
        xalign 0.5
        yalign 1.0
        yoffset -18
        xsize 1780
        ysize 326
        background "gui/textbox/textbox_base.png"

        ## 角落动态呼吸棱镜星芒装饰
        add Transform("gui/textbox/prism_sparkle.png", zoom=0.64) at prism_twinkle:
            xpos 1716
            ypos 272
        add Transform("gui/textbox/prism_sparkle.png", zoom=0.56) at prism_twinkle_slow:
            xpos 872
            ypos 28

        ## 无边框渐变角色名签 + 边缘四向羽化磨砂光带 + 悬浮角色无框微标
        if who is not None:
            $ _name_img = get_speaker_name_image(who, persistent.text_mode)
            $ _name_txt = get_speaker_display_name(who, persistent.text_mode)
            window:
                id "namebox"
                style "namebox"
                xpos 86
                ypos -38
                xsize 540
                ysize 88
                background "gui/textbox/name_frost_ribbon.png"

                add get_speaker_badge(who):
                    xpos 48
                    ypos 18

                if _name_img:
                    add _name_img:
                        xpos 98
                        ypos 10
                else:
                    text _name_txt id "who":
                        xpos 104
                        yalign 0.44
                        xmaximum 410
                        outlines [(3, "#0E1C38F0", 0, 0), (2, "#0A1428CC", 0, 3)]

        ## 严格防超框对话安全文字区（显式 get_say_text_metrics() 动态字号 + 适配行距，兼容 1.40 超大档绝不裁切）
        $ _ja_line, _zh_line = split_bilingual(what)
        $ _bi_ja_sz, _bi_zh_sz, _mono_sz, _bi_gap, _bi_ls, _mono_ls = get_say_text_metrics()

        fixed:
            xpos 186
            ypos 50
            xsize 1320
            ysize 256

            if persistent.text_mode == "bilingual" and _ja_line != _zh_line:
                vbox:
                    xsize 1320
                    yfit True
                    ymaximum 256
                    spacing _bi_gap
                    text _ja_line id "what":
                        font gui.text_font
                        size _bi_ja_sz
                        color "#FFFDF8"
                        xmaximum 1320
                        line_spacing _bi_ls
                        outlines [(2, "#0B162CD8", 0, 2)]
                    text _zh_line:
                        font gui.text_font
                        size _bi_zh_sz
                        color "#D2E8FF"
                        xmaximum 1320
                        line_spacing max(2, _bi_ls - 1)
                        outlines [(2, "#0B162CCC", 0, 2)]
            elif persistent.text_mode == "ja":
                text _ja_line id "what":
                    font gui.text_font
                    size _mono_sz
                    color "#FFFDF8"
                    xmaximum 1320
                    ymaximum 256
                    line_spacing _mono_ls
                    outlines [(2, "#0B162CD8", 0, 2)]
            else:
                text _zh_line id "what":
                    font gui.text_font
                    size _mono_sz
                    color "#FFF8EE"
                    xmaximum 1320
                    ymaximum 256
                    line_spacing _mono_ls
                    outlines [(2, "#0B162CD8", 0, 2)]

        ## 右上檐宽敞大触控快捷工具列（7 个高频大按钮，手机一按即中）
        use quick_menu

        ## 悬垂于对话框右上金环的立体琉璃风铃挂件（ATL 自然海风轻摆）
        add "gui/textbox/windchime_pendant.png" at windchime_sway:
            xpos 1696
            ypos 26

    if not renpy.variant("small"):
        add SideImage() xalign 0.0 yalign 1.0

init python:
    config.character_id_prefixes.append('namebox')

style window is default
style say_label is default
style say_dialogue is default
style say_thought is say_dialogue
style namebox is default
style namebox_label is say_label

style window:
    xalign 0.5
    xfill False
    yalign gui.textbox_yalign
    ysize gui.textbox_height
    background None

style namebox:
    xsize gui.namebox_width
    ysize gui.namebox_height
    background None
    padding (0, 0, 0, 0)

style say_label:
    properties gui.text_properties("name", accent=True)
    font gui.name_text_font
    size gui.name_text_size
    xalign gui.name_xalign
    yalign 0.5

style say_dialogue:
    properties gui.text_properties("dialogue")
    font gui.text_font
    size 34
    color gui.text_color
    adjust_spacing False

## ---------------------------------------------------------------------------
## 2. 快捷功能栏 (quick_menu) — 手机横屏大拇指宽敞 7 键栏（每键 106×68，24px 大字）
## ---------------------------------------------------------------------------

screen quick_menu():
    zorder 100

    if quick_menu:
        frame:
            xpos 756
            ypos -68
            xsize 880
            ysize 78
            background "gui/quick_mist_band.png"
            padding (32, 4, 32, 4)

            hbox:
                xalign 0.5
                yalign 0.5
                spacing 10

                button:
                    style "quick_icon_button"
                    idle_foreground Transform("gui/icons/quick_history_idle.png", zoom=0.50, xalign=0.5, ypos=4)
                    hover_foreground Transform("gui/icons/quick_history_hover.png", zoom=0.50, xalign=0.5, ypos=4)
                    selected_foreground Transform("gui/icons/quick_history_hover.png", zoom=0.50, xalign=0.5, ypos=4)
                    action [Function(save_latest_checkpoint), ShowMenu('history')]
                    text _("历史") style "quick_icon_label"

                button:
                    style "quick_icon_button"
                    idle_foreground Transform("gui/icons/quick_skip_idle.png", zoom=0.50, xalign=0.5, ypos=4)
                    hover_foreground Transform("gui/icons/quick_skip_hover.png", zoom=0.50, xalign=0.5, ypos=4)
                    selected_foreground Transform("gui/icons/quick_skip_hover.png", zoom=0.50, xalign=0.5, ypos=4)
                    action Skip() alternate Skip(fast=True, confirm=True)
                    text _("快进") style "quick_icon_label"

                button:
                    style "quick_icon_button"
                    idle_foreground Transform("gui/icons/quick_auto_idle.png", zoom=0.50, xalign=0.5, ypos=4)
                    hover_foreground Transform("gui/icons/quick_auto_hover.png", zoom=0.50, xalign=0.5, ypos=4)
                    selected_foreground Transform("gui/icons/quick_auto_hover.png", zoom=0.50, xalign=0.5, ypos=4)
                    action Preference("auto-forward", "toggle")
                    text _("自动") style "quick_icon_label"

                button:
                    style "quick_icon_button"
                    activate_sound gui.sfx_save
                    idle_foreground Transform("gui/icons/quick_qsave_idle.png", zoom=0.50, xalign=0.5, ypos=4)
                    hover_foreground Transform("gui/icons/quick_qsave_hover.png", zoom=0.50, xalign=0.5, ypos=4)
                    action [Function(save_latest_checkpoint), QuickSave()]
                    text _("快存") style "quick_icon_label"

                button:
                    style "quick_icon_button"
                    idle_foreground Transform("gui/icons/quick_save_idle.png", zoom=0.50, xalign=0.5, ypos=4)
                    hover_foreground Transform("gui/icons/quick_save_hover.png", zoom=0.50, xalign=0.5, ypos=4)
                    action [Function(save_latest_checkpoint), ShowMenu('save')]
                    text _("存档") style "quick_icon_label"

                button:
                    style "quick_icon_button"
                    activate_sound gui.sfx_cancel
                    idle_foreground Transform("gui/icons/quick_hide_idle.png", zoom=0.50, xalign=0.5, ypos=4)
                    hover_foreground Transform("gui/icons/quick_hide_hover.png", zoom=0.50, xalign=0.5, ypos=4)
                    action HideInterface()
                    text _("隐藏") style "quick_icon_label"

                button:
                    style "quick_icon_button"
                    idle_foreground Transform("gui/icons/quick_prefs_idle.png", zoom=0.50, xalign=0.5, ypos=4)
                    hover_foreground Transform("gui/icons/quick_prefs_hover.png", zoom=0.50, xalign=0.5, ypos=4)
                    action [Function(save_latest_checkpoint), ShowMenu('preferences')]
                    text _("设置") style "quick_icon_label"

default quick_menu = True

style quick_icon_button is button:
    xsize 106
    ysize 68
    background None
    hover_background Solid("#E9C88B2A")
    selected_background Solid("#F29AB838")
    padding (4, 2, 4, 2)

style quick_icon_label:
    font gui.bold_text_font
    size 24
    xalign 0.5
    yalign 1.0
    yoffset -2
    color "#D8ECFF"
    hover_color "#FCEABC"
    selected_color "#FFF8EE"
    outlines [(2, "#0C1830D8", 0, 1)]

## ---------------------------------------------------------------------------
## 3. 好感度「夏日风铃短册霞光缎带」提示 (affection_toast)
## ---------------------------------------------------------------------------

screen affection_toast():
    zorder 150
    modal False

    timer 3.55 action Hide("affection_toast")

    frame at affection_toast_anim:
        xalign 1.0
        xoffset -44
        ypos 24
        xsize 600
        ysize 128
        background "gui/affection_toast.png"
        padding (124, 20, 46, 20)

        vbox:
            yalign 0.5
            spacing 8
            text "[_toast_title]" size 28 font gui.name_text_font color "#FFF8EE" kerning 1 xmaximum 426 outlines [(2, "#0E1C38D8", 0, 2)]
            text "[_toast_sub]" size 20 font gui.interface_text_font color "#FCEABC" xmaximum 426 outlines [(1, "#0E1C38CC", 0, 1)]

## ---------------------------------------------------------------------------
## 4. 双语选项界面 (choice) — 手机大字 1120×110 羽化璃光丝带票签（支持字体缩放）
## ---------------------------------------------------------------------------

screen choice(items):
    style_prefix "choice"

    $ _ch_ja_sz = fs(26, 22, 36)
    $ _ch_zh_sz = fs(21, 18, 30)
    $ _ch_mono_sz = fs(30, 24, 40)
    $ _ch_ls = 5 if float(persistent.font_scale or 1.15) < 1.30 else 3

    vbox:
        xalign 0.5
        yalign 0.42
        spacing 22

        for i in items:
            $ _cja, _czh = split_bilingual(i.caption)
            button at choice_ticket_hover:
                style "choice_button"
                action [Function(save_latest_checkpoint), i.action]

                if persistent.text_mode == "bilingual" and _cja != _czh:
                    vbox:
                        xalign 0.5
                        yalign 0.5
                        yfit True
                        spacing 4
                        text _cja:
                            font gui.bold_text_font
                            size _ch_ja_sz
                            xalign 0.5
                            xmaximum 920
                            line_spacing _ch_ls
                            color "#FFFDF8"
                            outlines [(2, "#0E1C38D8", 0, 2)]
                        text _czh:
                            font gui.interface_text_font
                            size _ch_zh_sz
                            xalign 0.5
                            xmaximum 920
                            line_spacing max(2, _ch_ls - 1)
                            color "#FCEABC"
                            outlines [(1, "#0E1C38CC", 0, 1)]
                else:
                    $ _clbl = _cja if persistent.text_mode == "ja" else _czh
                    text _clbl:
                        style "choice_button_text"
                        size _ch_mono_sz
                        line_spacing _ch_ls
                        xmaximum 920

style choice_vbox is vbox
style choice_button is button
style choice_button_text is button_text

style choice_button:
    xsize 1120
    yminimum 110
    background Frame("gui/choice_idle.png", 90, 18, 90, 18)
    idle_background Frame("gui/choice_idle.png", 90, 18, 90, 18)
    hover_background Frame("gui/choice_hover.png", 90, 18, 90, 18)
    selected_background Frame("gui/choice_hover.png", 90, 18, 90, 18)
    hover_sound gui.sfx_choice_hover
    activate_sound gui.sfx_choice_pick
    padding (90, 16, 90, 16)

style choice_button_text:
    font gui.choice_button_text_font
    size 32
    xalign 0.5
    yalign 0.5
    idle_color "#DCEEFF"
    hover_color "#FFF8EE"
    outlines [(2, "#10203ACC", 0, 2)]

## ---------------------------------------------------------------------------
## 5. 纯中文「多材质夏日记忆拼贴风」主界面 (main_menu) — 醒目「追更更新」卡片
## ---------------------------------------------------------------------------

screen main_menu():
    tag menu

    on "show" action [Function(ota_hotpatch_mark_verified), Function(ota_maybe_auto_check)]
    timer 0.45 repeat True action Function(ota_poll_ui_tick)

    ## 电影级 Ken Burns 24 秒微呼吸推拉镜头
    add "bg title_seabreeze" at main_menu_ken_burns

    if persistent.fx_particles:
        add "shinkai_bokeh_field"
        add "summer_petals_drift"

    ## 左上黄金晴空区：纯中文+日文剧场版大片名 + 立体小风铃 + 「夏・汐見」红印章
    add "gui/title_logo.png" at title_logo_enter:
        xpos 54
        ypos 40

    ## 1号主角：开启盛夏（纯中文）
    imagebutton at collage_start_anim:
        xpos 291
        ypos 435
        idle "gui/menu_collage/btn_start_idle.png"
        hover "gui/menu_collage/btn_start_hover.png"
        hover_sound gui.sfx_hover
        activate_sound gui.sfx_confirm
        action Start()

    ## 2号实物：续写夏风（智能直达最新自动检查点 1-1 或追更断点！）
    $ _cont_action = get_main_menu_continue_action()
    imagebutton at collage_item_anim(tilt=-3.2, delay=0.22):
        xpos 232
        ypos 560
        idle "gui/menu_collage/btn_continue_idle.png"
        hover "gui/menu_collage/btn_continue_hover.png"
        insensitive Transform("gui/menu_collage/btn_continue_idle.png", alpha=0.52)
        hover_sound gui.sfx_hover
        activate_sound gui.sfx_load
        action _cont_action

    ## 3号实物：拾光记忆 · 明信片读档
    imagebutton at collage_item_anim(tilt=2.8, delay=0.30):
        xpos 282
        ypos 700
        idle "gui/menu_collage/btn_load_idle.png"
        hover "gui/menu_collage/btn_load_hover.png"
        hover_sound gui.sfx_hover
        activate_sound gui.sfx_click
        action ShowMenu("load")

    ## 4号实物：夏日画册 · 珍藏画册
    imagebutton at collage_item_anim(tilt=-2.4, delay=0.38):
        xpos 159
        ypos 848
        idle "gui/menu_collage/btn_gallery_idle.png"
        hover "gui/menu_collage/btn_gallery_hover.png"
        hover_sound gui.sfx_hover
        activate_sound gui.sfx_click
        action ShowMenu("gallery")

    ## 5号实物：风铃音盒 · 夏日曲库
    imagebutton at collage_item_anim(tilt=2.2, delay=0.44):
        xpos 346
        ypos 886
        idle "gui/menu_collage/btn_music_idle.png"
        hover "gui/menu_collage/btn_music_hover.png"
        hover_sound gui.sfx_hover
        activate_sound gui.sfx_click
        action ShowMenu("music_room")

    ## 右下醒目大按钮 1：追更更新（纯中文拼贴卡片，一按直达可视化更新与本体升级！）
    $ _ota_badge = ota_update_badge_count()
    button at epilogue_card_anim:
        xalign 1.0
        xoffset -44
        yalign 1.0
        yoffset -204
        xsize 420
        ysize 104
        background "gui/menu_collage/btn_ota_idle.png"
        idle_background "gui/menu_collage/btn_ota_idle.png"
        hover_background "gui/menu_collage/btn_ota_hover.png"
        padding (104, 14, 22, 14)
        hover_sound gui.sfx_hover
        activate_sound gui.sfx_confirm
        action ShowMenu("ota_theater")

        fixed:
            xfill True
            yfill True
            vbox:
                yalign 0.5
                spacing 4
                text _("追更更新") font gui.name_text_font size 32 color "#FCEABC" outlines [(2, "#0C1830CC", 0, 2)]
                text (_("发现 [_ota_badge] 项新内容 · 点击同步") if _ota_badge > 0 else _("连载剧场 · 在线升级")) font gui.bold_text_font size 19 color ("#FFC6DA" if _ota_badge > 0 else "#D6EAFF")

            if _ota_badge > 0:
                frame:
                    xalign 1.0
                    yalign 0.0
                    yoffset -2
                    background Solid("#DC4A78EE")
                    padding (12, 3, 12, 3)
                    text _("新集") font gui.bold_text_font size 19 color "#FFFFFF"

    ## 右下醒目大按钮 2：终章彩蛋 · 盛夏微光（100% 纯中文）
    $ _ep_unlocked = all_routes_cleared()
    button at epilogue_card_anim:
        xalign 1.0
        xoffset -44
        yalign 1.0
        yoffset -100
        xsize 420
        ysize 92
        background ("gui/menu_collage/true_epilogue_idle.png" if _ep_unlocked else "gui/menu_collage/true_epilogue_locked.png")
        idle_background ("gui/menu_collage/true_epilogue_idle.png" if _ep_unlocked else "gui/menu_collage/true_epilogue_locked.png")
        hover_background ("gui/menu_collage/true_epilogue_hover.png" if _ep_unlocked else "gui/menu_collage/true_epilogue_idle.png")
        padding (90, 12, 22, 12)
        hover_sound gui.sfx_hover
        activate_sound (gui.sfx_confirm if _ep_unlocked else gui.sfx_click)
        action ([Function(play_ui_sfx, "magic"), Start("enter_true_epilogue")] if _ep_unlocked else Notify(_("全通日向阳菜、白露栞、浅羽穗花、星野凛音四线后解锁终章彩蛋「盛夏微光」")))
        vbox:
            yalign 0.5
            spacing 4
            text _("终章彩蛋 · 盛夏微光") font gui.name_text_font size 25 color ("#FCEABC" if _ep_unlocked else "#C4DDF6") outlines [(2, "#0C1830CC", 0, 1)]
            text (_("点击进入终章真结局") if _ep_unlocked else _("全通四位女主后点亮解锁")) font gui.interface_text_font size 18 color ("#FFC6DA" if _ep_unlocked else "#A8C6E4")

    ## 右下大字底栏：系统设置 / 关于汐见 / 告别盛夏（留足安全边距）
    frame:
        xalign 1.0
        xoffset -40
        yalign 1.0
        yoffset -20
        xsize 560
        ysize 68
        background "gui/menu_collage/footer_mist.png"
        padding (28, 4, 24, 4)
        hbox:
            xalign 0.5
            yalign 0.5
            spacing 24
            textbutton _("◆ 系统设置"):
                style "footer_star_btn"
                action ShowMenu("preferences")
            textbutton _("◆ 关于汐见"):
                style "footer_star_btn"
                action ShowMenu("about")
            textbutton _("◆ 告别盛夏"):
                style "footer_star_btn"
                activate_sound gui.sfx_cancel
                action Quit(confirm=not main_menu)

style footer_star_btn is button:
    background None
    padding (12, 10, 12, 10)

style footer_star_btn_text:
    font gui.bold_text_font
    size 26
    idle_color "#EEF6FF"
    hover_color "#FCEABC"
    outlines [(2, "#0C1830CC", 0, 2)]

## ---------------------------------------------------------------------------
## 6. 游戏内菜单共用外框与 340px 宽大纯中文左侧导航 (game_menu / navigation)
## ---------------------------------------------------------------------------

screen navigation():
    vbox:
        style_prefix "navigation"
        xpos gui.navigation_xpos
        ypos 128
        spacing 12

        if main_menu:
            textbutton _("开启盛夏") action Start()
        else:
            textbutton _("阅读历史") action ShowMenu("history")
            textbutton _("保存进度") action ShowMenu("save")

        textbutton _("读取进度") action ShowMenu("load")
        textbutton _("夏日画册") action ShowMenu("gallery")
        textbutton _("风铃音盒") action ShowMenu("music_room")
        textbutton _("追更更新") action ShowMenu("ota_theater")
        textbutton _("系统设置") action ShowMenu("preferences")

        if _in_replay:
            textbutton _("结束回放") action EndReplay(confirm=True)
        elif not main_menu:
            textbutton _("返回主菜单") action [Function(save_latest_checkpoint), MainMenu(confirm=True)]
        else:
            textbutton _("关于汐见") action ShowMenu("about")
            textbutton _("操作帮助") action ShowMenu("help")

style navigation_button is gui_button
style navigation_button_text is gui_button_text

style navigation_button:
    xsize 340
    ysize 68
    background Frame("gui/menu_btn_idle.png", 26, 12, 32, 12)
    idle_background Frame("gui/menu_btn_idle.png", 26, 12, 32, 12)
    hover_background Frame("gui/menu_btn_hover.png", 26, 12, 32, 12)
    selected_background Frame("gui/menu_btn_hover.png", 26, 12, 32, 12)
    hover_sound gui.sfx_hover
    activate_sound gui.sfx_tab
    padding (32, 10, 28, 10)

style navigation_button_text:
    font gui.bold_text_font
    size 30
    idle_color "#CFE4FA"
    hover_color "#FFF8EE"
    selected_color "#FCE8BA"
    yalign 0.5

screen game_menu(title, scroll=None, yinitial=0.0, spacing=0):
    style_prefix "game_menu"

    add gui.game_menu_background
    add "gui/overlay/game_menu.png"
    if persistent.fx_particles:
        add "glass_shimmer_dust"

    frame:
        style "game_menu_outer_frame"

        hbox:
            frame:
                style "game_menu_navigation_frame"

            frame:
                style "game_menu_content_frame"

                if scroll == "viewport":
                    viewport:
                        yinitial yinitial
                        scrollbars "vertical"
                        mousewheel True
                        draggable True
                        pagekeys True
                        side_yfill True

                        vbox:
                            spacing spacing
                            transclude

                elif scroll == "vpgrid":
                    vpgrid:
                        cols 1
                        yinitial yinitial
                        scrollbars "vertical"
                        mousewheel True
                        draggable True
                        pagekeys True
                        side_yfill True
                        spacing spacing
                        transclude

                else:
                    transclude

    use navigation

    textbutton (_("返回主菜单") if main_menu else _("返回游戏")):
        style "return_button"
        action Return()

    hbox:
        xpos 434
        ypos 40
        spacing 14
        add Transform("gui/textbox/prism_sparkle.png", zoom=0.64) yalign 0.5
        label title yalign 0.5

    if main_menu:
        key "game_menu" action ShowMenu("main_menu")

style game_menu_outer_frame is empty
style game_menu_navigation_frame is empty
style game_menu_content_frame is empty
style game_menu_viewport is gui_viewport
style game_menu_side is gui_side
style game_menu_scrollbar is gui_vscrollbar
style game_menu_label is gui_label
style game_menu_label_text is gui_label_text
style return_button is navigation_button
style return_button_text is navigation_button_text

style game_menu_outer_frame:
    bottom_padding 28
    top_padding 114
    background None

style game_menu_navigation_frame:
    xsize 412
    yfill True

style game_menu_content_frame:
    left_margin 20
    right_margin 44
    top_margin 6
    xfill True
    yfill True

style game_menu_viewport:
    xsize 1436

style game_menu_vscrollbar:
    unscrollable gui.unscrollable

style game_menu_side:
    spacing 14

style game_menu_label_text:
    font gui.title_text_font
    size 46
    color "#FFF8EE"
    outlines [(2, "#142442D0", 0, 2)]

style return_button:
    xpos gui.navigation_xpos
    yalign 1.0
    yoffset -28
    activate_sound gui.sfx_cancel

## ---------------------------------------------------------------------------
## 7. 拍立得明信片存读档界面 (save / load / file_slots)
##    第 1 页第 1 格（槽位 1-1）永久锁定为只读「自动检查点 · 最新进度」
## ---------------------------------------------------------------------------

screen save():
    tag menu
    use file_slots(_("保存进度"), is_save=True)

screen load():
    tag menu
    use file_slots(_("读取进度"), is_save=False)

screen file_slots(title, is_save=False):
    default page_name_value = FilePageNameInputValue(pattern=_("第 {} 页"), auto=_("自动存档"), quick=_("快速存档"))

    use game_menu(title):
        vbox:
            spacing 18
            xfill True

            hbox:
                xalign 0.5
                spacing 12
                textbutton _("上一页") action FilePagePrevious() style "page_button"
                textbutton _("自动") action FilePage("auto") style "page_button"
                textbutton _("快速") action FilePage("quick") style "page_button"
                for page in range(1, 7):
                    textbutton "[page]" action FilePage(page) style "page_button"
                textbutton _("下一页") action FilePageNext() style "page_button"

            grid gui.file_slot_cols gui.file_slot_rows:
                style_prefix "slot"
                xalign 0.5
                spacing gui.slot_spacing

                for i in range(gui.file_slot_cols * gui.file_slot_rows):
                    $ slot = i + 1
                    $ _is_cp_slot = (FileCurrentPage() == "1" and slot == 1)
                    $ _cp_has_save = renpy.can_load("1-1") if _is_cp_slot else False

                    button:
                        activate_sound (gui.sfx_cancel if (_is_cp_slot and is_save) else (gui.sfx_save if is_save else gui.sfx_load))
                        if _is_cp_slot and is_save:
                            action Notify(_("第 1 格为系统自动检查点，自动记录最新进度，无需且不可手动覆盖哦"))
                        elif _is_cp_slot and (not is_save):
                            action (FileLoad(slot) if _cp_has_save else Notify(_("尚未生成自动检查点，进入故事后会自动记录最新进度")))
                        else:
                            action FileAction(slot)

                        fixed:
                            xfill True
                            yfill True

                            vbox:
                                xalign 0.5
                                spacing 6
                                add FileScreenshot(slot) xalign 0.5 ypos 12
                                text FileTime(slot, format=_("{#file_time}%Y/%m/%d  %H:%M"), empty=(_("等待自动记录进度") if _is_cp_slot else _("空白明信片"))) style "slot_time_text" ypos 16
                                text (FileSaveName(slot) if FileSaveName(slot) else (_("自动保存最新推进位置") if _is_cp_slot else "")) style "slot_name_text" ypos 12 xmaximum 390

                            if _is_cp_slot:
                                frame:
                                    xalign 0.5
                                    ypos 6
                                    background Solid("#D99B38EE" if is_save else "#2B68B2EE")
                                    padding (14, 4, 14, 4)
                                    text (_("★ 自动检查点 · 不可覆盖") if is_save else _("★ 自动检查点 · 最新进度")):
                                        font gui.bold_text_font
                                        size 20
                                        color "#FFFDF8"
                                        outlines [(1, "#0C1830CC", 0, 1)]

                        if not _is_cp_slot:
                            key "save_delete" action FileDelete(slot)

style page_button is gui_button
style page_button_text is gui_button_text

style page_button:
    background Frame("gui/pref_tab_idle.png", 16, 10, 16, 10)
    idle_background Frame("gui/pref_tab_idle.png", 16, 10, 16, 10)
    hover_background Frame("gui/pref_tab_hover.png", 16, 10, 16, 10)
    selected_background Frame("gui/pref_tab_selected.png", 16, 10, 16, 10)
    hover_sound gui.sfx_hover
    activate_sound gui.sfx_page
    ysize 62
    padding (22, 8, 22, 8)

style page_button_text:
    font gui.bold_text_font
    size 28
    idle_color "#D2E6FA"
    hover_color "#FFF8EE"
    selected_color "#FCE8BA"

style slot_button is gui_button
style slot_button_text is gui_button_text
style slot_time_text is slot_button_text
style slot_name_text is slot_button_text

style slot_button:
    xsize gui.slot_button_width
    ysize gui.slot_button_height
    background "gui/slot_idle.png"
    idle_background "gui/slot_idle.png"
    hover_background "gui/slot_hover.png"
    padding (18, 18, 18, 14)

style slot_time_text:
    font gui.bold_text_font
    size 24
    xalign 0.5
    color "#EEF6FF"
    hover_color "#FCE8BA"

style slot_name_text:
    font gui.interface_text_font
    size 20
    xalign 0.5
    color "#C0DAF6"

## ---------------------------------------------------------------------------
## 8. 手机端 3 大页签清爽系统设置页 (preferences)
##    页签 1：文字与语言（含 4 档字体大小实时调节 + 大预览框）
##    页签 2：声音与配音（4 条粗大琉璃滑块 + 静音 + 试听）
##    页签 3：画面与更新（全面屏适配 + 特效/水签/日签 + 打开追更更新）
## ---------------------------------------------------------------------------

screen preferences():
    tag menu

    timer 0.08 repeat True action Function(update_preview_pos)

    use game_menu(_("系统设置")):
        vbox:
            spacing 20
            xsize 1432

            ## 顶部 3 大分页标签（纯中文、大字号、大触控区）
            hbox:
                spacing 20
                textbutton _("文字与语言"):
                    style "prefs_top_tab"
                    action SetVariable("ui_pref_tab", "text")
                    selected (ui_pref_tab == "text")
                textbutton _("声音与配音"):
                    style "prefs_top_tab"
                    action SetVariable("ui_pref_tab", "audio")
                    selected (ui_pref_tab == "audio")
                textbutton _("画面与更新"):
                    style "prefs_top_tab"
                    action SetVariable("ui_pref_tab", "display")
                    selected (ui_pref_tab == "display")

            ## 主设置玻璃大面板
            frame:
                style "prefs_main_panel"

                if ui_pref_tab == "text":
                    vbox:
                        spacing 22
                        xfill True

                        ## 1) 语言模式 3 档大按钮
                        vbox:
                            spacing 12
                            text _("文字语言显示") style "prefs_section_title"
                            hbox:
                                spacing 20
                                textbutton _("日文 + 中译"):
                                    style "prefs_flat_tab"
                                    xsize 434
                                    action [SetField(persistent, "text_mode", "bilingual"), Function(reset_preview_pos)]
                                    selected (persistent.text_mode == "bilingual")
                                textbutton _("纯简体中文"):
                                    style "prefs_flat_tab"
                                    xsize 434
                                    action [SetField(persistent, "text_mode", "zh"), Function(reset_preview_pos)]
                                    selected (persistent.text_mode == "zh")
                                textbutton _("纯日文"):
                                    style "prefs_flat_tab"
                                    xsize 434
                                    action [SetField(persistent, "text_mode", "ja"), Function(reset_preview_pos)]
                                    selected (persistent.text_mode == "ja")

                        ## 2) 字体大小 4 档实时一键切换（偏小 / 标准 / 偏大 / 超大）
                        $ _font_tier_lbl = get_font_scale_label()
                        vbox:
                            spacing 12
                            hbox:
                                spacing 18
                                text _("字体大小调节") style "prefs_section_title"
                                text "（当前：[_font_tier_lbl]）" font gui.bold_text_font size 26 color "#A8DAFF" yalign 0.5
                            hbox:
                                spacing 20
                                for _flbl, _fval in FONT_SCALE_PRESETS:
                                    textbutton _flbl:
                                        style "prefs_flat_tab"
                                        xsize 320
                                        action [SetField(persistent, "font_scale", _fval), Function(renpy.save_persistent), Function(reset_preview_pos)]
                                        selected is_font_preset_selected(_fval)

                        ## 3) 文字速度 & 自动推进大滑块
                        hbox:
                            spacing 48
                            vbox:
                                spacing 10
                                text _("文字显示速度（左慢 / 右快）") style "prefs_item_label"
                                bar value Preference("text speed") xsize 640 released Function(play_ui_sfx, "slider")
                            vbox:
                                spacing 10
                                text _("自动阅读等待时间") style "prefs_item_label"
                                bar value Preference("auto-forward time") xsize 640 released Function(play_ui_sfx, "slider")

                        ## 4) 实时字号与双语效果预览框（显式 fs() + yfit True 绝不裁切）
                        $ _pja, _pzh = split_bilingual(store.preview_sample_raw)
                        $ _prev_ja_sz = fs(30, 22, 42)
                        $ _prev_zh_sz = fs(25, 19, 35)
                        $ _prev_mono_sz = fs(33, 24, 46)
                        $ _prev_ls = 5 if float(persistent.font_scale or 1.15) < 1.30 else 3
                        vbox:
                            spacing 10
                            hbox:
                                xfill True
                                text _("实时效果预览（切换语言或字体大小立即生效）") style "prefs_section_title"
                                textbutton _("重新演示"):
                                    style "prefs_flat_tab"
                                    xsize 176
                                    ysize 48
                                    xalign 1.0
                                    action Function(reset_preview_pos)

                            frame:
                                background Solid("#0A162CC8")
                                xsize 1344
                                yminimum 228
                                padding (28, 14, 28, 14)
                                vbox:
                                    spacing 5
                                    xmaximum 1288
                                    yfit True
                                    text get_speaker_display_name("浅羽 穗花", persistent.text_mode) font gui.name_text_font size fs(25, 22, 34) color "#FFB3C6"
                                    if persistent.text_mode == "bilingual":
                                        text "[_pja[:store.preview_pos]]" size _prev_ja_sz color "#FFFDF8" xmaximum 1288 line_spacing _prev_ls
                                        text "[_pzh[:store.preview_pos]]" size _prev_zh_sz color "#CCE4FC" xmaximum 1288 line_spacing max(2, _prev_ls - 1)
                                    elif persistent.text_mode == "ja":
                                        text "[_pja[:store.preview_pos]]" size _prev_mono_sz color "#FFFDF8" xmaximum 1288 line_spacing _prev_ls
                                    else:
                                        text "[_pzh[:store.preview_pos]]" size _prev_mono_sz color "#FFF8EE" xmaximum 1288 line_spacing _prev_ls

                elif ui_pref_tab == "audio":
                    vbox:
                        spacing 28
                        xfill True

                        text _("音量与纯日语配音调节") style "prefs_section_title"

                        vbox:
                            spacing 12
                            text _("主音量") style "prefs_item_label"
                            bar value Preference("main volume") xsize 1320 released Function(play_ui_sfx, "slider")

                        vbox:
                            spacing 12
                            text _("背景音乐音量（默认 72%）") style "prefs_item_label"
                            bar value Preference("music volume") xsize 1320 released Function(play_ui_sfx, "slider")

                        vbox:
                            spacing 12
                            text _("界面与风铃音效音量") style "prefs_item_label"
                            bar value Preference("sound volume") xsize 1320 released Function(play_ui_sfx, "slider")

                        vbox:
                            spacing 12
                            text _("角色日语配音音量（发声时自动柔和压低背景音乐）") style "prefs_item_label"
                            bar value Preference("voice volume") xsize 1320 released Function(play_ui_sfx, "slider")

                        null height 6

                        hbox:
                            spacing 28
                            textbutton _("全部静音"):
                                style "prefs_flat_tab"
                                xsize 360
                                ysize 74
                                action Preference("all mute", "toggle")
                            textbutton _("♪ 试听风铃音效"):
                                style "ota_play_btn"
                                xsize 400
                                ysize 74
                                activate_sound None
                                action Function(audition_ui_or_voice)

                        text _("全篇角色采用纯原创日语配音，点击「试听风铃音效」可轮换试听玻璃风铃清音。") size 24 color "#FFC6DA"

                else:
                    vbox:
                        spacing 15
                        xfill True

                        text _("画面适配、光影特效与运维备份") style "prefs_section_title"

                        if renpy.variant("pc") or renpy.variant("web"):
                            hbox:
                                spacing 24
                                text _("显示模式") style "prefs_item_label" xsize 320 yalign 0.5
                                textbutton _("窗口模式") style "prefs_flat_tab" xsize 340 ysize 60 action Preference("display", "window")
                                textbutton _("全屏剧场") style "prefs_flat_tab" xsize 340 ysize 60 action Preference("display", "fullscreen")
                        else:
                            hbox:
                                spacing 20
                                text _("全面屏等比沉浸") style "prefs_item_label" xsize 320 yalign 0.5
                                textbutton _("深海过渡边栏") style "prefs_flat_tab" xsize 300 ysize 60 action Function(apply_mobile_pillarbox_style, "ocean") selected (str(getattr(persistent, "mobile_pillarbox_style", "ocean") or "ocean") != "cinema")
                                textbutton _("纯黑影院边栏") style "prefs_flat_tab" xsize 300 ysize 60 action Function(apply_mobile_pillarbox_style, "cinema") selected (str(getattr(persistent, "mobile_pillarbox_style", "ocean") or "ocean") == "cinema")
                                text _("已锁定 16:9 等比 · 绝不拉伸") size 21 color "#98E6C4" yalign 0.5

                        hbox:
                            spacing 24
                            text _("光斑与花瓣特效") style "prefs_item_label" xsize 320 yalign 0.5
                            textbutton _("开启特效") style "prefs_flat_tab" xsize 340 ysize 60 action SetField(persistent, "fx_particles", True) selected persistent.fx_particles
                            textbutton _("节能关闭") style "prefs_flat_tab" xsize 340 ysize 60 action SetField(persistent, "fx_particles", False) selected (not persistent.fx_particles)

                        hbox:
                            spacing 24
                            text _("左上日期水签") style "prefs_item_label" xsize 320 yalign 0.5
                            textbutton _("显示水签") style "prefs_flat_tab" xsize 340 ysize 60 action SetVariable("show_hud_ribbon", True) selected show_hud_ribbon
                            textbutton _("隐藏水签") style "prefs_flat_tab" xsize 340 ysize 60 action SetVariable("show_hud_ribbon", False) selected (not show_hud_ribbon)

                        hbox:
                            spacing 24
                            text _("考研陪伴日签") style "prefs_item_label" xsize 320 yalign 0.5
                            textbutton _("开启显示") style "prefs_flat_tab" xsize 340 ysize 60 action SetField(persistent, "show_kaoyan_note", True) selected persistent.show_kaoyan_note
                            textbutton _("暂时隐藏") style "prefs_flat_tab" xsize 340 ysize 60 action SetField(persistent, "show_kaoyan_note", False) selected (not persistent.show_kaoyan_note)

                        hbox:
                            spacing 24
                            text _("快进与演出控制") style "prefs_item_label" xsize 320 yalign 0.5
                            textbutton _("跳过未读对话") style "prefs_flat_tab" xsize 340 ysize 60 action Preference("skip", "toggle")
                            textbutton _("跳过画面转场") style "prefs_flat_tab" xsize 340 ysize 60 action InvertSelected(Preference("transitions", "toggle"))

                        $ _pref_st = ota_get_storage_summary()
                        $ _pref_st_str = _pref_st["total_str"]
                        $ _pref_st_cnt = _pref_st["installed_count"]
                        hbox:
                            spacing 24
                            text _("已下载剧集占用") style "prefs_item_label" xsize 320 yalign 0.5
                            text "[_pref_st_str]（共 [_pref_st_cnt] 集）" font gui.bold_text_font size 26 color "#A8DAFF" xsize 340 yalign 0.5
                            textbutton _("清理已看完剧集"):
                                style "prefs_flat_tab"
                                xsize 340
                                ysize 60
                                action Function(ota_clean_completed_episodes)

                        hbox:
                            spacing 18
                            text _("运维与存档备份") style "prefs_item_label" xsize 320 yalign 0.5
                            textbutton _("导出诊断信息"):
                                style "prefs_flat_tab"
                                xsize 310
                                ysize 60
                                action Function(ota_export_diagnostics)
                            textbutton _("导出存档备份"):
                                style "prefs_flat_tab"
                                xsize 310
                                ysize 60
                                action Function(ota_export_saves_backup)
                            textbutton _("导入存档恢复"):
                                style "prefs_flat_tab"
                                xsize 310
                                ysize 60
                                action Confirm(
                                    _("将从 shiomi_saves_backup.zip 恢复存档并覆盖当前本地存档，确定继续吗？"),
                                    Function(ota_import_saves_backup),
                                )

                        null height 4

                        textbutton _("★ 打开追更更新 · 检查最新剧集与软件版本"):
                            style "ota_play_btn"
                            xsize 1320
                            ysize 72
                            activate_sound gui.sfx_confirm
                            action ShowMenu("ota_theater")

style prefs_top_tab is button:
    xsize 464
    ysize 72
    background Frame("gui/pref_tab_idle.png", 16, 10, 16, 10)
    idle_background Frame("gui/pref_tab_idle.png", 16, 10, 16, 10)
    hover_background Frame("gui/pref_tab_hover.png", 16, 10, 16, 10)
    selected_background Frame("gui/pref_tab_selected.png", 16, 10, 16, 10)
    hover_sound gui.sfx_hover
    activate_sound gui.sfx_tab
    padding (16, 8, 16, 8)

style prefs_top_tab_text:
    font gui.bold_text_font
    size 32
    xalign 0.5
    yalign 0.5
    idle_color "#C8E0F8"
    hover_color "#FFF8EE"
    selected_color "#FFFFFF"

style prefs_main_panel:
    xsize 1432
    ysize 828
    background Frame("gui/prefs_card.png", 36, 36, 36, 36)
    padding (44, 30, 44, 30)

style prefs_section_title:
    font gui.name_text_font
    size 32
    color "#FCEABC"

style prefs_item_label:
    font gui.bold_text_font
    size 29
    color "#EEF6FF"

style prefs_flat_tab is button:
    ysize 68
    background Frame("gui/pref_tab_idle.png", 16, 10, 16, 10)
    idle_background Frame("gui/pref_tab_idle.png", 16, 10, 16, 10)
    hover_background Frame("gui/pref_tab_hover.png", 16, 10, 16, 10)
    selected_background Frame("gui/pref_tab_selected.png", 16, 10, 16, 10)
    insensitive_background Frame("gui/pref_tab_idle.png", 16, 10, 16, 10)
    hover_sound gui.sfx_hover
    activate_sound gui.sfx_tab
    padding (16, 8, 16, 8)

style prefs_flat_tab_text:
    font gui.bold_text_font
    size 28
    xalign 0.5
    yalign 0.5
    idle_color "#CFE4FA"
    hover_color "#FFF8EE"
    selected_color "#FFFFFF"

## ---------------------------------------------------------------------------
## 9. 双语历史记录手账界面 (history) — 大字清晰版（联动字体大小调节）
## ---------------------------------------------------------------------------

screen history():
    tag menu
    predict False

    $ _h_ja_sz = fs(27, 22, 38)
    $ _h_zh_sz = fs(23, 19, 32)
    $ _h_mono_sz = fs(29, 24, 40)
    $ _h_who_sz = fs(24, 22, 32)
    $ _h_ls = 6 if float(persistent.font_scale or 1.15) < 1.30 else 4

    use game_menu(_("阅读历史"), scroll="vpgrid", yinitial=1.0, spacing=16):
        style_prefix "history"

        for h in _history_list:
            $ _hja, _hzh = split_bilingual(renpy.filter_text_tags(h.what, allow=gui.history_allow_tags))
            frame:
                background Frame("gui/history_card.png", 28, 22, 28, 22)
                padding (36, 22, 36, 22)
                xsize 1388

                hbox:
                    spacing 22
                    if h.who:
                        hbox:
                            xsize 286
                            spacing 10
                            yalign 0.0
                            add Transform(get_speaker_badge(h.who), zoom=0.72) yalign 0.5
                            text get_speaker_display_name(h.who, persistent.text_mode):
                                font gui.name_text_font
                                size _h_who_sz
                                yalign 0.5
                                xmaximum 232
                                substitute False
                                if "color" in h.who_args:
                                    color h.who_args["color"]
                    else:
                        null width 286

                    vbox:
                        xsize 994
                        yfit True
                        spacing 6
                        if persistent.text_mode == "bilingual" and _hja != _hzh:
                            text _hja font gui.text_font size _h_ja_sz line_spacing _h_ls color "#FFFDF8" xmaximum 994 substitute False
                            text _hzh font gui.text_font size _h_zh_sz line_spacing max(2, _h_ls - 1) color "#C8E0F8" xmaximum 994 substitute False
                        elif persistent.text_mode == "ja":
                            text _hja font gui.text_font size _h_mono_sz line_spacing _h_ls color "#FFFDF8" xmaximum 994 substitute False
                        else:
                            text _hzh font gui.text_font size _h_mono_sz line_spacing _h_ls color "#FFF8EE" xmaximum 994 substitute False

        if not _history_list:
            frame:
                background Frame("gui/history_card.png", 28, 22, 28, 22)
                padding (44, 36, 44, 36)
                xsize 1388
                text _("夏日的风才刚刚吹起，手账里还没有记录任何对话。") size 30 color "#D2E8FF"

define gui.history_allow_tags = { "alt", "noalt", "rt", "rb", "art" }

## ---------------------------------------------------------------------------
## 10. 夏日画册 (gallery · 13 张珍藏插画) & 风铃音盒 (music_room · 20 首原创曲库)
## ---------------------------------------------------------------------------

screen gallery():
    tag menu

    $ _cg_count = len([cid for cid, _, _ in GALLERY_SLOTS if persistent.unlocked_cgs and cid in persistent.unlocked_cgs])

    use game_menu(_("夏日画册"), scroll="viewport"):
        vbox:
            spacing 22
            hbox:
                spacing 22
                text _("在汐见町收集到的盛夏光影瞬间（全 13 张珍藏插画，支持上下滑动）") size 26 color "#D0E6FF"
                text "已收集 [_cg_count] / 13" size 26 color "#FCEABC" font gui.bold_text_font

            vpgrid:
                cols 3
                spacing 24

                for cg_id, cg_title, cg_img in GALLERY_SLOTS:
                    $ unlocked = (persistent.unlocked_cgs is not None and cg_id in persistent.unlocked_cgs)
                    $ show_src = cg_img if renpy.loadable(cg_img) else "gui/main_menu_bg.png"

                    button:
                        xsize 442
                        ysize 296
                        background "gui/slot_idle.png"
                        idle_background "gui/slot_idle.png"
                        hover_background "gui/slot_hover.png"
                        activate_sound (gui.sfx_page if unlocked else gui.sfx_cancel)
                        padding (22, 24, 22, 16)
                        action (Show("gallery_preview", img_src=show_src) if unlocked else Notify(_("尚未解锁该盛夏回忆")))

                        vbox:
                            xalign 0.5
                            spacing 10
                            if unlocked:
                                add Transform(show_src, xsize=386, ysize=188) xalign 0.5
                                text "[cg_title]" size 24 color "#FFF8EE" xalign 0.5 font gui.bold_text_font xmaximum 390
                            else:
                                frame:
                                    xsize 386
                                    ysize 188
                                    background Solid("#11203ACC")
                                    vbox:
                                        xalign 0.5
                                        yalign 0.5
                                        spacing 8
                                        add Transform("gui/textbox/windchime_charm_small.png", zoom=0.72, alpha=0.60) xalign 0.5
                                        text _("未解锁回忆") size 24 color "#98B8DC" xalign 0.5
                                text "？？？" size 24 color "#98B4D4" xalign 0.5

screen gallery_preview(img_src):
    modal True
    zorder 190
    button:
        xfill True
        yfill True
        background Solid("#091426E8")
        activate_sound gui.sfx_cancel
        action Hide("gallery_preview")
        fixed:
            xfill True
            yfill True
            add Transform(img_src, fit="contain") xalign 0.5 yalign 0.5
            text _("轻点屏幕任意处返回夏日画册") xalign 0.5 yalign 0.96 size 28 color "#FCE8BA" font gui.bold_text_font

screen music_room():
    tag menu

    use game_menu(_("风铃音盒"), scroll="viewport"):
        vbox:
            spacing 18
            xsize 1408

            ## 顶部正在播放状态琉璃乐谱条 + 停止按钮（100% 纯中文）
            frame:
                background Frame("gui/prefs_card.png", 36, 36, 36, 36)
                padding (34, 20, 34, 20)
                xsize 1400
                hbox:
                    xfill True
                    yalign 0.5
                    hbox:
                        spacing 16
                        yalign 0.5
                        add Transform("gui/icons/quick_auto_hover.png", zoom=0.66) yalign 0.5
                        vbox:
                            spacing 4
                            text _("正在播放") size 22 color "#FCEABC" font gui.bold_text_font
                            text get_now_playing_bgm_title() size 28 font gui.bold_text_font color "#FFF8EE" xmaximum 960
                    textbutton _("停止播放"):
                        style "page_button"
                        activate_sound gui.sfx_cancel
                        xalign 1.0
                        yalign 0.5
                        action Stop("music", fadeout=0.6)

            ## 可滚动 2 列玻璃乐谱卡片网格（20 首原声曲库，大字清晰）
            vpgrid:
                cols 2
                spacing 18

                for idx, (track_id, track_name, track_desc, track_file) in enumerate(MUSIC_ROOM_TRACKS):
                    $ _num = f"{idx + 1:02d}"
                    $ _ready = bool(track_file and renpy.loadable(track_file))
                    $ _cur_play = renpy.music.get_playing(channel="music")
                    $ _is_playing = bool(_ready and _cur_play and (_cur_play == track_file or _cur_play.endswith(track_file)))

                    button:
                        xsize 690
                        ysize 114
                        background Frame("gui/pref_tab_selected.png" if _is_playing else "gui/history_card.png", 26, 18, 26, 18)
                        idle_background Frame("gui/pref_tab_selected.png" if _is_playing else "gui/history_card.png", 26, 18, 26, 18)
                        hover_background Frame("gui/pref_tab_hover.png", 26, 18, 26, 18)
                        padding (26, 14, 24, 14)
                        activate_sound (gui.sfx_confirm if _ready else gui.sfx_cancel)
                        action (Play("music", track_file, fadein=0.4) if _ready else Notify(_("该首原声正在合成入库中")))

                        hbox:
                            xfill True
                            yalign 0.5
                            hbox:
                                spacing 14
                                yalign 0.5
                                text "[_num]" font gui.title_text_font size 30 color ("#FCEABC" if _is_playing else "#92D4FF") xsize 48 yalign 0.5
                                vbox:
                                    spacing 4
                                    xmaximum 450
                                    text "[track_name]" size 27 font gui.bold_text_font color ("#FFFDF8" if _is_playing else "#EEF6FF") xmaximum 450
                                    text "[track_desc]" size 20 color ("#FCEABC" if _is_playing else "#C0DAF6") xmaximum 450

                            text (_("♪ 播放中") if _is_playing else (_("▶ 播放") if _ready else _("待入库"))):
                                xalign 1.0
                                yalign 0.5
                                size 24
                                font gui.bold_text_font
                                color ("#FFC6DA" if _is_playing else ("#FCEABC" if _ready else "#8AA8C8AA"))

## ---------------------------------------------------------------------------
## 10.5 追更剧场 · 极简强可视化进度在线更新 & 软件本体一键升级 (ota_theater)
## ---------------------------------------------------------------------------

screen ota_theater():
    tag menu

    on "show" action [Function(ota_hotpatch_mark_verified), Function(ota_maybe_auto_check)]
    timer 0.15 repeat True action Function(ota_poll_ui_tick)

    $ _snap = ota_snapshot()
    $ _catalog = ota_get_catalog()
    $ _busy = ota_is_busy()
    $ _ky = get_kaoyan_daily_note()
    $ _apk_info = ota_get_apk_info()
    $ _hp_info = ota_get_hotpatch_info()
    $ _storage = ota_get_storage_summary()
    $ _storage_str = _storage["total_str"]
    $ _storage_cnt = _storage["installed_count"]
    $ _step = int(_snap.get("step", 0))
    $ _vis_pct = float(_snap.get("progress", 0.0))
    $ _vis_pct_int = int(round(_vis_pct * 100))
    $ _snap_status = _snap.get("status", "")
    $ _snap_error = _snap.get("error", "")
    $ _tls_warn = bool(_snap.get("tls_unverified_warning", False))
    $ _active_mirror = _snap.get("active_mirror", "") or _snap.get("source_mirror", "")
    $ _dl_done_str = ota_format_size(_snap.get("downloaded_bytes", 0))
    $ _dl_total_str = ota_format_size(_snap.get("total_bytes", 0))

    use game_menu(_("追更剧场 · 在线更新")):
        vbox:
            spacing 14
            xsize 1424

            ## 安全证书缺失警示横幅（仅在极少数缺少系统 CA 证书的设备上触发）
            if _tls_warn:
                frame:
                    background Solid("#B83B28EE")
                    padding (24, 10, 24, 10)
                    xsize 1418
                    text _("⚠ 当前设备缺少系统安全证书，连接存在安全风险"):
                        font gui.bold_text_font
                        size 24
                        color "#FFF8EE"

            ## 顶部卡片 1：软件本体版本卡片 + 一键检查更新 + 下载线路选择 + 空间管理
            frame:
                background Frame("gui/prefs_card.png", 36, 36, 36, 36)
                padding (30, 16, 30, 16)
                xsize 1418
                vbox:
                    spacing 12

                    if _apk_info["has_update"]:
                        $ _new_ver = _apk_info["version"]
                        $ _new_mb = _apk_info["size_mb"]
                        $ _new_notes = _apk_info["notes"]
                        frame:
                            background Solid("#442048D8")
                            padding (22, 12, 22, 12)
                            xfill True
                            vbox:
                                spacing 8
                                hbox:
                                    xfill True
                                    text _("★ 发现新版本软件本体（版本 [_new_ver] · 约 [_new_mb] 兆）") font gui.name_text_font size 27 color "#FFD6E8"
                                    text "当前版本 [config.version]" font gui.bold_text_font size 22 color "#C6DCF4" xalign 1.0 yalign 0.5
                                text "[_new_notes]" size 22 color "#FFF8EE" xmaximum 1300
                                hbox:
                                    spacing 16
                                    textbutton _("国内加速下载新版安装包"):
                                        style "ota_play_btn"
                                        xsize 420
                                        ysize 60
                                        action OpenURL(ota_get_apk_download_url(prefer_mirror=True))
                                    textbutton _("直连线路下载"):
                                        style "prefs_flat_tab"
                                        xsize 250
                                        ysize 60
                                        action OpenURL(ota_get_apk_download_url(prefer_mirror=False))
                                    textbutton (_("正在检查…") if _snap.get("checking") else _("一键检查更新")):
                                        style "prefs_flat_tab"
                                        xsize 250
                                        ysize 60
                                        sensitive (not _busy)
                                        action Function(ota_check_updates_async, False)
                    else:
                        hbox:
                            xfill True
                            yalign 0.5
                            vbox:
                                spacing 4
                                hbox:
                                    spacing 18
                                    text _("软件本体已是最新（版本 [config.version]）") font gui.name_text_font size 28 color "#FCEABC"
                                    if persistent.ota_last_check:
                                        text "上次同步：[persistent.ota_last_check]" size 21 color "#A8D0F4" yalign 0.5
                                text _("新剧集支持一键下载免重装直看，未来大版本亦可在此直接覆盖升级且保留全部存档。") size 21 color "#CFE4FA"

                            textbutton (_("正在检查…") if _snap.get("checking") else _("一键检查更新")):
                                style "ota_play_btn"
                                xsize 290
                                ysize 68
                                xalign 1.0
                                yalign 0.5
                                sensitive (not _busy)
                                activate_sound gui.sfx_confirm
                                action Function(ota_check_updates_async, False)

                    ## 线路选择与已下载剧集空间管理行（4 档纯中文线路切换 + 一键清理）
                    if _hp_info["ready_restart"] or _hp_info["has_update"]:
                        $ _hp_ver = _hp_info["version"]
                        $ _hp_notes = _hp_info["notes"]
                        frame:
                            background Solid("#1B385CE0")
                            padding (20, 10, 20, 10)
                            xfill True
                            hbox:
                                xfill True
                                yalign 0.5
                                spacing 16
                                vbox:
                                    spacing 2
                                    xmaximum 940
                                    if _hp_info["ready_restart"]:
                                        text _("★ 界面热补丁 [_hp_ver] 已下载就绪（重启生效 · 异常自动回滚原版）") font gui.bold_text_font size 23 color "#98E6C4"
                                    else:
                                        text _("★ 发现轻量界面热补丁 [_hp_ver]：[_hp_notes]") font gui.bold_text_font size 23 color "#FCEABC" xmaximum 930
                                if _hp_info["ready_restart"]:
                                    textbutton _("一键重启生效"):
                                        style "ota_play_btn"
                                        xsize 260
                                        ysize 54
                                        xalign 1.0
                                        action Function(ota_restart_for_hotpatch)
                                else:
                                    textbutton _("下载界面热补丁"):
                                        style "ota_play_btn"
                                        xsize 260
                                        ysize 54
                                        xalign 1.0
                                        sensitive (not _busy)
                                        action Function(ota_download_hotpatch_async)

                    hbox:
                        xfill True
                        yalign 0.5
                        spacing 12
                        text _("下载线路：") font gui.bold_text_font size 23 color "#FCEABC" yalign 0.5
                        for _rk, _rlbl in OTA_ROUTE_OPTIONS:
                            textbutton _rlbl:
                                style "ota_route_btn"
                                action Function(ota_set_route_mode, _rk)
                                selected (str(persistent.ota_route_mode or "auto") == _rk)

                        hbox:
                            xalign 1.0
                            yalign 0.5
                            spacing 12
                            text "已下载：[_storage_str]（[_storage_cnt] 集）" font gui.bold_text_font size 21 color "#A8DAFF" yalign 0.5
                            textbutton _("清理已看完剧集"):
                                style "ota_route_btn"
                                action Function(ota_clean_completed_episodes)

                    ## 强可视化 4 步进度指示灯 + 宽大渐变进度条 + 实时进度大字
                    frame:
                        background Solid("#0A162CC2")
                        padding (22, 12, 22, 12)
                        xfill True
                        vbox:
                            spacing 8

                            hbox:
                                xfill True
                                spacing 16
                                text _("① 连接云端"):
                                    font gui.bold_text_font
                                    size 23
                                    color ("#8CE8C8" if _step > 1 else ("#FCEABC" if _step == 1 else "#82A2C6"))
                                text "→" size 23 color "#6E8EB4"
                                text _("② 读取剧集清单"):
                                    font gui.bold_text_font
                                    size 23
                                    color ("#8CE8C8" if _step > 2 else ("#FCEABC" if _step == 2 else "#82A2C6"))
                                text "→" size 23 color "#6E8EB4"
                                text _("③ 下载并校验"):
                                    font gui.bold_text_font
                                    size 23
                                    color ("#8CE8C8" if _step > 3 else ("#FF9EC0" if _step == 3 else "#82A2C6"))
                                text "→" size 23 color "#6E8EB4"
                                text _("④ 准备就绪"):
                                    font gui.bold_text_font
                                    size 23
                                    color ("#8CE8C8" if _step >= 4 else "#82A2C6")

                                if _active_mirror:
                                    text "线路：[_active_mirror]" font gui.bold_text_font size 21 color "#9ED6FF" xalign 1.0 yalign 0.5

                            bar value StaticValue(_vis_pct, 1.0):
                                xsize 1300
                                ysize 26
                                left_bar Frame("gui/ota_progress_fill.png", 16, 8, 16, 8)
                                right_bar Frame("gui/ota_progress_empty.png", 16, 8, 16, 8)

                            if _snap.get("downloading"):
                                text "正在下载：[_vis_pct_int]%  ·  [_dl_done_str] / [_dl_total_str]  ·  线路：[_active_mirror]" font gui.bold_text_font size 24 color "#FCEABC"
                            else:
                                text "[_snap_status]" font gui.bold_text_font size 23 color "#EEF6FF" xmaximum 1290
                            if _snap_error:
                                text "[_snap_error]" size 21 color "#FFB2C6" xmaximum 1290

            ## 中部大号剧集卡片滚动列表（极简直觉操作：立即下载 -> 继续观看 / 从头观看）
            viewport:
                xsize 1418
                ysize (300 if persistent.show_kaoyan_note else 474)
                scrollbars "vertical"
                mousewheel True
                draggable True
                pagekeys True

                vbox:
                    spacing 14
                    xsize 1388

                    if not _catalog:
                        frame:
                            background Frame("gui/history_card.png", 28, 22, 28, 22)
                            padding (40, 32, 40, 32)
                            xsize 1384
                            vbox:
                                spacing 12
                                text _("汐见书阁连载剧集准备就绪") font gui.bold_text_font size 32 color "#FCEABC"
                                text _("点击上方「一键检查更新」，即可免重新安装直接拉取《第二季：汐见书签与秋樱微光》最新连载并离线观看。") size 25 color "#D2E8FF"
                    else:
                        for ep in _catalog:
                            $ _eid = ep.get("id", "")
                            $ _ebadge = ota_format_episode_badge(ep)
                            $ _etitle = ep.get("title", _eid)
                            $ _esyn = ep.get("synopsis", "")
                            $ _ever = ep.get("version", "1.0.0")
                            $ _edate = ep.get("release_date", "连载中")
                            $ _is_dl = bool(_snap.get("downloading") and _snap.get("downloading_ep_id") == _eid)
                            $ _inst = bool(ep.get("is_installed"))
                            $ _has_upd = bool(ep.get("has_update"))
                            $ _watched = bool(ep.get("is_watched"))
                            $ _size_str = ota_format_size(ep.get("size_bytes", 0))
                            $ _cp = ota_get_episode_checkpoint(_eid) if _inst else None

                            frame:
                                background Frame("gui/history_card.png", 28, 22, 28, 22)
                                padding (34, 20, 32, 20)
                                xsize 1384

                                hbox:
                                    xfill True
                                    yalign 0.5
                                    spacing 22

                                    vbox:
                                        spacing 8
                                        xmaximum 920

                                        hbox:
                                            spacing 14
                                            yalign 0.5
                                            frame:
                                                background Solid("#1B3C72E6")
                                                padding (14, 5, 14, 5)
                                                text "[_ebadge]" font gui.bold_text_font size 22 color "#9ED6FF"
                                            text "[_etitle]" font gui.bold_text_font size 32 color "#FFF8EE" xmaximum 560
                                            if _has_upd:
                                                text _("★ 有新版本") font gui.bold_text_font size 22 color "#FF9EC0" yalign 0.5
                                            elif _cp is not None:
                                                text _("● 观看中") font gui.bold_text_font size 22 color "#FCEABC" yalign 0.5
                                            elif _inst and _watched:
                                                text _("✓ 已看完") font gui.bold_text_font size 22 color "#98E6C4" yalign 0.5
                                            elif _inst:
                                                text _("● 已就绪") font gui.bold_text_font size 22 color "#FCEABC" yalign 0.5
                                            else:
                                                text _("☁ 待下载") font gui.bold_text_font size 22 color "#A8C8EC" yalign 0.5

                                        if _esyn:
                                            text "[_esyn]" size 23 color "#D4E8FF" xmaximum 910 line_spacing 5

                                        text "版本 [_ever]   ·   大小 [_size_str]   ·   发布 [_edate]" size 20 color "#A4C8EC"

                                    vbox:
                                        xalign 1.0
                                        yalign 0.5
                                        spacing 10

                                        if _inst:
                                            if _cp is not None:
                                                $ _cp_cur = int(_cp.get("idx", _cp.get("scene_idx", 1)))
                                                $ _cp_tot = int(_cp.get("total", _cp.get("scene_total", 1)))
                                                textbutton _("▶ 继续观看（[_cp_cur]/[_cp_tot]）"):
                                                    style "ota_watch_btn"
                                                    xsize 320
                                                    ysize 68
                                                    sensitive (not _is_dl)
                                                    activate_sound gui.sfx_confirm
                                                    action (
                                                        [SetField(store, "ota_active_ep_id", _eid), SetField(store, "ota_resume_from_checkpoint", True), Start("play_ota_episode")]
                                                        if main_menu
                                                        else Confirm(
                                                            _("将离开当前本篇进度进入追更剧场续看本集，本篇最新进度已自动保存，是否继续？"),
                                                            [Function(save_latest_checkpoint), SetField(store, "ota_active_ep_id", _eid), SetField(store, "ota_resume_from_checkpoint", True), Start("play_ota_episode")],
                                                        )
                                                    )
                                            else:
                                                textbutton _("▶ 立即观看"):
                                                    style "ota_watch_btn"
                                                    xsize 320
                                                    ysize 68
                                                    sensitive (not _is_dl)
                                                    activate_sound gui.sfx_confirm
                                                    action (
                                                        [SetField(store, "ota_active_ep_id", _eid), SetField(store, "ota_resume_from_checkpoint", False), Start("play_ota_episode")]
                                                        if main_menu
                                                        else Confirm(
                                                            _("将离开当前本篇进度进入追更剧场播放本集，本篇最新进度已自动保存，是否继续？"),
                                                            [Function(save_latest_checkpoint), SetField(store, "ota_active_ep_id", _eid), SetField(store, "ota_resume_from_checkpoint", False), Start("play_ota_episode")],
                                                        )
                                                    )

                                            hbox:
                                                spacing 8
                                                textbutton _("从头观看"):
                                                    style "ota_route_btn"
                                                    xsize 104
                                                    ysize 48
                                                    sensitive (not _is_dl)
                                                    action (
                                                        [SetField(store, "ota_active_ep_id", _eid), SetField(store, "ota_resume_from_checkpoint", False), Start("play_ota_episode")]
                                                        if main_menu
                                                        else Confirm(
                                                            _("确定从头开始观看本集吗？"),
                                                            [Function(save_latest_checkpoint), SetField(store, "ota_active_ep_id", _eid), SetField(store, "ota_resume_from_checkpoint", False), Start("play_ota_episode")],
                                                        )
                                                    )
                                                if _has_upd:
                                                    textbutton _("更新本集"):
                                                        style "ota_route_btn"
                                                        xsize 104
                                                        ysize 48
                                                        sensitive (not _busy)
                                                        action Function(ota_download_episode_async, ep)
                                                else:
                                                    textbutton _("重新下载"):
                                                        style "ota_route_btn"
                                                        xsize 104
                                                        ysize 48
                                                        sensitive (not _busy)
                                                        action Confirm(
                                                            _("将重新下载并校验本集完整资源（观看记录与进度保留），确定吗？"),
                                                            Function(ota_download_episode_async, ep),
                                                        )
                                                textbutton _("释放空间"):
                                                    style "ota_route_btn"
                                                    xsize 104
                                                    ysize 48
                                                    sensitive (not _busy)
                                                    action Confirm(
                                                        _("将删除本集本地缓存以释放手机空间，已看完记录与进度完整保留，随时可重新下载，确定吗？"),
                                                        Function(ota_delete_episode_files, _eid),
                                                    )
                                        else:
                                            textbutton (_("下载中…") if _is_dl else _("↓ 立即下载")):
                                                style "ota_play_btn"
                                                xsize 320
                                                ysize 76
                                                sensitive (not _busy)
                                                activate_sound gui.sfx_confirm
                                                action Function(ota_download_episode_async, ep)

            ## 底部大字可关闭的「汐见书阁 · 考研陪伴日签」
            if persistent.show_kaoyan_note:
                $ _ky_cd = _ky["countdown"]
                $ _ky_quote = _ky["quote"]
                $ _ky_name = _ky["name"]
                frame:
                    background Frame("gui/prefs_card.png", 36, 36, 36, 36)
                    padding (30, 16, 26, 16)
                    xsize 1418
                    hbox:
                        xfill True
                        yalign 0.5
                        spacing 18
                        add Transform(_ky["badge"], zoom=0.92) yalign 0.5
                        vbox:
                            spacing 6
                            xmaximum 960
                            hbox:
                                spacing 16
                                text _("汐见书阁 · 考研陪伴日签") font gui.name_text_font size 25 color "#FCEABC"
                                text "[_ky_cd]" font gui.bold_text_font size 21 color "#A8D8FF" yalign 0.5
                            text "「[_ky_quote]」 —— [_ky_name]" size 22 color "#FFF8EE" xmaximum 950

                        hbox:
                            xalign 1.0
                            yalign 0.5
                            spacing 10
                            textbutton _("换一句"):
                                style "prefs_flat_tab"
                                xsize 132
                                ysize 56
                                action Function(cycle_kaoyan_daily_note)
                            textbutton _("关闭"):
                                style "prefs_flat_tab"
                                xsize 110
                                ysize 56
                                activate_sound gui.sfx_cancel
                                action SetField(persistent, "show_kaoyan_note", False)

style ota_play_btn is button:
    background Frame("gui/pref_tab_selected.png", 18, 10, 18, 10)
    idle_background Frame("gui/pref_tab_selected.png", 18, 10, 18, 10)
    hover_background Frame("gui/pref_tab_hover.png", 18, 10, 18, 10)
    insensitive_background Frame("gui/pref_tab_idle.png", 18, 10, 18, 10)
    hover_sound gui.sfx_hover
    activate_sound gui.sfx_confirm
    padding (18, 8, 18, 8)

style ota_play_btn_text:
    font gui.bold_text_font
    size 28
    xalign 0.5
    yalign 0.5
    idle_color "#FFF8EE"
    hover_color "#FCEABC"
    insensitive_color "#88A4C488"

style ota_watch_btn is button:
    background Solid("#C85C88E6")
    idle_background Solid("#C85C88E6")
    hover_background Solid("#E074A0F2")
    insensitive_background Frame("gui/pref_tab_idle.png", 18, 10, 18, 10)
    hover_sound gui.sfx_hover
    activate_sound gui.sfx_confirm
    padding (16, 8, 16, 8)

style ota_watch_btn_text:
    font gui.bold_text_font
    size 27
    xalign 0.5
    yalign 0.5
    idle_color "#FFFDF8"
    hover_color "#FCEABC"
    insensitive_color "#88A4C488"

style ota_route_btn is button:
    ysize 48
    background Frame("gui/pref_tab_idle.png", 14, 8, 14, 8)
    idle_background Frame("gui/pref_tab_idle.png", 14, 8, 14, 8)
    hover_background Frame("gui/pref_tab_hover.png", 14, 8, 14, 8)
    selected_background Frame("gui/pref_tab_selected.png", 14, 8, 14, 8)
    hover_sound gui.sfx_hover
    activate_sound gui.sfx_tab
    padding (16, 6, 16, 6)

style ota_route_btn_text:
    font gui.bold_text_font
    size 21
    xalign 0.5
    yalign 0.5
    idle_color "#CFE4FA"
    hover_color "#FFF8EE"
    selected_color "#FFFFFF"

## ---------------------------------------------------------------------------
## 11. 关于 / 帮助 / 确认弹窗 / 通知 / 快进提示 / 全屏独白 (100% 纯中文大字)
## ---------------------------------------------------------------------------

screen about():
    tag menu
    use game_menu(_("关于汐见"), scroll="viewport"):
        frame:
            background Frame("gui/frame.png", 42, 42, 42, 42)
            padding (52, 44, 52, 44)
            xsize 1360
            vbox:
                spacing 18
                text "[config.name!t]" font gui.title_text_font size 44 color "#FCE8BA"
                text _("当前版本：[config.version!t]") size 28 color "#9BD4FF" font gui.bold_text_font
                if gui.about:
                    text "[gui.about!t]" size 28 color "#FFF8EE" line_spacing 10

screen help():
    tag menu
    use game_menu(_("操作帮助"), scroll="viewport"):
        frame:
            background Frame("gui/frame.png", 42, 42, 42, 42)
            padding (52, 44, 52, 44)
            xsize 1360
            vbox:
                spacing 22
                text _("手机触控与快捷操作说明") font gui.name_text_font size 36 color "#FCEABC"
                hbox:
                    spacing 36
                    text _("轻点屏幕任意处") xsize 340 color "#FCE8BA" font gui.bold_text_font size 28
                    text _("推进剧情对话与确认当前选项") color "#FFF8EE" size 28
                hbox:
                    spacing 36
                    text _("对话框上方快捷栏") xsize 340 color "#FCE8BA" font gui.bold_text_font size 28
                    text _("一键打开历史、快进、自动阅读、快存、存档、隐藏与设置") color "#FFF8EE" size 28
                hbox:
                    spacing 36
                    text _("系统返回键 / 双指轻点") xsize 340 color "#FCE8BA" font gui.bold_text_font size 28
                    text _("随时打开或返回游戏菜单") color "#FFF8EE" size 28
                hbox:
                    spacing 36
                    text _("自动保存检查点") xsize 340 color "#FCE8BA" font gui.bold_text_font size 28
                    text _("进度自动存入第 1 页第 1 格且不可覆盖，随时一键续看") color "#FFF8EE" size 28
                hbox:
                    spacing 36
                    text _("在线追更与字体调节") xsize 340 color "#FCE8BA" font gui.bold_text_font size 28
                    text _("可在「系统设置」调节四档字体大小，在「追更更新」同步最新剧集") color "#FFF8EE" size 28

screen confirm(message, yes_action, no_action):
    modal True
    zorder 200
    style_prefix "confirm"

    add "gui/overlay/confirm.png"

    frame:
        xalign 0.5
        yalign 0.5
        xsize 900
        background Frame("gui/frame.png", 46, 46, 46, 46)
        padding (64, 54, 64, 52)

        vbox:
            xalign 0.5
            spacing 44
            label _(message) style "confirm_prompt" xalign 0.5
            hbox:
                xalign 0.5
                spacing 68
                textbutton _("确定") action yes_action style "confirm_btn" activate_sound gui.sfx_confirm
                textbutton _("取消") action no_action style "confirm_btn" activate_sound gui.sfx_cancel

    key "game_menu" action no_action

style confirm_prompt_text:
    font gui.bold_text_font
    size 34
    color "#FFF8EE"
    text_align 0.5
    layout "subtitle"

style confirm_btn is button:
    xsize 250
    ysize 72
    background Frame("gui/pref_tab_idle.png", 18, 10, 18, 10)
    idle_background Frame("gui/pref_tab_idle.png", 18, 10, 18, 10)
    hover_background Frame("gui/pref_tab_selected.png", 18, 10, 18, 10)
    padding (20, 10, 20, 10)

style confirm_btn_text:
    font gui.bold_text_font
    size 30
    xalign 0.5
    yalign 0.5
    idle_color "#DCEEFF"
    hover_color "#FFF8EE"

screen skip_indicator():
    zorder 100
    style_prefix "skip"

    frame:
        xpos 54
        ypos 132
        background Frame("gui/notify.png", 44, 10, 56, 10)
        padding (48, 12, 58, 12)
        hbox:
            spacing 10
            text _("正在快进") size 28 color "#FCE8BA" font gui.bold_text_font
            text "▸" at delayed_blink(0.0, 1.0) size 28 color "#FFF8EE"
            text "▸" at delayed_blink(0.2, 1.0) size 28 color "#9BD4FF"
            text "▸" at delayed_blink(0.4, 1.0) size 28 color "#F29AB8"

transform delayed_blink(delay, cycle):
    alpha .5
    pause delay
    block:
        linear .2 alpha 1.0
        pause .2
        linear .2 alpha 0.5
        pause (cycle - .4)
        repeat

screen notify(message):
    zorder 100
    style_prefix "notify"

    frame at notify_appear:
        xpos 54
        ypos 132
        background Frame("gui/notify.png", 44, 10, 56, 10)
        padding (50, 14, 66, 14)
        text "[message!tq]" size 28 color "#FFF8EE" font gui.bold_text_font

    timer 3.25 action Hide('notify')

transform notify_appear:
    on show:
        alpha 0.0 xoffset -24
        easeout_cubic 0.28 alpha 1.0 xoffset 0
    on hide:
        easein 0.35 alpha 0.0

screen nvl(dialogue, items=None):
    window:
        style "nvl_window"
        has vbox:
            spacing gui.nvl_spacing
        use nvl_dialogue(dialogue)
        for i in items:
            textbutton i.caption action i.action style "nvl_button"
    add SideImage() xalign 0.0 yalign 1.0

screen nvl_dialogue(dialogue):
    for d in dialogue:
        window:
            id d.window_id
            fixed:
                yfit gui.nvl_height is None
                if d.who is not None:
                    text d.who id d.who_id
                text d.what id d.what_id

define config.nvl_list_length = gui.nvl_list_length

style nvl_window is default:
    xfill True
    yfill True
    background Solid("#0F1E3AD8")
    padding gui.nvl_borders.padding

style nvl_entry is default:
    xfill True
    ysize gui.nvl_height

style nvl_label is say_label:
    xpos gui.nvl_name_xpos
    xanchor gui.nvl_name_xalign
    ypos gui.nvl_name_ypos
    yanchor 0.0
    xsize gui.nvl_name_width
    min_width gui.nvl_name_width
    text_align gui.nvl_name_xalign

style nvl_dialogue is say_dialogue:
    xpos gui.nvl_text_xpos
    xanchor gui.nvl_text_xalign
    ypos gui.nvl_text_ypos
    xsize gui.nvl_text_width
    min_width gui.nvl_text_width
    text_align gui.nvl_text_xalign
    layout ("subtitle" if gui.nvl_text_xalign else "tex")

style nvl_thought is nvl_dialogue:
    xpos gui.nvl_thought_xpos
    xanchor gui.nvl_thought_xalign
    ypos gui.nvl_thought_ypos
    xsize gui.nvl_thought_width
    min_width gui.nvl_thought_width
    text_align gui.nvl_thought_xalign
    layout ("subtitle" if gui.nvl_thought_xalign else "tex")

style nvl_button is choice_button:
    xpos gui.nvl_button_xpos
    xanchor gui.nvl_button_xalign

style nvl_button_text is choice_button_text
