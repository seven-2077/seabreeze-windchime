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
## 1. 核心双语对话框界面 (say) — 番剧微透旁白 + 角色丝带 + 悬挂引号 + 单语黄金留白
## ---------------------------------------------------------------------------

transform say_ribbon_glow:
    alpha 0.85
    block:
        ease 1.6 alpha 0.94
        ease 1.6 alpha 0.76
        repeat

transform say_ctc_breathe:
    alpha 0.88
    yoffset 0
    block:
        ease 0.85 yoffset -4 alpha 1.0
        ease 0.85 yoffset 2 alpha 0.45
        repeat

screen say(who, what):
    style_prefix "say"

    $ store.shiomi_last_say_who = who or ""
    $ store.shiomi_last_say_what = what or ""
    $ _is_narration = (who is None or str(who).strip() == "")
    $ _accent_color = get_speaker_accent_color(who)
    $ _ja_line, _zh_line = split_bilingual(what)
    $ _is_bilingual = (persistent.text_mode == "bilingual" and _ja_line != _zh_line)
    $ _bi_ja_sz, _bi_zh_sz, _mono_sz, _bi_gap, _bi_ls, _mono_ls = get_say_text_metrics()

    $ _ja_sz = max(18, _bi_ja_sz - 2) if _is_narration else _bi_ja_sz
    $ _zh_sz = max(18, _bi_zh_sz - 2) if _is_narration else _bi_zh_sz
    $ _m_sz = max(18, _mono_sz - 2) if _is_narration else _mono_sz
    $ _ja_ls = (_bi_ls + 2) if _is_narration else _bi_ls
    $ _zh_ls = (max(2, _bi_ls - 1) + 2) if _is_narration else max(2, _bi_ls - 1)
    $ _m_ls = (_mono_ls + 2) if _is_narration else _mono_ls
    $ _primary_color = "#C9DFF5" if _is_narration else "#FFFFFF"
    $ _secondary_color = "#B2CDE8" if _is_narration else "#D6ECFF"

    ## 左上角纯中文电影日历水签（留足挖孔屏安全边距 xpos 44，长地名/长节气自适应单行字号防溢出）
    if show_hud_ribbon:
        $ _hud_loc_sz = 21 if len(str(current_location or "")) > 12 else 25
        $ _hud_wea_sz = 17 if len(str(current_date or "")) > 14 else 19
        fixed at location_ribbon_anim:
            xpos 44
            ypos 22
            xsize 560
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
                    text "[current_location]" size _hud_loc_sz color "#FFF8EE" font gui.bold_text_font outlines [(2, "#0C1830CC", 0, 2)] xmaximum 366
                    text "[current_date]" size _hud_wea_sz color "#FCEABCE6" outlines [(1, "#0C1830CC", 0, 1)] xmaximum 366

    ## 底部核心对话框容器（1780×326 旧玻璃花房彩窗，旁白轻度提透 0.84 不跳框）
    window:
        id "window"
        xalign 0.5
        yalign 1.0
        yoffset -18
        xsize 1780
        ysize 326
        background (Transform("gui/textbox/textbox_base.png", alpha=0.84) if _is_narration else "gui/textbox/textbox_base.png")

        ## 角落动态呼吸棱镜星芒装饰
        add Transform("gui/textbox/prism_sparkle.png", zoom=0.64) at prism_twinkle:
            xpos 1716
            ypos 272
        add Transform("gui/textbox/prism_sparkle.png", zoom=0.56) at prism_twinkle_slow:
            xpos 872
            ypos 28

        ## 无边框渐变角色名签 + 边缘四向羽化磨砂光带 + 悬浮角色无框微标（旁白自动隐藏）
        if not _is_narration:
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

            ## 角色专属细丝带竖签（4px 宽，位于文本区左侧 18px 处，微光呼吸）
            add Solid(_accent_color, xsize=4, ysize=(132 if _is_bilingual else 96)) at say_ribbon_glow:
                xpos (164 if _is_bilingual else 202)
                ypos (102 if _is_bilingual else 114)

        ## 严格防超框对话安全文字区（光学悬挂引号：rest_indent + 负 xoffset 实现精确 -0.52*sz 左探且 0 裁剪）
        if _is_bilingual:
            $ _ja_hang = int(round(_ja_sz * 0.52)) if (not _is_narration and _has_leading_quote(_ja_line)) else 0
            $ _zh_hang = int(round(_zh_sz * 0.52)) if (not _is_narration and _has_leading_quote(_zh_line)) else 0
            fixed:
                xpos 186
                ypos 50
                xsize 1320
                ysize 256

                vbox:
                    xsize 1320
                    yfit True
                    ymaximum 256
                    yalign 0.46
                    spacing _bi_gap
                    shiomi_line what _ja_line id "what":
                        font gui.text_font
                        size _ja_sz
                        color _primary_color
                        first_indent 0
                        rest_indent _ja_hang
                        xoffset -_ja_hang
                        xmaximum (1320 + _ja_hang)
                        line_spacing _ja_ls
                        outlines [(2, "#0B162CD8", 0, 2)]
                    text _zh_line:
                        font gui.text_font
                        size _zh_sz
                        color _secondary_color
                        first_indent 0
                        rest_indent _zh_hang
                        xoffset -_zh_hang
                        xmaximum (1320 + _zh_hang)
                        line_spacing _zh_ls
                        outlines [(2, "#0B162CCC", 0, 2)]
        else:
            $ _mono_text = _ja_line if persistent.text_mode == "ja" else _zh_line
            $ _mono_hang = int(round(_m_sz * 0.52)) if (not _is_narration and _has_leading_quote(_mono_text)) else 0
            fixed:
                xpos 224
                ypos 50
                xsize 1244
                ysize 256

                vbox:
                    xsize 1244
                    yfit True
                    ymaximum 256
                    yalign 0.44
                    shiomi_line what _mono_text id "what":
                        font gui.text_font
                        size _m_sz
                        color _primary_color
                        first_indent 0
                        rest_indent _mono_hang
                        xoffset -_mono_hang
                        xmaximum (1244 + _mono_hang)
                        ymaximum 256
                        line_spacing _m_ls
                        outlines [(2, "#0B162CD8", 0, 2)]

        ## 随角色变色的琉璃星芒等待光标（CTC，DejaVuSans 确保全平台矢量清晰渲染）
        if _is_narration:
            text "◦":
                font "DejaVuSans.ttf"
                xpos 1584
                ypos 248
                size 24
                color "#A8D0F4CC"
                outlines [(1, "#0B162CAA", 0, 0)]
                at say_ctc_breathe
        else:
            text "✦":
                font "DejaVuSans.ttf"
                xpos 1584
                ypos 248
                size 26
                color _accent_color
                outlines [(2, "#0B162CCC", 0, 0)]
                at say_ctc_breathe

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
        $ _readonly = reader_previewing()
        frame:
            xpos 664
            xoffset (312 if _readonly else 0)
            ypos -68
            xsize (700 if _readonly else 1012)
            ysize 78
            background Frame("gui/quick_mist_band.png", 36, 12, 36, 12)
            padding (24, 4, 24, 4)

            hbox:
                xalign 0.5
                yalign 0.5
                spacing 6

                if not _readonly:
                    button:
                        style "quick_icon_button"
                        idle_foreground Transform("gui/textbox/windchime_charm_small.png", zoom=0.52, xalign=0.5, ypos=4)
                        hover_foreground Transform("gui/textbox/windchime_charm_small.png", zoom=0.56, xalign=0.5, ypos=3)
                        action Function(save_favorite_quote, getattr(store, "shiomi_last_say_who", ""), getattr(store, "shiomi_last_say_what", ""))
                        text _("摘录") style "quick_icon_label"

                button:
                    style "quick_icon_button"
                    activate_sound gui.sfx_page
                    idle_foreground Transform("gui/icons/quick_history_idle.png", xzoom=-1.0, zoom=0.50, xalign=0.5, ypos=4)
                    hover_foreground Transform("gui/icons/quick_history_hover.png", xzoom=-1.0, zoom=0.50, xalign=0.5, ypos=4)
                    action Rollback()
                    text _("回退") style "quick_icon_label"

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

                if not _readonly:
                    button:
                        id "reader_quicksave"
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
    xsize 98
    ysize 68
    background None
    hover_background Solid("#E9C88B2A")
    selected_background Solid("#F29AB838")
    padding (4, 2, 4, 2)

style quick_icon_label:
    font gui.bold_text_font
    size 23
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

    if _reading.blocked:
        add "bg title_seabreeze"
        use reading_records
    else:
        use reader_title_menu

