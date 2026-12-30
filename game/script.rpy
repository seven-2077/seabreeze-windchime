## ============================================================================
## 《汐见风铃与盛夏微光》 — 开屏动画 (splashscreen)、丝滑进场与正式主入口
## 遵循 ENGINE_CONTRACT.md：自动检测并无缝衔接 `common_ch01` 与 `true_epilogue_start`
## ============================================================================

image splash_deep_sea = Solid("#0B1626")
image splash_gold_wash = Solid("#FFF4D8")
image splash_prism_glow = "gui/textbox/bokeh_orb_gold.png"
image splash_windchime_hero = "gui/textbox/windchime_pendant.png"
image splash_title_crest = "gui/title_logo.png"
image splash_poem_line = Text(
    "海风拂过琉璃时，盛夏与初秋都会轻轻作响。",
    font="fonts/NotoSerifSC-Bold.ttf",
    size=36,
    color="#FFF9F0",
    outlines=[(2, "#0B1626CC", 0, 2)],
    xalign=0.5,
)
image splash_brand_title = Text(
    "汐见风铃与盛夏微光",
    font="fonts/NotoSerifSC-Bold.ttf",
    size=52,
    color="#FFF6E5",
    outlines=[(2, "#0B1626D8", 0, 2)],
    xalign=0.5,
)

transform splash_slow_dawn_drift:
    xalign 0.5
    yalign 0.5
    subpixel True
    alpha 0.0
    zoom 1.04
    parallel:
        easein 1.35 alpha 1.0
    parallel:
        ease 5.5 zoom 1.0

transform splash_slow_poem_reveal:
    xalign 0.5
    yalign 0.52
    subpixel True
    alpha 0.0
    yoffset 16
    easein 1.0 alpha 1.0 yoffset 0
    pause 1.15
    easeout 0.85 alpha 0.0 yoffset -8

transform splash_slow_brand_reveal:
    xalign 0.5
    yalign 0.50
    subpixel True
    alpha 0.0
    yoffset 12
    easein 0.95 alpha 1.0 yoffset 0
    pause 0.95
    easeout 0.60 alpha 0.0 yoffset -6

screen splashscreen_skip_overlay():
    zorder 200
    modal False

    button:
        xfill True
        yfill True
        background None
        action Jump("splashscreen_finish")

    key "K_SPACE" action Jump("splashscreen_finish")
    key "K_RETURN" action Jump("splashscreen_finish")
    key "K_KP_ENTER" action Jump("splashscreen_finish")
    key "K_ESCAPE" action Jump("splashscreen_finish")
    key "mouseup_1" action Jump("splashscreen_finish")
    key "dismiss" action Jump("splashscreen_finish")

    text _("轻触屏幕或按空格跳过"):
        xalign 1.0
        xoffset -44
        yalign 1.0
        yoffset -32
        font gui.bold_text_font
        size 22
        color "#FFF8EE88"
        outlines [(1, "#000000AA", 0, 1)]

## ---------------------------------------------------------------------------
## 1. 电影级慢过渡开机动画（纯黑起幕，轻点/空格/回车/ESC 随时即时跳过）
##    使用全新专属空镜 `bg splash_windchime_dawn`，绝不与主界面壁纸或剧情场景重复
## ---------------------------------------------------------------------------
label splashscreen:
    ## 第 0 拍：纯黑起幕并立即挂载全屏跳过热区（零壁纸闪现）
    scene black
    show screen splashscreen_skip_overlay

    ## 第 1 拍（0.0–1.35s · 纯黑渐入专属清晨风铃空镜，施加极轻柔呼吸推镜，全程可随时点击跳过）
    if renpy.loadable("audio/sfx/sfx_ocean_breeze.ogg"):
        play sound "audio/sfx/sfx_ocean_breeze.ogg" fadein 0.8
    $ play_ui_sfx("chime")
    if renpy.has_image("bg splash_windchime_dawn", exact=True):
        show bg splash_windchime_dawn at splash_slow_dawn_drift
    elif renpy.has_image("bg title_seabreeze", exact=True):
        show bg title_seabreeze at splash_slow_dawn_drift
    if persistent.fx_particles:
        show shinkai_bokeh_field
    if renpy.pause(1.35, hard=False) is False:
        jump splashscreen_finish

    ## 第 2 拍（1.35–4.40s · 纯中文极简序诗温柔浮现并完整淡出，提前轻声起音主旋律）
    if renpy.loadable("audio/bgm/bgm_title.ogg"):
        play music "audio/bgm/bgm_title.ogg" fadein 2.0
    show splash_poem_line at splash_slow_poem_reveal
    if renpy.pause(3.05, hard=False) is False:
        jump splashscreen_finish
    hide splash_poem_line

    ## 第 3 拍（4.40–6.95s · 轻柔浮现中文主标题并柔和淡出）
    show splash_brand_title at splash_slow_brand_reveal
    if renpy.pause(2.55, hard=False) is False:
        jump splashscreen_finish

