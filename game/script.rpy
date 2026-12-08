## ============================================================================
## 《汐见风铃与盛夏微光》 — 开屏动画 (splashscreen)、丝滑进场与正式主入口
## 遵循 ENGINE_CONTRACT.md：自动检测并无缝衔接 `common_ch01` 与 `true_epilogue_start`
## ============================================================================

image splash_deep_sea = Solid("#0B1830")
image splash_gold_wash = Solid("#FFF4D8")
image splash_prism_glow = "gui/textbox/bokeh_orb_gold.png"
image splash_windchime_hero = "gui/textbox/windchime_pendant.png"
image splash_title_crest = "gui/title_logo.png"
image splash_poem_ja = Text(
    "「潮風が運ぶ、ひとつの約束。」",
    font="fonts/NotoSerifSC-Bold.ttf",
    size=40,
    color="#FFF8EE",
    outlines=[(2, "#091428D8", 0, 2)],
    xalign=0.5,
)
image splash_poem_zh = Text(
    "海风捎来的，盛夏微光之约。",
    font="fonts/NotoSansSC-Regular.ttf",
    size=23,
    color="#FCEABC",
    outlines=[(1, "#091428CC", 0, 1)],
    xalign=0.5,
)

## ---------------------------------------------------------------------------
## 1. 商业剧场版 4 幕电影开屏动画（总长 ~5.4 秒，轻点任意处即时跳过，零黑屏融进主界面）
## ---------------------------------------------------------------------------
label splashscreen:
    ## 第 1 幕（0.0–1.4s · 风铃初响与电影序诗）
    scene splash_deep_sea
    show splash_prism_glow at splash_prism_sweep
    show shinkai_bokeh_field with Dissolve(0.45)
    $ play_ui_sfx("chime")
    show splash_poem_ja at splash_poem_ja_anim
    show splash_poem_zh at splash_poem_zh_anim
    if renpy.pause(1.35, hard=False):
        jump splashscreen_finish

    ## 第 2 幕（1.4–3.2s · 新海诚实景剧场版双镜蒙太奇）
    scene bg slope_day at splash_montage_pan_1 with Dissolve(0.48)
    if persistent.fx_particles:
        show shinkai_bokeh_field
    if renpy.pause(0.85, hard=False):
        jump splashscreen_finish

    $ play_ui_sfx("magic")
    scene bg conservatory_dusk at splash_montage_pan_2 with glass_flash
    if persistent.fx_particles:
        show summer_petals_drift
    if renpy.pause(0.95, hard=False):
        jump splashscreen_finish

    ## 第 3 幕（3.2–5.2s · 逆光主视觉 Title Reveal + 提前起音 bgm_title）
    if renpy.loadable("audio/bgm/bgm_title.ogg"):
        play music "audio/bgm/bgm_title.ogg" fadein 1.6
    scene bg title_seabreeze at splash_hero_pullback with sunlight_fade
    if persistent.fx_particles:
        show shinkai_bokeh_field
        show summer_petals_drift
    show splash_windchime_hero at splash_chime_edge_sway
    show splash_title_crest at splash_logo_cinema_reveal
    if renpy.pause(1.85, hard=False):
        jump splashscreen_finish

label splashscreen_finish:
    ## 第 4 幕（零黑屏断层无缝融进动态主界面）
    if renpy.loadable("audio/bgm/bgm_title.ogg") and not renpy.music.get_playing(channel="music"):
        play music "audio/bgm/bgm_title.ogg" fadein 1.2
    scene bg title_seabreeze with Dissolve(0.75)
    return

## ---------------------------------------------------------------------------
## 2. 点击「开始旅途」暖金日光推镜转场 → 自动衔接正式共通线第 1 章 (`common_ch01`)
## ---------------------------------------------------------------------------
label start:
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