screen reader_title_menu():
    on "show" action [Function(_shiomi_sync_pillarbox_color), Function(ota_hotpatch_mark_verified), Function(ota_maybe_auto_check)]
    timer 0.45 repeat True action Function(ota_poll_ui_tick, _update_screens=False)

    ## 60fps 动态主界面壁纸（通过 hp_resolve_asset 确保热补丁与内置资产均可安全加载，绝不报错）
    $ _lm_bg = hp_resolve_asset("gui/live_menu/bg_title_no_tram.webp")
    $ _lm_sea_a = hp_resolve_asset("gui/live_menu/sea_shimmer_a.webp")
    $ _lm_sea_b = hp_resolve_asset("gui/live_menu/sea_shimmer_b.webp")
    $ _lm_tram = hp_resolve_asset("gui/live_menu/tram_sprite.webp")
    $ _lm_hill = hp_resolve_asset("gui/live_menu/hill_foreground_mask.webp")
    $ _lm_chime = hp_resolve_asset("gui/live_menu/windchime_glint.webp")
    $ _lm_prism = hp_resolve_asset("gui/live_menu/prism_shimmer.webp")
    $ _lm_petals = hp_resolve_asset("gui/live_menu/breeze_petals.webp")
    if _lm_bg and _lm_sea_a and _lm_sea_b and _lm_tram and _lm_hill and _lm_chime and _lm_prism and _lm_petals:
        fixed at main_menu_ken_burns:
            xsize 1920
            ysize 1080
            add _lm_bg
            add _lm_sea_a at live_sea_shimmer_a
            add _lm_sea_b at live_sea_shimmer_b
            add _lm_tram at live_tram_loop
            add _lm_hill pos (520, 650)
            add _lm_chime at live_windchime_glint
            add _lm_prism at live_prism_drift
            add _lm_petals at live_petal_drift_1
            add _lm_petals at live_petal_drift_2
    elif renpy.has_image("bg title_seabreeze", exact=True):
        add "bg title_seabreeze" at main_menu_ken_burns
    else:
        add Solid("#0B1626")

    if persistent.fx_particles:
        add "shinkai_bokeh_field"
        add "summer_petals_drift"

    ## 左上黄金晴空区：纯中文+日文剧场版大片名 + 立体小风铃 + 「夏・汐見」红印章
    add "gui/title_logo.png" at title_logo_enter:
        xpos 54
        ypos 40

    ## 1号实物：续写夏风（置顶方便直接续看最新自动检查点 1-1 或追更断点！）
    $ _cont_action = get_main_menu_continue_action()
    imagebutton at collage_item_anim(tilt=-3.2, delay=0.14):
        xpos 232
        ypos 435
        idle "gui/menu_collage/btn_continue_idle.png"
        hover "gui/menu_collage/btn_continue_hover.png"
        insensitive Transform("gui/menu_collage/btn_continue_idle.png", alpha=0.52)
        hover_sound gui.sfx_hover
        activate_sound gui.sfx_load
        id "home_resume"
        action _cont_action

    ## 2号主角：开启盛夏（纯中文）
    imagebutton at collage_start_anim:
        xpos 291
        ypos 560
        idle "gui/menu_collage/btn_start_idle.png"
        hover "gui/menu_collage/btn_start_hover.png"
        hover_sound gui.sfx_hover
        activate_sound gui.sfx_confirm
        id "home_start"
        action (Confirm("重新开始共通篇？这会替换共通篇位置，其他路线、收藏与连载不变。", Start()) if _reading.db and _reading.db.data["routes"].get("main") else Start())

    ## 3号实物：拾光记忆 · 明信片读档
    imagebutton at collage_item_anim(tilt=2.8, delay=0.30):
        xpos 282
        ypos 700
        idle "gui/menu_collage/btn_load_idle.png"
        hover "gui/menu_collage/btn_load_hover.png"
        hover_sound gui.sfx_hover
        activate_sound gui.sfx_click
        id "home_load"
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

    ## 右下醒目大按钮 0：汐见手账（四季印章 / 押花书签 / 角色与书单 / 汐见日历）
    $ _j_summary = get_shiomi_journal_data()
    $ _j_st_cnt = _j_summary["stamps_unlocked"]
    $ _j_bm_cnt = _j_summary["bookmarks_unlocked"]
    button at epilogue_card_anim:
        xalign 1.0
        xoffset -44
        yalign 1.0
        yoffset -320
        xsize 420
        ysize 92
        background Frame("gui/prefs_card.png", 28, 22, 28, 22)
        idle_background Frame("gui/prefs_card.png", 28, 22, 28, 22)
        hover_background Frame("gui/pref_tab_hover.png", 24, 14, 24, 14)
        padding (28, 12, 24, 12)
        hover_sound gui.sfx_hover
        activate_sound gui.sfx_page
        action ShowMenu("shiomi_journal")

        hbox:
            xfill True
            yalign 0.5
            spacing 16
            add Transform("gui/textbox/windchime_charm_small.png", zoom=0.72) yalign 0.5
            vbox:
                yalign 0.5
                spacing 4
                text _("汐见手账") font gui.name_text_font size 30 color "#FCEABC" outlines [(2, "#0C1830CC", 0, 2)]
                text "印章 [_j_st_cnt]/4  ·  书签 [_j_bm_cnt]/8  ·  陪伴日签" font gui.bold_text_font size 19 color "#DCEEFF" outlines [(1, "#0C1830AA", 0, 1)]

    ## 右下醒目大按钮 1：追更更新（纯中文拼贴卡片，一按直达可视化更新与本体升级！）
    $ _ota_badge = ota_update_badge_count()
    button at epilogue_card_anim:
        xalign 1.0
        xoffset -44
        yalign 1.0
        yoffset -208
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
                text (_("发现 [_ota_badge] 项新内容 · 点击同步") if _ota_badge > 0 else _("连载剧场 · 在线升级")) font gui.bold_text_font size 19 color ("#FFC6DA" if _ota_badge > 0 else "#DCEEFF") outlines [(1, "#0C1830AA", 0, 1)]

            if _ota_badge > 0:
                frame:
                    xalign 1.0
                    yalign 0.0
                    xoffset 4
                    yoffset -4
                    background Solid("#DC4A78EE")
                    padding (14, 4, 14, 4)
                    text _("新集") font gui.bold_text_font size 19 color "#FFFFFF"

    ## 右下醒目大按钮 2：终章彩蛋 · 盛夏微光（100% 纯中文）
    $ _ep_unlocked = all_routes_cleared()
    button at epilogue_card_anim:
        xalign 1.0
        xoffset -44
        yalign 1.0
        yoffset -102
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
            text _("终章彩蛋 · 盛夏微光") font gui.name_text_font size 25 color ("#FCEABC" if _ep_unlocked else "#D2E6FA") outlines [(2, "#0C1830CC", 0, 1)]
            text (_("点击进入终章真结局") if _ep_unlocked else _("全通四位女主后点亮解锁")) font gui.interface_text_font size 19 color ("#FFC6DA" if _ep_unlocked else "#B6D2EE") outlines [(1, "#0C1830AA", 0, 1)]

    ## 右下大字底栏：系统设置 / 关于汐见 / 告别盛夏（留足安全边距，单行不折行）
    frame:
        xalign 1.0
        xoffset -40
        yalign 1.0
        yoffset -20
        xsize 636
        ysize 68
        background Frame("gui/menu_collage/footer_mist.png", 36, 12, 36, 12)
        padding (24, 4, 24, 4)
        hbox:
            xalign 0.5
            yalign 0.5
            spacing 22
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
    layout "nobreak"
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
        ypos 124
        spacing 10

        if not main_menu:
            textbutton _("阅读历史") action ShowMenu("history")
            textbutton _("保存进度") action ShowMenu("save") sensitive (not reader_previewing())

        textbutton _("读取进度") action ShowMenu("load") sensitive (not reader_previewing())
        textbutton _("夏日画册") action ShowMenu("gallery")
        textbutton _("风铃音盒") action ShowMenu("music_room")
        textbutton _("汐见手账") action ShowMenu("shiomi_journal")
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
    ysize 62
    background Frame("gui/menu_btn_idle.png", 26, 12, 32, 12)
    idle_background Frame("gui/menu_btn_idle.png", 26, 12, 32, 12)
    hover_background Frame("gui/menu_btn_hover.png", 26, 12, 32, 12)
    selected_background Frame("gui/menu_btn_hover.png", 26, 12, 32, 12)
    hover_sound gui.sfx_hover
    activate_sound gui.sfx_tab
    padding (32, 8, 28, 8)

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
    key "K_AC_BACK" action Return()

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
    if main_menu and _reading.db:
        hbox:
            xpos 1424
            ypos 38
            spacing 16
            button:
                id "reader_records_open"
                style "prefs_flat_tab"
                xsize 190
                ysize 66
                action Show("reading_records")
                text _("续读记录") style "prefs_flat_tab_text" align (0.5, 0.5)
            button:
                id "reader_backup_open"
                style "prefs_flat_tab"
                xsize 190
                ysize 66
                action Show("prefs_maintenance_modal")
                text _("存档备份") style "prefs_flat_tab_text" align (0.5, 0.5)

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
                            action (reader_slot_action(slot, False) if _cp_has_save else Notify(_("尚未生成自动检查点，进入故事后会自动记录最新进度")))
                        else:
                            action reader_slot_action(slot, is_save)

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
                            key "save_delete" action (FileDelete(slot) if not reader_previewing() and not _reading.blocked else None)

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

            ## 顶部 3 大清爽分页
            hbox:
                spacing 20
                textbutton _("阅读与文字"):
                    style "prefs_top_tab"
                    action SetVariable("ui_pref_tab", "text")
                    selected (ui_pref_tab == "text")
                textbutton _("声音与配音"):
                    style "prefs_top_tab"
                    action SetVariable("ui_pref_tab", "audio")
                    selected (ui_pref_tab == "audio")
                textbutton _("画面与演出"):
                    style "prefs_top_tab"
                    action SetVariable("ui_pref_tab", "display")
                    selected (ui_pref_tab == "display")

            ## 主设置玻璃大面板
            frame:
                style "prefs_main_panel"

                if ui_pref_tab == "text":
                    vbox:
                        spacing 24
                        xfill True

                        ## 1) 语言
                        vbox:
                            spacing 12
                            text _("语言") style "prefs_section_title"
                            hbox:
                                spacing 20
                                textbutton _("日文 + 中文"):
                                    style "prefs_flat_tab"
                                    xsize 434
                                    action [SetField(persistent, "text_mode", "bilingual"), Function(renpy.save_persistent), Function(reset_preview_pos)]
                                    selected (persistent.text_mode == "bilingual")
                                textbutton _("仅中文"):
                                    style "prefs_flat_tab"
                                    xsize 434
                                    action [SetField(persistent, "text_mode", "zh"), Function(renpy.save_persistent), Function(reset_preview_pos)]
                                    selected (persistent.text_mode == "zh")
                                textbutton _("仅日文"):
                                    style "prefs_flat_tab"
                                    xsize 434
                                    action [SetField(persistent, "text_mode", "ja"), Function(renpy.save_persistent), Function(reset_preview_pos)]
                                    selected (persistent.text_mode == "ja")

                        ## 2) 字号
                        vbox:
                            spacing 12
                            text _("字号") style "prefs_section_title"
                            hbox:
                                spacing 20
                                for _flbl, _fval in FONT_SCALE_PRESETS:
                                    textbutton _flbl:
                                        style "prefs_flat_tab"
                                        xsize 320
                                        action [SetField(persistent, "font_scale", _fval), Function(renpy.save_persistent), Function(reset_preview_pos)]
                                        selected is_font_preset_selected(_fval)

                        ## 3) 打字速度 & 自动速度
                        hbox:
                            spacing 48
                            vbox:
                                spacing 10
                                text _("打字速度") style "prefs_item_label"
                                bar value Preference("text speed") xsize 640 released Function(play_ui_sfx, "slider")
                            vbox:
                                spacing 10
                                text _("自动速度") style "prefs_item_label"
                                bar value Preference("auto-forward time") xsize 640 released Function(play_ui_sfx, "slider")

                        ## 4) 预览
                        $ _pja, _pzh = split_bilingual(store.preview_sample_raw)
                        $ _prev_ja_sz = fs(30, 22, 42)
                        $ _prev_zh_sz = fs(25, 19, 35)
                        $ _prev_mono_sz = fs(33, 24, 46)
                        $ _prev_ls = 5 if float(persistent.font_scale or 1.15) < 1.30 else 3
                        vbox:
                            spacing 10
                            hbox:
                                xfill True
                                text _("预览") style "prefs_section_title"
                                textbutton _("重播"):
                                    style "prefs_flat_tab"
                                    xsize 140
                                    ysize 46
                                    xalign 1.0
                                    action Function(reset_preview_pos)

                            frame:
                                background Solid("#0A162CD8")
                                xsize 1344
                                yminimum 220
                                padding (32, 18, 32, 18)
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
                        spacing 36
                        xfill True

                        vbox:
                            spacing 12
                            text _("总音量") style "prefs_item_label"
                            bar value Preference("main volume") xsize 1320 released Function(play_ui_sfx, "slider")

                        vbox:
                            spacing 12
                            text _("音乐") style "prefs_item_label"
                            bar value Preference("music volume") xsize 1320 released Function(play_ui_sfx, "slider")

                        vbox:
                            spacing 12
                            text _("音效") style "prefs_item_label"
                            bar value Preference("sound volume") xsize 1320 released Function(play_ui_sfx, "slider")

                        vbox:
                            spacing 12
                            text _("配音") style "prefs_item_label"
                            bar value Preference("voice volume") xsize 1320 released Function(play_ui_sfx, "slider")

                        null height 8

                        hbox:
                            spacing 28
                            textbutton _("静音"):
                                style "prefs_flat_tab"
                                xsize 320
                                ysize 72
                                action Preference("all mute", "toggle")
                            textbutton _("♪ 试听"):
                                style "ota_play_btn"
                                xsize 320
                                ysize 72
                                activate_sound None
                                action Function(audition_ui_or_voice)

                else:
                    vbox:
                        spacing 24
                        xfill True

                        ## 1) 画面 / 边栏
                        if renpy.variant("pc") or renpy.variant("web"):
                            hbox:
                                spacing 24
                                text _("画面") style "prefs_item_label" xminimum 130 yalign 0.5
                                textbutton _("窗口") style "prefs_flat_tab" xsize 260 ysize 62 action Preference("display", "window")
                                textbutton _("全屏") style "prefs_flat_tab" xsize 260 ysize 62 action Preference("display", "fullscreen")
                        else:
                            hbox:
                                spacing 24
                                text _("边栏") style "prefs_item_label" xminimum 130 yalign 0.5
                                textbutton _("深海") style "prefs_flat_tab" xsize 260 ysize 62 action Function(apply_mobile_pillarbox_style, "ocean") selected (str(getattr(persistent, "mobile_pillarbox_style", "ocean") or "ocean") != "cinema")
                                textbutton _("纯黑") style "prefs_flat_tab" xsize 260 ysize 62 action Function(apply_mobile_pillarbox_style, "cinema") selected (str(getattr(persistent, "mobile_pillarbox_style", "ocean") or "ocean") == "cinema")

                        ## 2) 护眼
                        hbox:
                            spacing 24
                            text _("护眼") style "prefs_item_label" xminimum 130 yalign 0.5
                            textbutton _("关"):
                                style "prefs_flat_tab"
                                xsize 200
                                ysize 62
                                action Function(set_night_eye_care, 0)
                                selected (int(getattr(persistent, "night_eye_care", 0) or 0) == 0)
                            textbutton _("暖光"):
                                style "prefs_flat_tab"
                                xsize 200
                                ysize 62
                                action Function(set_night_eye_care, 1)
                                selected (int(getattr(persistent, "night_eye_care", 0) or 0) == 1)
                            textbutton _("暗光"):
                                style "prefs_flat_tab"
                                xsize 200
                                ysize 62
                                action Function(set_night_eye_care, 2)
                                selected (int(getattr(persistent, "night_eye_care", 0) or 0) == 2)

                        ## 3) 演出与快进
                        hbox:
                            spacing 24
                            text _("演出") style "prefs_item_label" xminimum 130 yalign 0.5
                            textbutton _("粒子特效"):
                                style "prefs_flat_tab"
                                xsize 260
                                ysize 62
                                action [ToggleField(persistent, "fx_particles"), Function(renpy.save_persistent)]
                                selected persistent.fx_particles
                            textbutton _("跳过未读"):
                                style "prefs_flat_tab"
                                xsize 260
                                ysize 62
                                action Preference("skip", "toggle")
                            textbutton _("跳过转场"):
                                style "prefs_flat_tab"
                                xsize 260
                                ysize 62
                                action InvertSelected(Preference("transitions", "toggle"))

                        ## 4) 挂件
                        hbox:
                            spacing 24
                            text _("挂件") style "prefs_item_label" xminimum 130 yalign 0.5
                            textbutton _("日期水签"):
                                style "prefs_flat_tab"
                                xsize 260
                                ysize 62
                                action ToggleVariable("show_hud_ribbon")
                                selected show_hud_ribbon
                            textbutton _("陪伴日签"):
                                style "prefs_flat_tab"
                                xsize 260
                                ysize 62
                                action [ToggleField(persistent, "show_kaoyan_note"), Function(renpy.save_persistent)]
                                selected persistent.show_kaoyan_note

                        ## 5) 自动追更
                        hbox:
                            spacing 24
                            text _("更新") style "prefs_item_label" xminimum 130 yalign 0.5
                            textbutton ("自动下载  开" if getattr(persistent, "ota_auto_download_episodes", True) else "自动下载  关"):
                                style "prefs_flat_tab"
                                xsize 260
                                ysize 62
                                action Function(ota_toggle_auto_download)
                                selected bool(getattr(persistent, "ota_auto_download_episodes", True))
                            textbutton ("仅 Wi-Fi  开" if getattr(persistent, "ota_wifi_only", True) else "仅 Wi-Fi  关"):
                                style "prefs_flat_tab"
                                xsize 260
                                ysize 62
                                action Function(ota_toggle_wifi_only)
                                selected bool(getattr(persistent, "ota_wifi_only", True))

                        null height 8

                        ## 6) 追更剧场 & 存档备份
                        hbox:
                            spacing 24
                            textbutton _("追更剧场"):
                                style "ota_play_btn"
                                xsize 650
                                ysize 72
                                activate_sound gui.sfx_confirm
                                action ShowMenu("ota_theater")
                            textbutton _("存档备份"):
                                style "prefs_flat_tab"
                                xsize 650
                                ysize 72
                                action Show("prefs_maintenance_modal")