label splashscreen_finish:
    hide screen splashscreen_skip_overlay
    ## 丝滑长渐变溶入主界面（自动对齐动态主界面底图，无跳变、零缺失图报错）
    if renpy.loadable("audio/bgm/bgm_title.ogg") and not renpy.music.get_playing(channel="music"):
        play music "audio/bgm/bgm_title.ogg" fadein 1.4
    hide splash_poem_line
    hide splash_brand_title
    $ _sp_title_bg = hp_resolve_asset("gui/live_menu/bg_title_no_tram.webp")
    if _sp_title_bg:
        scene expression _sp_title_bg with Dissolve(0.95)
    elif renpy.has_image("bg title_seabreeze", exact=True):
        scene bg title_seabreeze with Dissolve(0.95)
    else:
        scene black with Dissolve(0.5)
    return

## ---------------------------------------------------------------------------
## 2. 点击「开始旅途」暖金日光推镜转场 → 自动衔接正式共通线第 1 章 (`common_ch01`)
## ---------------------------------------------------------------------------
label start:
    $ reader_new_main()
    stop music fadeout 1.2
    $ play_ui_sfx("magic")

    scene bg title_seabreeze at start_camera_push
    if persistent.fx_particles:
        show shinkai_bokeh_field
        show summer_petals_drift
    show splash_gold_wash at start_sunlight_wash
    $ renpy.pause(0.82, hard=False)

    scene expression Solid("#FFF8EE") with glass_flash
    $ renpy.pause(0.18, hard=False)

    if renpy.has_label("common_ch01"):
        jump common_ch01

    jump ui_demo_fallback

## ---------------------------------------------------------------------------
## 3. True Epilogue 星辰书签入口（全通解锁后无缝直达 `true_epilogue_start`）
## ---------------------------------------------------------------------------
label enter_true_epilogue:
    stop music fadeout 1.0
    $ play_ui_sfx("magic")
    scene expression Solid("#FFF8EE") with dream_fade
    if renpy.has_label("true_epilogue_start"):
        jump true_epilogue_start
    narrator "盛夏微光真结局篇章正在编织中，敬请期待！||真夏の微光・トゥルーエピローグは準備中です。"
    return

## ---------------------------------------------------------------------------
## 4. 编剧剧本落盘前的双语 UI 与光影自检回退演示（编剧落盘 common_ch01 后自动跳过）
## ---------------------------------------------------------------------------
label ui_demo_fallback:
    $ set_scene_meta("08.15", "汐见町 · 临海电车坡道", "晴")
    scene bg slope_day with sunlight_fade
    if persistent.fx_particles:
        show shinkai_bokeh_field
        show summer_petals_drift

    narrator "潮風が頬を撫でていく。八月の汐見坂道に、ガラス風鈴の涼やかな音が響いた。||海风轻轻拂过脸颊。八月的汐见坡道上，清脆的琉璃风铃声随风响起。"

    honoka "「晴真くん、見て！この押し花に閉じ込めた桜と汐見の海風、きっと来年の夏まで覚えていられるよ。」||「晴真君你看！把这瓣压好的樱花和汐见的海风一起封进书签里，明年夏天也一定能清晰回想起来呀。」"

    shiori "「風鈴はね、誰かの伝えられない願いに共鳴して鳴るの。」||「风铃呀，会与某个人说不出口的心愿共鸣，然后轻轻作响哦。」"

    hina "「おーい晴真！ぼーっとしてたら、一番涼しい木陰がカモメに取られちゃうよ！」||「喂——晴真！再发呆的话，最凉快的树荫就要被海鸥占掉啦！」"

    rion "「べ、別に駅で待ってたわけじゃないんだから……傘を二本持ってただけよ！」||「我、我可不是专门在车站等你的……只是顺路多带了一把伞而已！」"

    menu:
        "「ガラス温室で一緒に風鈴の音を聴こう、今日の風は優しいから。」||「一起去旧玻璃花房听风铃吧，今天的风刚好很温柔。」":
            $ add_affection("shiori", 1, "风铃轻响 · 白露 栞 +1", "「好像听见了盛夏里，只属于两个人的清音。」")
            $ unlock_cg("cg_common_opening")
            shiori "「うん……静かに耳を澄ませば、きっと聴こえるよ。」||「嗯……只要静下心来聆听，就一定能听见的。」"

        "「穂花の押し花しおり、すごく綺麗だね。作り方を教えてほしいな。」||「穗花的樱花押花书签真好看，能教教我怎么做吗？」":
            $ add_affection("honoka", 1, "风铃轻响 · 浅羽 穗花 +1", "「她开心地弯起眉眼，白桃色蝴蝶结轻轻晃动。」")
            $ unlock_cg("cg_honoka_flowers")
            honoka "「ほんと！？じゃあ木陰で、一番きれいな桜を晴真くんにあげるね！」||「真、真的吗？那等会儿去树荫下，我把最漂亮的一片留给晴真君！」"

    return