screen prefs_maintenance_modal():
    modal True
    zorder 185
    key "game_menu" action Hide("prefs_maintenance_modal")
    key "K_AC_BACK" action Hide("prefs_maintenance_modal")
    add Solid("#060D1ACC")
    $ _backup_date = reader_backup_time()
    $ _export = Function(ota_export_saves_backup)
    $ _can_restore = bool(main_menu and _backup_date and not ota_is_busy() and not _reading.pending)
    $ _button_h = 84 if renpy.mobile else 66
    if renpy.android and _reading.document_pending:
        timer 0.3 repeat True action Function(reader_finish_file, _update_screens=False)
    frame:
        background Frame("gui/prefs_card.png", 36, 36, 36, 36)
        xalign 0.5
        yalign 0.5
        xsize 860
        padding (44, 36, 44, 36)

        vbox:
            spacing 24
            xfill True

            hbox:
                xfill True
                text _("存档备份") style "prefs_section_title"
                textbutton _("关闭"):
                    style "prefs_flat_tab"
                    xsize 140
                    ysize (74 if renpy.mobile else 52)
                    xalign 1.0
                    action Hide("prefs_maintenance_modal")

            if _backup_date:
                text ("上次备份  " + _backup_date) size 24 color "#CDE6FF" xalign 0.5 substitute False
            hbox:
                spacing 20
                button:
                    id "backup_export"
                    style "prefs_flat_tab"
                    xsize 376
                    ysize _button_h
                    action (Confirm("将替换上次导出的备份文件。游戏内进度保持不变，继续吗？", _export) if _backup_date else _export)
                    sensitive not _reading.document_pending
                    text ("备份到本机" if renpy.android else "导出备份") style "prefs_flat_tab_text" align (0.5, 0.5)
                button:
                    id "backup_restore"
                    style "prefs_flat_tab"
                    xsize 376
                    ysize _button_h
                    sensitive _can_restore and not _reading.document_pending
                    action Function(reader_request_restore)
                    text ("恢复本机备份" if renpy.android else "导入恢复") style "prefs_flat_tab_text" align (0.5, 0.5)
            if renpy.android:
                text "换机前可另存阅读记录。手动档、设置和摘录只留在本机。" size 24 color "#CDE6FF" xalign 0.5
                hbox:
                    spacing 20
                    textbutton "另存到文件" style "prefs_flat_tab" xsize 376 ysize _button_h sensitive reader_file_ready() action Function(reader_open_file, True)
                    textbutton "从文件取回" style "prefs_flat_tab" xsize 376 ysize _button_h sensitive reader_file_ready() action Function(reader_open_file, False)
            if not main_menu or ota_is_busy():
                text "回到主界面并等待下载结束后，可恢复备份。" size 24 color "#CDE6FF" xalign 0.5

            textbutton _("诊断日志"):
                style "prefs_flat_tab"
                xsize 772
                ysize _button_h
                action Function(ota_export_diagnostics)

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
                    $ show_src = _resolve_image_asset(cg_img, "gui/main_menu_bg.png") if not cg_img.endswith((".webp", ".png")) else (cg_img if renpy.loadable(cg_img) else "gui/main_menu_bg.png")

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

    $ _sleep_rem = get_music_sleep_remaining_minutes()

    use game_menu(_("风铃音盒"), scroll="viewport"):
        vbox:
            spacing 18
            xsize 1408

            ## 顶部正在播放状态琉璃乐谱条 + 睡眠定时 + 停止按钮（100% 纯中文）
            frame:
                background Frame("gui/prefs_card.png", 36, 36, 36, 36)
                padding (34, 18, 34, 18)
                xsize 1400
                vbox:
                    spacing 14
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
                            action [Function(set_music_sleep_timer, 0), Stop("music", fadeout=0.6)]

                    hbox:
                        spacing 14
                        yalign 0.5
                        text _("睡眠定时：") font gui.bold_text_font size 23 color "#FCEABC" yalign 0.5
                        textbutton _("关闭"):
                            style "ota_route_btn"
                            xsize 140
                            action Function(set_music_sleep_timer, 0)
                            selected (_sleep_rem <= 0)
                        textbutton _("15 分钟"):
                            style "ota_route_btn"
                            xsize 160
                            action Function(set_music_sleep_timer, 15)
                            selected (_sleep_rem > 0 and music_sleep_minutes == 15)
                        textbutton _("30 分钟"):
                            style "ota_route_btn"
                            xsize 160
                            action Function(set_music_sleep_timer, 30)
                            selected (_sleep_rem > 0 and music_sleep_minutes == 30)
                        if _sleep_rem > 0:
                            text "将在约 [_sleep_rem] 分钟后温柔淡出停止（切页仍有效）" size 21 color "#98E6C4" yalign 0.5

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

## ---------------------------------------------------------------------------
## 10.45 睡前柔光护眼全局叠加层 (night_eye_care_overlay) 与前情提要卡 (ota_recap_card)
## ---------------------------------------------------------------------------

screen night_eye_care_overlay():
    zorder 900
    modal bool(_reading.pending and not renpy.get_screen("reader_retry"))
    # 从游戏菜单保存失败时，没有正在等待的 call_screen，也必须先处理失败的那一次。
    if _reading.pending and not renpy.get_screen("reader_retry"):
        use reader_retry(overlay=True)
    if not _reading.db and not _reading.blocked:
        timer 5.0 repeat True action Function(check_music_sleep_timer, _update_screens=False)
    if not _reading.pending and reader_previewing() and store.ota_in_episode and not main_menu and not renpy.get_screen("ota_recap_card") and not renpy.get_screen("ota_episode_endcard"):
        $ _return_name = reader_replay_back()
        $ _preview_title = reader_preview_name()[:-1] + reader_number(store.ota_active_ep_id)
        textbutton "[_preview_title]   ·   [_return_name]":
            style "reader_return"
            align (0.5, 0.035)
            action reader_go_back()
    $ _nec = int(getattr(persistent, "night_eye_care", 0) or 0)
    if _nec == 1:
        add Solid("#FFB85C24")
    elif _nec == 2:
        add Solid("#060C1866")

screen ota_recap_card(title="", recap_lines=None):
    modal True
    zorder 195

    if reader_previewing():
        key "K_AC_BACK" action reader_go_back()
    $ _rlines = list(recap_lines or [])[:3]
    $ _episode_label = reader_number(store.ota_active_ep_id)
    $ _entry_verb = reader_preview_name()[:-1] if reader_previewing() else "阅读"
    $ _begin_label = _entry_verb + _episode_label

    if reader_previewing():
        add Solid("#071122E8")
    else:
        button:
            id "reader_enter_action"
            xfill True
            yfill True
            background Solid("#071122E8")
            activate_sound gui.sfx_page
            action Return(True)

    frame:
        xalign 0.5
        yalign 0.5
        xsize 1180
        background Frame("gui/prefs_card.png", 36, 36, 36, 36)
        padding (56, 44, 56, 44)
        vbox:
            spacing 22
            xfill True
            text _("上集前情提要 · 汐见手账速览") font gui.bold_text_font size 24 color "#A8DAFF" xalign 0.5
            text title substitute False font gui.title_text_font size 42 color "#FCEABC" xalign 0.5 outlines [(2, "#0B162CD8", 0, 2)]

            frame:
                background Solid("#0D1E38CC")
                padding (36, 26, 36, 26)
                xfill True
                vbox:
                    spacing 16
                    for _idx, _line in enumerate(_rlines):
                        text ("◆  " + _line) substitute False font gui.text_font size 28 color "#FFF8EE" xmaximum 990 line_spacing 7

            if reader_previewing():
                text "可以放心试选。这里的选择不会改变你的正式记录。" font gui.text_font size 25 color "#D0E5FA" xalign 0.5
                hbox:
                    xalign 0.5
                    spacing 28
                    button:
                        id "reader_return_action"
                        style "prefs_flat_tab"
                        xsize 382
                        ysize (108 if renpy.mobile else 86)
                        action reader_go_back()
                        text reader_replay_back() style "prefs_flat_tab_text" align (0.5, 0.5)
                    button:
                        id "reader_enter_action"
                        style "ota_watch_btn"
                        xsize 468
                        ysize (108 if renpy.mobile else 86)
                        action Return(True)
                        text _begin_label style "ota_watch_btn_text" align (0.5, 0.5)
            else:
                text _("轻点屏幕任意处，立即进入本集正片") font gui.bold_text_font size 26 color "#FFD6E8" xalign 0.5

## ---------------------------------------------------------------------------
## 10.5 「汐见手账」陪伴收集页 (shiomi_journal) — 5 大纯中文分页
## ---------------------------------------------------------------------------

screen shiomi_journal():
    tag menu

    $ _jd = get_shiomi_journal_data()
    $ _st_cnt = _jd["stamps_unlocked"]
    $ _bm_cnt = _jd["bookmarks_unlocked"]
    $ _fav_quotes = list(persistent.favorite_quotes or [])
    $ _fq_cnt = len(_fav_quotes)

    use game_menu(_("汐见手账 · 陪伴与收集")):
        vbox:
            spacing 18
            xsize 1424

            ## 顶部 5 个大号纯中文分页按钮
            hbox:
                spacing 12
                textbutton _("四季印章 [_st_cnt]/4"):
                    style "journal_top_tab"
                    action SetVariable("ui_journal_tab", "stamps")
                    selected (ui_journal_tab == "stamps")
                textbutton _("押花书签 [_bm_cnt]/8"):
                    style "journal_top_tab"
                    action SetVariable("ui_journal_tab", "bookmarks")
                    selected (ui_journal_tab == "bookmarks")
                textbutton _("角色与书单"):
                    style "journal_top_tab"
                    action SetVariable("ui_journal_tab", "heroines")
                    selected (ui_journal_tab == "heroines")
                textbutton _("汐见日历"):
                    style "journal_top_tab"
                    action SetVariable("ui_journal_tab", "calendar")
                    selected (ui_journal_tab == "calendar")
                textbutton _("心动摘录 [_fq_cnt]"):
                    style "journal_top_tab"
                    action SetVariable("ui_journal_tab", "quotes")
                    selected (ui_journal_tab == "quotes")

            ## 主手账深海琉璃面板
            frame:
                style "prefs_main_panel"
                xsize 1424
                ysize 828
                padding (36, 26, 36, 26)

                if ui_journal_tab == "stamps":
                    vbox:
                        spacing 18
                        xfill True

                        hbox:
                            xfill True
                            yalign 0.5
                            text _("汐见临海电车 · 四季印章格") style "prefs_section_title"
                            text "已点亮 [_st_cnt] / 4 枚四季印章" font gui.bold_text_font size 24 color "#A8DAFF" xalign 1.0 yalign 0.5

                        text _("跟随故事与追更连载的脚步，依次点亮春夏秋冬四枚临海电车纪念印章。") size 23 color "#CFE4FA"

                        grid 2 2:
                            spacing 22
                            xfill True

                            for _st in _jd["stamps"]:
                                $ _st_on = bool(_st["unlocked"])
                                $ _st_season = _st["season"]
                                $ _st_title = _st["title"]
                                $ _st_station = _st["station"]
                                $ _st_desc = _st["desc"]
                                $ _st_hint = _st["unlock_hint"]
                                $ _st_accent = _st["accent"]

                                frame:
                                    background (Solid("#132A4EDB") if _st_on else Solid("#0B162AC8"))
                                    xsize 664
                                    ysize 312
                                    padding (28, 22, 28, 22)
                                    vbox:
                                        spacing 12
                                        xfill True

                                        hbox:
                                            xfill True
                                            yalign 0.5
                                            frame:
                                                background (Solid("#1E467AE8") if _st_on else Solid("#15243ECC"))
                                                padding (14, 5, 14, 5)
                                                text "[_st_season]" font gui.bold_text_font size 22 color (_st_accent if _st_on else "#8AA6C8")
                                            text (_("★ 已点亮") if _st_on else _("◇ 待点亮")) font gui.bold_text_font size 22 color ("#98E6C4" if _st_on else "#8AA6C8") xalign 1.0 yalign 0.5

                                        text "[_st_title]" font gui.name_text_font size 34 color ("#FCEABC" if _st_on else "#9AB4D2")
                                        text "[_st_station]" font gui.bold_text_font size 22 color (_st_accent if _st_on else "#7E9AB8")

                                        if _st_on:
                                            text "[_st_desc]" size 23 color "#EEF6FF" xmaximum 600 line_spacing 6
                                        else:
                                            text "点亮条件：[_st_hint]" size 22 color "#9CB6D4" xmaximum 600 line_spacing 6

                elif ui_journal_tab == "bookmarks":
                    vbox:
                        spacing 16
                        xfill True

                        hbox:
                            xfill True
                            yalign 0.5
                            text _("记忆押花书签 · 收集墙（7 枚常规 + 1 枚特别纪念笺）") style "prefs_section_title"
                            text "已收藏 [_bm_cnt] / 8 枚" font gui.bold_text_font size 24 color "#FCEABC" xalign 1.0 yalign 0.5

                        viewport:
                            xsize 1352
                            ysize 706
                            scrollbars "vertical"
                            mousewheel True
                            draggable True
                            pagekeys True

                            vpgrid:
                                cols 2
                                spacing 18
                                xsize 1326

                                for _bm in _jd["bookmarks"]:
                                    $ _bm_on = bool(_bm["unlocked"])
                                    $ _bm_sp = bool(_bm["special"])
                                    $ _bm_num = _bm["num"]
                                    $ _bm_title = _bm["title"]
                                    $ _bm_poem = _bm["poem"]
                                    $ _bm_origin = _bm["origin"]
                                    $ _bm_hint = _bm["hint"]

                                    frame:
                                        background (Solid("#2A2246E0") if (_bm_on and _bm_sp) else (Solid("#12284AE0") if _bm_on else Solid("#0B162AC2")))
                                        xsize 648
                                        yminimum 216
                                        padding (24, 18, 24, 18)

                                        vbox:
                                            spacing 8
                                            xfill True

                                            hbox:
                                                xfill True
                                                yalign 0.5
                                                frame:
                                                    background (Solid("#6C3B6EE8") if _bm_sp else Solid("#1B3F70E6"))
                                                    padding (12, 4, 12, 4)
                                                    text "[_bm_num]" font gui.bold_text_font size 20 color ("#FFD6EB" if _bm_sp else "#A8DAFF")
                                                text (_("★ 已收藏") if _bm_on else _("☆ 星光预告")) font gui.bold_text_font size 20 color ("#FCEABC" if _bm_on else "#8AA6C8") xalign 1.0 yalign 0.5

                                            if _bm_on:
                                                text "[_bm_title]" font gui.bold_text_font size 28 color "#FFF8EE"
                                                text "[_bm_poem]" size 22 color "#D8ECFF" xmaximum 596 line_spacing 5
                                                text "出处：[_bm_origin]" size 19 color "#FCEABC"
                                            else:
                                                text "？？？ · 未启封的押花书签" font gui.bold_text_font size 26 color "#9AB4D2"
                                                text "淡淡星光在纸页间闪烁，等待与你在汐见町重逢的那一刻。" size 21 color "#8EA8C8" xmaximum 596 line_spacing 5
                                                text "收集线索：[_bm_hint]" size 19 color "#A8C6E4" xmaximum 596

                elif ui_journal_tab == "heroines":
                    vbox:
                        spacing 16
                        xfill True

                        hbox:
                            xfill True
                            yalign 0.5
                            text _("四位女主角 · 心意羁绊与共读书单") style "prefs_section_title"
                            text _("实时同步当前存档好感与通关里程碑") font gui.bold_text_font size 22 color "#A8DAFF" xalign 1.0 yalign 0.5

                        grid 2 2:
                            spacing 20
                            xfill True

                            for _h in _jd["heroines"]:
                                $ _h_name = _h["name"]
                                $ _h_color = _h["color"]
                                $ _h_aff = _h["affection"]
                                $ _h_stage = _h["stage"]
                                $ _h_item = _h["item"]
                                $ _h_book = _h["book"]
                                $ _h_ms = _h["milestone"]
                                $ _h_clr = bool(_h["cleared"])

                                frame:
                                    background Solid("#112648DC")
                                    xsize 664
                                    ysize 336
                                    padding (26, 20, 26, 20)

                                    vbox:
                                        spacing 10
                                        xfill True

                                        hbox:
                                            xfill True
                                            yalign 0.5
                                            spacing 16
                                            add Transform(_h["badge"], zoom=0.86) yalign 0.5
                                            vbox:
                                                spacing 4
                                                hbox:
                                                    spacing 14
                                                    text "[_h_name]" font gui.name_text_font size 32 color _h_color
                                                    if _h_clr:
                                                        text _("★ 已通关") font gui.bold_text_font size 21 color "#FCEABC" yalign 0.5
                                                text "[_h_stage]" font gui.bold_text_font size 22 color "#D8ECFF"
                                            frame:
                                                xalign 1.0
                                                yalign 0.5
                                                background Solid("#1E4474E6")
                                                padding (16, 6, 16, 6)
                                                text "心意 [_h_aff]" font gui.bold_text_font size 23 color "#FCEABC"

                                        text "代表小物：[_h_item]" size 22 color "#EEF6FF" xmaximum 606
                                        text "共读书单：[_h_book]" size 22 color "#B8E2FF" xmaximum 606
                                        frame:
                                            background Solid("#0A172CC4")
                                            padding (16, 10, 16, 10)
                                            xfill True
                                            text "甜蜜里程碑：[_h_ms]" size 21 color ("#FFD6E8" if _h_clr else "#C8E0F8") xmaximum 580

                elif ui_journal_tab == "calendar":
                    ## ④ 汐见日历：上半区故事内世界时间天气 + 下半区温柔不内卷现实考研陪伴日签
                    $ _w_month = _jd["world_month_lbl"]
                    $ _w_date = _jd["world_date"]
                    $ _w_weather = _jd["world_weather"]
                    $ _w_place = _jd["world_place"]
                    $ _ky_cd = _jd["kaoyan"]["countdown"]

                    vbox:
                        spacing 18
                        xfill True

                        ## 上半区：故事内汐见町世界日历
                        frame:
                            background Solid("#122B50E2")
                            padding (28, 20, 28, 20)
                            xfill True
                            vbox:
                                spacing 10
                                hbox:
                                    xfill True
                                    yalign 0.5
                                    text _("汐见町 · 故事内世界日历") font gui.name_text_font size 30 color "#FCEABC"
                                    text "[_w_date]" font gui.bold_text_font size 24 color "#98E6C4" xalign 1.0 yalign 0.5
                                hbox:
                                    spacing 36
                                    text "当前时节：[_w_month]" font gui.bold_text_font size 26 color "#FFF8EE"
                                    text "季节天气：[_w_weather]" size 24 color "#CBE6FF" yalign 0.5
                                text "所在场景：[_w_place]" size 22 color "#A8D0F4"

                        ## 下半区：现实考研陪伴日签（4 位女主每日一句暖心鼓励）
                        hbox:
                            xfill True
                            yalign 0.5
                            vbox:
                                spacing 4
                                text _("现实考研陪伴日签 · 温柔同行不内卷") font gui.name_text_font size 28 color "#FFD6E8"
                                text "[_ky_cd]" font gui.bold_text_font size 22 color "#A8DAFF"
                            textbutton _("换一组暖心鼓励"):
                                style "prefs_flat_tab"
                                xsize 250
                                ysize 56
                                xalign 1.0
                                action Function(cycle_kaoyan_daily_note)

                        grid 2 2:
                            spacing 16
                            xfill True

                            for _hn in _jd["heroine_notes"]:
                                $ _hn_name = _hn["name"]
                                $ _hn_color = _hn["color"]
                                $ _hn_quote = _hn["quote"]

                                frame:
                                    background Solid("#0D1F3AD6")
                                    xsize 664
                                    ysize 212
                                    padding (22, 16, 22, 16)
                                    hbox:
                                        spacing 16
                                        yalign 0.5
                                        add Transform(_hn["badge"], zoom=0.82) yalign 0.5
                                        vbox:
                                            spacing 8
                                            xmaximum 536
                                            text "[_hn_name]" font gui.bold_text_font size 25 color _hn_color
                                            text "「[_hn_quote]」" size 21 color "#EEF6FF" xmaximum 532 line_spacing 5

                else:
                    ## ⑤ 心动摘录：收藏的双语/纯中文心动台词手账（支持随时翻阅与删除）
                    vbox:
                        spacing 16
                        xfill True

                        hbox:
                            xfill True
                            yalign 0.5
                            text _("心动金句摘录本 · 珍藏每一句温柔回响") style "prefs_section_title"
                            text "已摘录 [_fq_cnt] / 200 句" font gui.bold_text_font size 23 color "#FCEABC" xalign 1.0 yalign 0.5

                        viewport:
                            xsize 1352
                            ysize 706
                            scrollbars "vertical"
                            mousewheel True
                            draggable True
                            pagekeys True

                            vbox:
                                spacing 14
                                xsize 1326

                                if not _fav_quotes:
                                    frame:
                                        background Solid("#0D1F3AD6")
                                        padding (36, 32, 36, 32)
                                        xsize 1322
                                        vbox:
                                            spacing 10
                                            text _("心动摘录本目前还是空白的哦") font gui.bold_text_font size 28 color "#FCEABC"
                                            text _("阅读剧情或追更连载时，点击对话框右上快捷栏的「摘录」按钮，即可把打动你的双语台词收进这里。") size 23 color "#CFE4FA" xmaximum 1240
                                else:
                                    for _qi, _qrec in enumerate(_fav_quotes):
                                        $ _q_who = _qrec.get("who", "旁白")
                                        $ _q_ja = _qrec.get("ja", "")
                                        $ _q_zh = _qrec.get("zh", _qrec.get("raw", ""))
                                        $ _q_time = _qrec.get("saved_at", "")
                                        $ _q_ch = _qrec.get("chapter", "")

                                        frame:
                                            background Solid("#112648DC")
                                            padding (26, 18, 24, 18)
                                            xsize 1322
                                            hbox:
                                                xfill True
                                                yalign 0.5
                                                spacing 18
                                                vbox:
                                                    spacing 6
                                                    xmaximum 1080
                                                    hbox:
                                                        spacing 14
                                                        text "[_q_who]" font gui.name_text_font size 26 color "#FCEABC"
                                                        text "[_q_ch]  ·  [_q_time]" size 19 color "#9AC2E8" yalign 0.5
                                                    if _q_ja and _q_ja != _q_zh:
                                                        text "[_q_ja]" size 22 color "#FFFDF8" xmaximum 1070 line_spacing 4
                                                    text "[_q_zh]" size 23 color "#D4E8FF" xmaximum 1070 line_spacing 4
                                                textbutton _("删除"):
                                                    style "ota_route_btn"
                                                    xsize 120
                                                    ysize 50
                                                    xalign 1.0
                                                    yalign 0.5
                                                    action Function(delete_favorite_quote, _qi)

style journal_top_tab is button:
    xsize 274
    ysize 68
    background Frame("gui/pref_tab_idle.png", 16, 10, 16, 10)
    idle_background Frame("gui/pref_tab_idle.png", 16, 10, 16, 10)
    hover_background Frame("gui/pref_tab_hover.png", 16, 10, 16, 10)
    selected_background Frame("gui/pref_tab_selected.png", 16, 10, 16, 10)
    hover_sound gui.sfx_hover
    activate_sound gui.sfx_tab
    padding (10, 8, 10, 8)

style journal_top_tab_text:
    font gui.bold_text_font
    size 26
    xalign 0.5
    yalign 0.5
    idle_color "#C8E0F8"
    hover_color "#FFF8EE"
    selected_color "#FFFFFF"

## ---------------------------------------------------------------------------
## 10.6 追更剧场与在线升级界面 (ota_theater) — 4 页签 + 按月筛选 + 美术扩展包 + 可选语音包
## ---------------------------------------------------------------------------

screen ota_theater():
    tag menu

    on "show" action [Function(ota_hotpatch_mark_verified), Function(ota_maybe_auto_check)]
    timer 0.15 repeat True action Function(ota_poll_ui_tick, _update_screens=False)

    $ _snap = ota_snapshot()
    $ _months = ota_get_months()
    $ _valid_mkeys = [m["key"] for m in _months]
    $ _active_month = ui_ota_month if ui_ota_month in _valid_mkeys else "all"
    $ _raw_catalog = ota_get_filtered_catalog(_active_month)
    $ _next_id = reader_home(True).get("id", "") if _reading.db and not _reading.blocked else ""
    $ _catalog = reader_filter(_raw_catalog, ui_ota_show_installed)
    default _month_page = None
    default _shelf_position = ui.adjustment()
    $ _page_total = max(1, (len(_months) + 1) // 3)
    $ _initial_page = max(0, (_valid_mkeys.index(_active_month) - 1) // 3)
    $ _show_page = min(_page_total - 1, _initial_page if _month_page is None else _month_page)
    $ _asset_packs = ota_get_asset_packs()
    $ _ap_inst_cnt = sum(1 for ap in _asset_packs if ap.get("is_installed"))
    $ _ap_pending_cnt = ota_count_pending_asset_packs()
    $ _voice_packs = ota_get_voice_packs()
    $ _busy = ota_is_busy()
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
    $ _dl_done_bytes = int(_snap.get("downloaded_bytes") or 0)
    $ _dl_total_bytes = int(_snap.get("total_bytes") or 0)
    $ _dl_done_str = ota_format_size(_dl_done_bytes)
    $ _dl_total_str = ota_format_size(_dl_total_bytes)
    $ _dl_size_label = ("[_dl_done_str] / [_dl_total_str]" if _dl_total_bytes > 0 else ("已下 [_dl_done_str]" if _dl_done_bytes > 0 else "连接中…"))
    $ _vp_inst_cnt = sum(1 for vp in _voice_packs if vp.get("is_installed"))

    use game_menu(_("追更剧场 · 在线更新")):
        vbox:
            spacing (10 if renpy.mobile else 14)
            xsize 1424

            ## 安全证书缺失警示横幅
            if _tls_warn:
                frame:
                    background Solid("#B83B28EE")
                    padding (24, 10, 24, 10)
                    xsize 1418
                    text _("⚠ 当前设备缺少系统安全证书，连接存在安全风险"):
                        font gui.bold_text_font
                        size 24
                        color "#FFF8EE"

            ## 顶部 4 大等宽纯中文切换页签：追更剧集 / 美术扩展包 / 可选语音包 / 版本与空间
            hbox:
                spacing 14
                textbutton _("追更剧集"):
                    style "ota_top_tab"
                    action SetVariable("ui_ota_tab", "episodes")
                    selected (ui_ota_tab == "episodes")
                textbutton (_("美术扩展包 ★") if _ap_pending_cnt > 0 else _("美术扩展包")):
                    style "ota_top_tab"
                    action SetVariable("ui_ota_tab", "assets")
                    selected (ui_ota_tab == "assets")
                textbutton (_("可选语音包 ([_vp_inst_cnt])") if _vp_inst_cnt > 0 else _("可选语音包")):
                    style "ota_top_tab"
                    action SetVariable("ui_ota_tab", "voice")
                    selected (ui_ota_tab == "voice")
                textbutton (_("版本与空间 ★") if (_apk_info["has_update"] or _hp_info["has_update"] or _hp_info["ready_restart"]) else _("版本与空间")):
                    style "ota_top_tab"
                    action SetVariable("ui_ota_tab", "system")
                    selected (ui_ota_tab == "system")

            ## 极简状态栏 + 检查更新按钮（仅检查/下载时展开进度条）
            frame:
                background Solid("#0A162CD8")
                padding (24, 12, 24, 12)
                xsize 1420
                vbox:
                    spacing 8
                    hbox:
                        xfill True
                        yalign 0.5
                        spacing 16
                        if _snap.get("downloading"):
                            if _dl_total_bytes > 0:
                                text "正在下载 [_vis_pct_int]%  ·  [_dl_done_str] / [_dl_total_str]" font gui.bold_text_font size 23 color "#FCEABC" yalign 0.5 xmaximum 920
                            elif _dl_done_bytes > 0:
                                text "正在下载  ·  已下载 [_dl_done_str]" font gui.bold_text_font size 23 color "#FCEABC" yalign 0.5 xmaximum 920
                            else:
                                text "正在连接下载线路…" font gui.bold_text_font size 23 color "#FCEABC" yalign 0.5 xmaximum 920
                        elif _snap_error:
                            text "[_snap_error]" font gui.bold_text_font size 21 color "#FFB2C6" yalign 0.5 xmaximum 960
                        elif _reading.catalog and not _busy and (_snap.get("offline") or not _reading.last_synced):
                            $ _offline_count = sum(1 for e in _raw_catalog if e["is_installed"] and not e.get("requires_upgrade") and not e.get("missing_assets"))
                            $ _availability = "当前离线" if _snap.get("offline") else "本地剧集"
                            $ _sync_info = reader_sync_text()
                            text "[_availability]    [_offline_count] 集可直接阅读     ·     [_sync_info]" font gui.bold_text_font size 22 color "#E1EEFF" yalign 0.5
                        elif _snap_status:
                            text "[_snap_status]" font gui.bold_text_font size 22 color "#EEF6FF" yalign 0.5 xmaximum 960
                        else:
                            text "共 [len(_raw_catalog)] 集" font gui.bold_text_font size 22 color "#EEF6FF" yalign 0.5

                        hbox:
                            xalign 1.0
                            yalign 0.5
                            spacing 14
                            if _active_mirror:
                                text "[_active_mirror]" font gui.bold_text_font size 20 color "#9ED6FF" yalign 0.5
                            textbutton (_("检查中…") if _snap.get("checking") else _("检查更新")):
                                style "ota_play_btn"
                                xsize 184
                                ysize (86 if renpy.mobile else 48)
                                sensitive (not _busy)
                                activate_sound gui.sfx_confirm
                                action Function(ota_check_updates_async, False)

                    if _snap.get("checking") or _snap.get("downloading"):
                        bar value StaticValue(_vis_pct, 1.0):
                            xsize 1368
                            ysize 18
                            left_bar Frame("gui/ota_progress_fill.png", 16, 8, 16, 8)
                            right_bar Frame("gui/ota_progress_empty.png", 16, 8, 16, 8)

            ## 页签 1：追更剧集（按月筛选 + 每集剧情简介）
            if ui_ota_tab == "episodes":
                ## 月份筛选条
                frame:
                    background Solid("#0F2342C8")
                    padding (20, 10, 20, 10)
                    xsize 1420
                    hbox:
                        spacing 12
                        yalign 0.5
                        if _page_total == 1:
                            text _("按月筛选：") font gui.bold_text_font size 23 color "#FCEABC" yalign 0.5
                        $ _all_count = len(_catalog) if not _months else _months[0]["count"]
                        textbutton "全部（[_all_count]）":
                            style "ota_route_btn"
                            xsize 144
                            ysize (86 if renpy.mobile else 50)
                            action [SetVariable("ui_ota_month", "all"), Function(_shelf_position.change, 0)]
                            selected (_active_month == "all")
                        if _page_total > 1:
                            textbutton "上页" style "ota_route_btn" xsize 100 ysize (86 if renpy.mobile else 50) sensitive (_show_page > 0) action SetScreenVariable("_month_page", _show_page - 1)
                        for _m in _months[1 + _show_page * 3:4 + _show_page * 3]:
                            $ _mk = _m["key"]
                            $ _ml = _m["label"] if _page_total == 1 and len(_m["label"]) <= 16 else reader_month_name(_m)
                            $ _mc = _m["count"]
                            textbutton "[_ml]（[_mc]）":
                                style "ota_route_btn"
                                xsize (240 if _page_total > 1 else 300)
                                padding (7, 6)
                                text_size (18 if len(_ml) > 13 else 21)
                                ysize (86 if renpy.mobile else 50)
                                action [SetVariable("ui_ota_month", _mk), Function(_shelf_position.change, 0)]
                                selected (_active_month == _mk)
                        if _page_total > 1:
                            textbutton "下页" style "ota_route_btn" xsize 100 ysize (86 if renpy.mobile else 50) sensitive (_show_page + 1 < _page_total) action SetScreenVariable("_month_page", _show_page + 1)
                        textbutton "只看未读":
                            style "ota_route_btn"
                            xsize 148
                            ysize (86 if renpy.mobile else 50)
                            action [ToggleVariable("ui_ota_show_installed"), Function(_shelf_position.change, 0)]
                            selected (not ui_ota_show_installed)

                viewport:
                    xsize 1420
                    ysize (530 if renpy.mobile else 640)
                    yadjustment _shelf_position
                    scrollbars "vertical"
                    mousewheel True
                    draggable True
                    pagekeys True

                    vbox:
                        spacing 14
                        xsize 1388

                        if not _raw_catalog:
                            frame:
                                background Frame("gui/history_card.png", 28, 22, 28, 22)
                                padding (36, 28, 36, 28)
                                xsize 1384
                                text _("点击右上角「检查更新」获取连载目录") font gui.bold_text_font size 26 color "#D2E8FF"
                        elif not _catalog:
                            frame:
                                background Frame("gui/history_card.png", 28, 22, 28, 22)
                                padding (36, 28, 36, 28)
                                xsize 1384
                                text _("这里已经读完了。关掉「只看未读」就可以回顾。") font gui.bold_text_font size 26 color "#98E6C4"
                        else:
                            for ep in _catalog:
                                $ _eid = ep.get("id", "")
                                $ _ebadge = reader_shelf_number(ep)
                                $ _estory_date = ota_format_story_date(ep)
                                $ _etitle = ep.get("title", _eid)
                                $ _esyn = ep.get("synopsis", "")
                                $ _ever = ep.get("version", "1.0.0")
                                $ _edate = ep.get("release_date", "连载中")
                                $ _is_dl = bool(_snap.get("downloading") and _snap.get("downloading_ep_id") == _eid)
                                $ _inst = bool(ep.get("is_installed"))
                                $ _has_upd = bool(ep.get("has_update"))
                                $ _watched = bool(ep.get("is_watched"))
                                $ _size_str = "随包内置" if ep.get("builtin") else ota_format_size(ep.get("size_bytes", 0))
                                $ _open_text = reader_shelf_action(ep, _next_id)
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
                                                spacing 12
                                                yalign 0.5
                                                frame:
                                                    background Solid("#1B3C72E6")
                                                    padding (12, 4, 12, 4)
                                                    text "[_ebadge]" font gui.bold_text_font size 21 color "#9ED6FF"
                                                frame:
                                                    background Solid("#2A3B5CE6")
                                                    padding (12, 4, 12, 4)
                                                    text "[_estory_date]" font gui.bold_text_font size 20 color "#FCEABC"
                                                if _has_upd:
                                                    text _("★ 可更新") font gui.bold_text_font size 21 color "#FF9EC0" yalign 0.5
                                                elif _cp is not None:
                                                    text _("● 观看中") font gui.bold_text_font size 21 color "#FCEABC" yalign 0.5
                                                elif ep.get("missing_assets"):
                                                    text "尚缺美术包" font gui.bold_text_font size 21 color "#FCEABC" yalign 0.5
                                                elif _eid == _next_id and _inst:
                                                    text "下一集  ·  可离线阅读" font gui.bold_text_font size 21 color "#FCEABC" yalign 0.5
                                                elif _inst and _watched:
                                                    text _("✓ 已看完") font gui.bold_text_font size 21 color "#98E6C4" yalign 0.5
                                                elif _watched:
                                                    text _("已看完 · 已释放空间") font gui.bold_text_font size 21 color "#98E6C4" yalign 0.5
                                                elif ep.get("builtin"):
                                                    text "试读不影响进度"  font gui.bold_text_font size 21 color "#B4E3FA" yalign 0.5
                                                elif _inst:
                                                    text _("● 已下载") font gui.bold_text_font size 21 color "#FCEABC" yalign 0.5
                                                else:
                                                    text _("☁ 未下载") font gui.bold_text_font size 21 color "#A8C8EC" yalign 0.5

                                            text "[_etitle]" font gui.bold_text_font size 30 color "#FFF8EE" xmaximum 910

                                            if _esyn:
                                                text "[_esyn]" size 23 color "#D4E8FF" xmaximum 910 line_spacing 5

                                            text "[_size_str]  ·  [_edate]" size 19 color "#92B6DC"

                                        vbox:
                                            xalign 1.0
                                            yalign 0.5
                                            spacing 10

                                            if ep.get("requires_upgrade"):
                                                textbutton "更新应用后继续" style "ota_route_btn" xsize 320 ysize (110 if renpy.mobile else 66) action SetVariable("ui_ota_tab", "system")
                                            elif ep.get("missing_assets"):
                                                textbutton "下载所需美术包" style "ota_route_btn" xsize 320 ysize (110 if renpy.mobile else 76) action SetVariable("ui_ota_tab", "assets")
                                            elif _inst:
                                                if _cp is not None:
                                                    $ _cp_cur = int(_cp.get("idx", _cp.get("scene_idx", 1)))
                                                    $ _cp_tot = int(_cp.get("total", _cp.get("scene_total", 1)))
                                                    textbutton "继续阅读  [_cp_cur]/[_cp_tot]":
                                                        style "ota_watch_btn"
                                                        xsize 320
                                                        ysize (110 if renpy.mobile else 66)
                                                        sensitive (not _is_dl)
                                                        activate_sound gui.sfx_confirm
                                                        action ota_play_action(_eid, resume=True)
                                                else:
                                                    textbutton _open_text:
                                                        style "ota_watch_btn"
                                                        xsize 320
                                                        ysize (110 if renpy.mobile else 66)
                                                        sensitive (not _is_dl)
                                                        activate_sound gui.sfx_confirm
                                                        action ota_play_action(_eid, resume=ep.get("legacy_replay", False), restart=_watched)

                                                hbox:
                                                    spacing 8
                                                    if _cp is not None:
                                                        textbutton "从头试读":
                                                            style "ota_route_btn"
                                                            xsize 156
                                                            ysize (86 if renpy.mobile else 48)
                                                            sensitive (not _is_dl)
                                                            action ota_play_action(_eid, restart=True)
                                                    elif ep.get("legacy_replay"):
                                                        textbutton "从头回顾" style "ota_route_btn" xsize 156 ysize (102 if renpy.mobile else 64) sensitive (not _busy) action ota_play_action(_eid, restart=True)
                                                    elif _watched and not ep.get("builtin"):
                                                        textbutton _("释放缓存"):
                                                            style "ota_route_btn"
                                                            xsize 156
                                                            ysize (86 if renpy.mobile else 48)
                                                            sensitive (not _busy)
                                                            action Confirm(
                                                                _("仅删除本集本地文件以释放空间（观看记录、好感与手账进度永久保留，随时可重新下载），确定吗？"),
                                                                Function(ota_delete_episode_files, _eid),
                                                            )
                                                    if _has_upd:
                                                        textbutton _("更新本集"):
                                                            style "ota_route_btn"
                                                            xsize 156
                                                            ysize (86 if renpy.mobile else 48)
                                                            sensitive (not _busy)
                                                            action Function(ota_download_episode_async, ep)
                                                    elif not ep.get("builtin"):
                                                        textbutton _("重新下载"):
                                                            style "ota_route_btn"
                                                            xsize 156
                                                            ysize (86 if renpy.mobile else 48)
                                                            sensitive (not _busy)
                                                            action Confirm(
                                                                _("将重新下载并校验本集完整资源（观看记录与进度保留），确定吗？"),
                                                                Function(ota_download_episode_async, ep),
                                                            )
                                            else:
                                                textbutton (_("下载中…") if _is_dl else (_("↓ 重新下载") if _watched else _("↓ 立即下载"))):
                                                    style "ota_play_btn"
                                                    xsize 320
                                                    ysize (110 if renpy.mobile else 74)
                                                    sensitive (not _busy)
                                                    activate_sound gui.sfx_confirm
                                                    action Function(ota_download_episode_async, ep)

            ## 页签 2：美术扩展包（精简单行顶栏）
            elif ui_ota_tab == "assets":
                frame:
                    background Solid("#142C52DE")
                    padding (24, 12, 24, 12)
                    xsize 1420
                    hbox:
                        xfill True
                        yalign 0.5
                        spacing 16
                        text _("共享美术扩展包 · 下载一次全剧集通用") font gui.bold_text_font size 24 color "#FCEABC" yalign 0.5
                        if _ap_pending_cnt > 0:
                            textbutton _("↓ 一键下载全部（[_ap_pending_cnt]）"):
                                style "ota_watch_btn"
                                xsize 300
                                ysize (86 if renpy.mobile else 54)
                                xalign 1.0
                                sensitive (not _busy)
                                activate_sound gui.sfx_confirm
                                action Function(ota_download_all_ready_asset_packs_async)
                        else:
                            textbutton _("✓ 均已安装"):
                                style "prefs_flat_tab"
                                xsize 200
                                ysize (86 if renpy.mobile else 54)
                                xalign 1.0
                                sensitive False

                viewport:
                    xsize 1420
                    ysize (530 if renpy.mobile else 632)
                    scrollbars "vertical"
                    mousewheel True
                    draggable True
                    pagekeys True

                    vbox:
                        spacing 14
                        xsize 1388

                        if not _asset_packs:
                            frame:
                                background Frame("gui/history_card.png", 28, 22, 28, 22)
                                padding (36, 28, 36, 28)
                                xsize 1384
                                text _("点击右上角「检查更新」获取美术扩展包清单") font gui.bold_text_font size 26 color "#D2E8FF"
                        else:
                            for _ap in _asset_packs:
                                $ _apid = _ap.get("id", "")
                                $ _aptitle = _ap.get("title", _apid)
                                $ _apdesc = _ap.get("description", "")
                                $ _apinst = bool(_ap.get("is_installed"))
                                $ _apstatus = str(_ap.get("status") or "coming_soon")
                                $ _ap_dl = bool(_snap.get("downloading") and _snap.get("downloading_asset_id") == _apid)
                                $ _ap_rsz = _ap.get("remote_size_str", "敬请期待")
                                $ _ap_lsz = _ap.get("local_size_str", "0 B")

                                frame:
                                    background Frame("gui/history_card.png", 28, 22, 28, 22)
                                    padding (32, 18, 32, 18)
                                    xsize 1384
                                    hbox:
                                        xfill True
                                        yalign 0.5
                                        spacing 20
                                        vbox:
                                            spacing 8
                                            xmaximum 940
                                            hbox:
                                                spacing 14
                                                yalign 0.5
                                                text "[_aptitle]" font gui.bold_text_font size 28 color "#FFF8EE" xmaximum 790
                                                if _apinst:
                                                    text _("✓ 已安装") font gui.bold_text_font size 21 color "#98E6C4" yalign 0.5
                                                elif _apstatus == "ready" and _ap.get("url"):
                                                    text _("★ 可下载") font gui.bold_text_font size 21 color "#FCEABC" yalign 0.5
                                                else:
                                                    text _("◇ 制作中") font gui.bold_text_font size 21 color "#A8C8EC" yalign 0.5
                                            text "[_apdesc]" size 22 color "#D4E8FF" xmaximum 920 line_spacing 5
                                            if _apinst:
                                                text "已占用 [_ap_lsz]" size 19 color "#FCEABC"
                                            elif _apstatus == "ready" and _ap.get("url"):
                                                text "大小 [_ap_rsz]" size 19 color "#92B6DC"
                                            else:
                                                text "敬请期待" size 19 color "#8EAED2"

                                        vbox:
                                            xalign 1.0
                                            yalign 0.5
                                            spacing 10
                                            if _ap.get("builtin"):
                                                text "已随应用安装" size 24 color "#9BE7CB" xalign 0.5
                                            elif _apinst:
                                                textbutton _("删除释放空间"):
                                                    style "prefs_flat_tab"
                                                    xsize 280
                                                    ysize (110 if renpy.mobile else 66)
                                                    sensitive (not _busy)
                                                    action Confirm(
                                                        _("确定删除美术扩展包「[_aptitle]」以释放空间吗？（不影响剧集进度与存档，随时可重新下载）"),
                                                        Function(ota_delete_asset_pack, _apid),
                                                    )
                                            elif _apstatus == "ready" and _ap.get("url"):
                                                textbutton (_("下载中…") if _ap_dl else _("↓ 立即下载")):
                                                    style "ota_play_btn"
                                                    xsize 280
                                                    ysize (110 if renpy.mobile else 66)
                                                    sensitive (not _busy)
                                                    activate_sound gui.sfx_confirm
                                                    action Function(ota_download_asset_pack_async, _apid)
                                            else:
                                                textbutton _("敬请期待"):
                                                    style "prefs_flat_tab"
                                                    xsize 280
                                                    ysize (110 if renpy.mobile else 66)
                                                    sensitive False

            ## 页签 3：可选语音包（精简单行提示）
            elif ui_ota_tab == "voice":
                frame:
                    background Solid("#142C52DE")
                    padding (24, 12, 24, 12)
                    xsize 1420
                    text _("可选日语语音包 · 按需下载，随时可清理") font gui.bold_text_font size 24 color "#FCEABC"

                viewport:
                    xsize 1420
                    ysize (584 if renpy.mobile else 644)
                    scrollbars "vertical"
                    mousewheel True
                    draggable True
                    pagekeys True

                    vbox:
                        spacing 14
                        xsize 1388

                        if not _voice_packs:
                            frame:
                                background Frame("gui/history_card.png", 28, 22, 28, 22)
                                padding (36, 28, 36, 28)
                                xsize 1384
                                text _("暂无可用语音扩展包") font gui.bold_text_font size 26 color "#D2E8FF"
                        else:
                            for _vp in _voice_packs:
                                $ _vpid = _vp["id"]
                                $ _vptitle = _vp["title"]
                                $ _vpdesc = _vp["description"]
                                $ _vpinst = bool(_vp["is_installed"])
                                $ _vp_dl = bool(_snap.get("downloading") and _snap.get("downloading_voice_id") == _vpid)
                                $ _vp_rsz = _vp["remote_size_str"]
                                $ _vp_lsz = _vp["local_size_str"]
                                $ _vp_cnt = _vp["file_count"]

                                frame:
                                    background Frame("gui/history_card.png", 28, 22, 28, 22)
                                    padding (32, 20, 32, 20)
                                    xsize 1384
                                    hbox:
                                        xfill True
                                        yalign 0.5
                                        spacing 20
                                        vbox:
                                            spacing 8
                                            xmaximum 940
                                            hbox:
                                                spacing 14
                                                text "[_vptitle]" font gui.bold_text_font size 30 color "#FFF8EE"
                                                if _vpinst:
                                                    text _("✓ 已安装生效") font gui.bold_text_font size 22 color "#98E6C4" yalign 0.5
                                                else:
                                                    text _("☁ 未下载（可选）") font gui.bold_text_font size 22 color "#A8C8EC" yalign 0.5
                                            text "[_vpdesc]" size 22 color "#D4E8FF" xmaximum 920 line_spacing 5
                                            if _vpinst:
                                                text "本地占用：[_vp_lsz]（共 [_vp_cnt] 条语音）" size 20 color "#FCEABC"
                                            else:
                                                text "扩展包体积：[_vp_rsz]  ·  默认不自动下载" size 20 color "#A4C8EC"

                                        vbox:
                                            xalign 1.0
                                            yalign 0.5
                                            spacing 10
                                            if _vpinst:
                                                textbutton _("删除释放空间"):
                                                    style "prefs_flat_tab"
                                                    xsize 280
                                                    ysize (110 if renpy.mobile else 66)
                                                    sensitive (not _busy)
                                                    action Confirm(
                                                        _("确定删除该可选日语语音包以释放手机空间吗？删除后随时可重新按需下载。"),
                                                        Function(ota_delete_voice_pack, _vpid),
                                                    )
                                            else:
                                                textbutton (_("下载中…") if _vp_dl else _("↓ 按需下载语音包")):
                                                    style "ota_play_btn"
                                                    xsize 280
                                                    ysize (110 if renpy.mobile else 66)
                                                    sensitive (not _busy and _vp["has_download_url"])
                                                    action Function(ota_download_voice_pack_async, _vpid)

            ## 页签 4：版本与空间（软件本体版本 + 自动连播 + 下载线路 + 空间清理）
            else:
                frame:
                    background Frame("gui/prefs_card.png", 36, 36, 36, 36)
                    padding (32, 22, 32, 22)
                    xsize 1420
                    ysize (584 if renpy.mobile else 644)
                    vbox:
                        spacing 20
                        xfill True

                        ## 1) 软件本体版本卡片
                        if _apk_info.get("check_state") == "has_update":
                            $ _new_ver = _apk_info["version"]
                            $ _new_mb = _apk_info["size_mb"]
                            $ _new_notes = _apk_info["notes"]
                            frame:
                                background Solid("#442048D8")
                                padding (24, 16, 24, 16)
                                xfill True
                                vbox:
                                    spacing 10
                                    hbox:
                                        xfill True
                                        text _("★ 发现新版本软件本体（版本 [_new_ver] · 约 [_new_mb] 兆）") font gui.name_text_font size 28 color "#FFD6E8"
                                        text "当前版本 [config.version]" font gui.bold_text_font size 22 color "#C6DCF4" xalign 1.0 yalign 0.5
                                    text "[_new_notes]" size 22 color "#FFF8EE" xmaximum 1300
                                    hbox:
                                        spacing 16
                                        if _apk_info.get("ready_install"):
                                            textbutton _("立即安装 v[_new_ver]"):
                                                style "ota_play_btn"
                                                xsize 320
                                                ysize (98 if renpy.mobile else 62)
                                                action Function(ota_ui_call, ota_launch_apk_installer, _apk_info.get("downloaded_path"))
                                        else:
                                            textbutton _("应用内下载更新"):
                                                style "ota_play_btn"
                                                xsize 300
                                                ysize (98 if renpy.mobile else 62)
                                                sensitive (not _busy)
                                                action Function(ota_ui_call, ota_download_apk_async, False)
                                        textbutton _("浏览器下载"):
                                            style "prefs_flat_tab"
                                            xsize 220
                                            ysize (98 if renpy.mobile else 62)
                                            action OpenURL(ota_get_apk_download_url(prefer_mirror=True))
                        elif _apk_info.get("check_state") == "up_to_date":
                            frame:
                                background Solid("#122A4CD8")
                                padding (24, 16, 24, 16)
                                xfill True
                                hbox:
                                    spacing 18
                                    text _("软件本体已是最新（v[config.version]）") font gui.name_text_font size 28 color "#FCEABC"
                                    if _apk_info.get("last_check"):
                                        $ _cache_note = " · 缓存" if _apk_info.get("is_cached") else ""
                                        text "同步：[_apk_info['last_check']][_cache_note]" size 21 color "#A8D0F4" yalign 0.5
                        elif _apk_info.get("check_state") in ("no_release", "other_channel"):
                            frame:
                                background Solid("#122A4CD8")
                                padding (24, 16, 24, 16)
                                xfill True
                                text ("应用 v[config.version]    剧情目录已同步，请通过原渠道更新应用" if _apk_info["check_state"] == "other_channel" else "应用 v[config.version]    剧情目录已同步，本次未提供新版安装包") font gui.name_text_font size 26 color "#D6EAFF"
                        elif _apk_info.get("check_state") == "offline":
                            frame:
                                background Solid("#122A4CD8")
                                padding (24, 16, 24, 16)
                                xfill True
                                text "当前版本 v[config.version]    离线中，联网后检查更新" font gui.name_text_font size 26 color "#D6EAFF"
                        elif _apk_info.get("check_state") == "error":
                            frame:
                                background Solid("#3A1E2ED8")
                                padding (24, 16, 24, 16)
                                xfill True
                                text _("更新检查失败（v[config.version]），恢复联网后将自动重试") font gui.name_text_font size 26 color "#FFB8CC"
                        else:
                            frame:
                                background Solid("#122A4CD8")
                                padding (24, 16, 24, 16)
                                xfill True
                                text _("尚未检查更新（v[config.version]）") font gui.name_text_font size 26 color "#D6EAFF"

                        frame:
                            background Solid("#0E203AC8")
                            padding (24, 14)
                            xfill True
                            hbox:
                                xfill True
                                if _reading.channel.endswith("-preview"):
                                    text "试读版  ·  单独保存进度，可同步新集。升级请使用新版试读包。" size 24 color "#CDE6FF" yalign 0.5
                                else:
                                    text "新集会单独更新。升级应用时请直接覆盖安装，保留阅读记录。" size 24 color "#CDE6FF" yalign 0.5
                                textbutton ("自动连播  开" if persistent.reader_autoplay else "自动连播  关"):
                                    style "prefs_flat_tab"
                                    xsize 228
                                    ysize (102 if renpy.mobile else 64)
                                    xalign 1.0
                                    action ToggleField(persistent, "reader_autoplay")
                                    selected persistent.reader_autoplay

                        ## 2.5) 自动更新开关 + 已看完剧集缓存一键清理
                        hbox:
                            xfill True
                            yalign 0.5
                            hbox:
                                spacing 14
                                yalign 0.5
                                text _("自动拉取") style "prefs_section_title" yalign 0.5
                                textbutton ("自动下载  开" if getattr(persistent, "ota_auto_download_episodes", True) else "自动下载  关"):
                                    style "prefs_flat_tab"
                                    xsize 216
                                    ysize (98 if renpy.mobile else 56)
                                    action Function(ota_toggle_auto_download)
                                    selected bool(getattr(persistent, "ota_auto_download_episodes", True))
                                textbutton ("仅 Wi-Fi  开" if getattr(persistent, "ota_wifi_only", True) else "仅 Wi-Fi  关"):
                                    style "prefs_flat_tab"
                                    xsize 196
                                    ysize (98 if renpy.mobile else 56)
                                    action Function(ota_toggle_wifi_only)
                                    selected bool(getattr(persistent, "ota_wifi_only", True))
                            hbox:
                                xalign 1.0
                                yalign 0.5
                                spacing 14
                                text "已下 [_storage_cnt] 集（[_storage_str]）" size 21 color "#A8D0F4" yalign 0.5
                                $ _clean_cnt = int(_storage.get("completed_count") or 0)
                                $ _clean_str = _storage.get("completed_str", "0 B")
                                textbutton (_("清理已看缓存（[_clean_cnt] 集 · [_clean_str]）") if _clean_cnt > 0 else _("暂无已看缓存可清")):
                                    style "prefs_flat_tab"
                                    xsize 360
                                    ysize (98 if renpy.mobile else 56)
                                    sensitive (_clean_cnt > 0 and not _busy)
                                    action Confirm(
                                        _("将清理所有已看完且无续看断点剧集的本地缓存（观看记录、选项好感与手账收集 100% 保留，随时可重下），确定吗？"),
                                        Function(ota_clean_completed_episodes),
                                    )

                        ## 3) 4 档纯中文下载线路切换
                        vbox:
                            spacing 10
                            text _("下载线路") style "prefs_section_title"
                            hbox:
                                spacing 14
                                for _rk, _rlbl in OTA_ROUTE_OPTIONS:
                                    textbutton _rlbl:
                                        style "prefs_flat_tab"
                                        xsize 316
                                        ysize (100 if renpy.mobile else 60)
                                        action Function(ota_set_route_mode, _rk)
                                        selected (str(persistent.ota_route_mode or "auto") == _rk)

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
    background Frame("gui/pref_tab_hover.png", 24, 14, 24, 14)
    idle_background Frame("gui/pref_tab_hover.png", 24, 14, 24, 14)
    hover_background Frame("gui/prefs_card.png", 28, 22, 28, 22)
    insensitive_background Frame("gui/pref_tab_idle.png", 18, 10, 18, 10)
    hover_sound gui.sfx_hover
    activate_sound gui.sfx_confirm
    padding (16, 8, 16, 8)

style ota_watch_btn_text:
    font gui.bold_text_font
    size 26
    xalign 0.5
    yalign 0.5
    idle_color "#FFFDF8"
    hover_color "#FCEABC"
    insensitive_color "#88A4C488"

style ota_top_tab is prefs_top_tab:
    xsize 345
    ysize (96 if renpy.mobile else 68)
    padding (10, 8, 10, 8)

style ota_top_tab_text is prefs_top_tab_text:
    size 28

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
    layout "nobreak"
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
                $ _about_ver = (
                    persistent.hotpatch_version
                    if (getattr(persistent, "hotpatch_version", "") and ota_version_gt(persistent.hotpatch_version, config.version))
                    else config.version
                )
                text _("当前版本：[_about_ver!t]") size 28 color "#9BD4FF" font gui.bold_text_font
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
                    text _("点「回退」或左滑屏幕") xsize 340 color "#FCE8BA" font gui.bold_text_font size 28
                    text _("逐句回退对白，或跨选项回退重新选择（本篇与追更均支持）") color "#FFF8EE" size 28
                hbox:
                    spacing 36
                    text _("对话框上方快捷栏") xsize 340 color "#FCE8BA" font gui.bold_text_font size 28
                    text _("一键摘录金句、回退、历史、快进、自动、快存、存档、隐藏与设置") color "#FFF8EE" size 28
                hbox:
                    spacing 36
                    text _("系统返回键 / 双指轻点") xsize 340 color "#FCE8BA" font gui.bold_text_font size 28
                    text _("随时打开或返回游戏菜单") color "#FFF8EE" size 28
                hbox:
                    spacing 36
                    text _("自动保存检查点") xsize 340 color "#FCE8BA" font gui.bold_text_font size 28
                    text _("本篇使用第 1 页第 1 格，追更按集自动记录续看位置") color "#FFF8EE" size 28
                hbox:
                    spacing 36
                    text _("在线追更与字体调节") xsize 340 color "#FCE8BA" font gui.bold_text_font size 28
                    text _("可在「系统设置」调节四档字体大小，在「追更剧场」同步最新剧集") color "#FFF8EE" size 28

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
    key "K_AC_BACK" action no_action

style confirm_prompt_text:
    font gui.bold_text_font
    size 34
    color "#FFF8EE"
    text_align 0.5
    layout "subtitle"

style confirm_btn is button:
    xsize 250
    ysize (112 if renpy.mobile else 72)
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
            text "▸" font "DejaVuSans.ttf" at delayed_blink(0.0, 1.0) size 28 color "#FFF8EE" yalign 0.5
            text "▸" font "DejaVuSans.ttf" at delayed_blink(0.2, 1.0) size 28 color "#9BD4FF" yalign 0.5
            text "▸" font "DejaVuSans.ttf" at delayed_blink(0.4, 1.0) size 28 color "#F29AB8" yalign 0.5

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
    # 备份层位于 185，文件操作反馈要显示在其上方，同时避开确认弹窗。
    zorder (195 if renpy.get_screen("prefs_maintenance_modal") else 100)
    style_prefix "notify"

    frame at notify_appear:
        if renpy.get_screen("prefs_maintenance_modal"):
            xalign 0.5
            ypos 32
        else:
            xpos 54
            ypos 132
        background Frame("gui/notify.png", 44, 10, 56, 10)
        padding (50, 14, 66, 14)
        text "[message!tq]" size 28 color "#FFF8EE" font gui.bold_text_font xmaximum 1680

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
