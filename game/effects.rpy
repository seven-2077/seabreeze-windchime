## ============================================================================
## 《汐见风铃与盛夏微光》 — 进阶光影演出、主界面短册风动与契约转场库
## 100% 落实 ENGINE_CONTRACT.md 第 6 节全部转场、站位与立绘动画
## ============================================================================

## ---------------------------------------------------------------------------
## 1. 对话框与创意主界面精细 ATL 动效
## ---------------------------------------------------------------------------

## 对话框右上琉璃风铃挂件微风轻摆（自然不对称正弦摆幅，锚点锁定顶部黄铜挂环）
transform windchime_sway:
    anchor (0.5, 0.03)
    subpixel True
    rotate 0.0
    block:
        easein_quad 1.75 rotate 4.6
        easeout_quad 1.65 rotate -3.4
        easein_quad 1.45 rotate 2.8
        easeout_quad 1.85 rotate -4.1
        easein_quad 1.55 rotate 1.8
        easeout_quad 1.50 rotate -1.9
        repeat

## 主界面电影级微呼吸缓慢推拉镜头（Ken Burns 24 秒周期）
transform main_menu_ken_burns:
    subpixel True
    xalign 0.5
    yalign 0.5
    zoom 1.0
    block:
        ease 12.0 zoom 1.032
        ease 12.0 zoom 1.0
        repeat

## 动态主界面：薄荷绿临海电车 12 秒无缝透视循环（草坡后拐出 → 匀速近景放大 → 滑出左下角 → 留白 2.5s）
transform live_tram_loop:
    subpixel True
    anchor (0.5, 0.5)
    block:
        pos (963, 805) zoom 0.340 alpha 0.0
        linear 1.14 pos (922, 811) zoom 0.417 alpha 1.0
        linear 1.24 pos (854, 820) zoom 0.543 alpha 1.0
        linear 1.42 pos (756, 834) zoom 0.724 alpha 1.0
        linear 1.43 pos (638, 851) zoom 0.943 alpha 1.0
        linear 1.42 pos (492, 871) zoom 1.213 alpha 1.0
        linear 1.42 pos (294, 899) zoom 1.580 alpha 1.0
        linear 0.88 pos (-85, 952) zoom 2.280 alpha 1.0
        linear 0.55 pos (-420, 999) zoom 2.900 alpha 0.0
        pause 2.50
        repeat

## 动态主界面：左侧海面水平碎金波光 A / B 交替呼吸闪烁
transform live_sea_shimmer_a:
    subpixel True
    pos (0, 698)
    alpha 0.22
    block:
        ease 2.3 alpha 0.82 xoffset 4
        ease 2.5 alpha 0.18 xoffset -2
        repeat

transform live_sea_shimmer_b:
    subpixel True
    pos (0, 698)
    alpha 0.74
    block:
        ease 2.7 alpha 0.16 xoffset -4
        ease 2.4 alpha 0.80 xoffset 3
        repeat

## 动态主界面：天空斜向彩虹棱镜光斑与微光缓缓流动呼吸
transform live_prism_drift:
    subpixel True
    anchor (0.5, 0.5)
    pos (960, 540)
    zoom 2.04
    alpha 0.28
    block:
        ease 5.5 pos (986, 558) alpha 0.54
        ease 5.5 pos (942, 526) alpha 0.24
        repeat

## 动态主界面：右侧玻璃花房檐下风铃区轻柔星芒光点闪烁
transform live_windchime_glint:
    subpixel True
    pos (1000, 240)
    alpha 0.26
    block:
        ease 1.6 alpha 0.88
        ease 1.9 alpha 0.22
        ease 1.4 alpha 0.76
        ease 2.1 alpha 0.26
        repeat

## 动态主界面：海风浅粉花瓣与夏日微光尘斜向轻飘（双层错相）
transform live_petal_drift_1:
    subpixel True
    zoom 2.0
    block:
        pos (120, 120) alpha 0.0
        linear 1.6 pos (40, 75) alpha 0.72
        linear 6.4 pos (-280, -105) alpha 0.72
        linear 1.6 pos (-360, -150) alpha 0.0
        repeat

transform live_petal_drift_2:
    subpixel True
    zoom 1.85
    block:
        pause 4.2
        pos (260, 210) alpha 0.0
        linear 1.8 pos (165, 150) alpha 0.58
        linear 6.0 pos (-175, -60) alpha 0.58
        linear 1.8 pos (-270, -120) alpha 0.0
        repeat

## 主界面视觉主角 START 玻璃风铃主按钮（微光呼吸 + 悬停柔和放大）
transform collage_start_anim:
    anchor (0.5, 0.5)
    subpixel True
    alpha 0.0
    xoffset -30
    pause 0.14
    easeout_cubic 0.56 alpha 1.0 xoffset 0
    on idle:
        easeout 0.22 zoom 1.0 yoffset 0
        block:
            ease 2.4 zoom 1.014
            ease 2.4 zoom 1.0
            repeat
    on hover:
        easeout_back 0.22 zoom 1.045 yoffset -4

## 多材质夏日手账小物按钮（各自错落微倾入场，悬停丝滑回正 0° 并上浮放大！）
transform collage_item_anim(tilt=0.0, delay=0.0):
    anchor (0.5, 0.5)
    subpixel True
    alpha 0.0
    yoffset 24
    rotate tilt
    pause delay
    easeout_cubic 0.52 alpha 1.0 yoffset 0
    on idle:
        easeout 0.24 rotate tilt zoom 1.0 yoffset 0
    on hover:
        easeout_back 0.22 rotate 0.0 zoom 1.05 yoffset -6

## 主界面左上剧场海报大片名淡入微浮
transform title_logo_enter:
    subpixel True
    alpha 0.0
    yoffset -18
    pause 0.08
    easeout_cubic 0.72 alpha 1.0 yoffset 0

## 主界面右下 True Epilogue 星辰书签淡入悬停微亮
transform epilogue_card_anim:
    subpixel True
    alpha 0.0
    xoffset 24
    pause 0.42
    easeout_cubic 0.58 alpha 1.0 xoffset 0
    on idle:
        easeout 0.20 zoom 1.0
    on hover:
        easeout 0.20 zoom 1.03

## 4 幕商业剧场版开屏动画专用演出变换（Android 流畅 60fps 优化）
transform splash_windchime_enter:
    anchor (0.5, 0.03)
    subpixel True
    xalign 0.5
    ypos -60
    zoom 1.45
    alpha 0.0
    parallel:
        easeout_cubic 1.15 alpha 1.0 ypos 18
    parallel:
        easein_quad 1.5 rotate 5.5
        easeout_quad 1.6 rotate -4.2
        easein_quad 1.4 rotate 2.4

transform splash_logo_reveal:
    subpixel True
    xalign 0.5
    yalign 0.68
    alpha 0.0
    zoom 0.95
    easeout_cubic 1.15 alpha 1.0 zoom 1.0

transform splash_prism_sweep:
    subpixel True
    anchor (0.5, 0.5)
    xpos -220
    ypos 260
    zoom 5.2
    alpha 0.0
    parallel:
        easeout_cubic 0.65 alpha 0.42
        easein_cubic 0.85 alpha 0.16
    parallel:
        ease 1.50 xpos 1480 ypos 720

transform splash_poem_ja_anim:
    subpixel True
    xalign 0.5
    yalign 0.45
    alpha 0.0
    zoom 0.97
    parallel:
        easeout_cubic 0.58 alpha 1.0
    parallel:
        linear 1.45 zoom 1.02

transform splash_poem_zh_anim:
    subpixel True
    xalign 0.5
    yalign 0.535
    alpha 0.0
    zoom 0.98
    pause 0.20
    parallel:
        easeout_cubic 0.58 alpha 0.96
    parallel:
        linear 1.25 zoom 1.015

transform splash_montage_pan_1:
    subpixel True
    yalign 0.5
    xalign 0.46
    zoom 1.06
    ease 1.15 zoom 1.00 xalign 0.54

transform splash_montage_pan_2:
    subpixel True
    yalign 0.5
    xalign 0.52
    zoom 1.00
    ease 1.25 zoom 1.05 xalign 0.48

transform splash_hero_pullback:
    subpixel True
    xalign 0.5
    yalign 0.5
    zoom 1.07
    easeout_cubic 1.75 zoom 1.00

transform splash_logo_cinema_reveal:
    subpixel True
    xpos 54
    ypos 40
    alpha 0.0
    yoffset 18
    zoom 1.04
    pause 0.18
    easeout_cubic 1.05 alpha 1.0 yoffset 0 zoom 1.00

transform splash_chime_edge_sway:
    anchor (0.5, 0.03)
    subpixel True
    xpos 1720
    ypos -10
    zoom 1.08
    alpha 0.0
    rotate -3.5
    parallel:
        easeout_cubic 0.85 alpha 0.92
    parallel:
        easein_quad 1.25 rotate 4.2
        easeout_quad 1.35 rotate -2.6

## 点击开始游戏丝滑推镜与暖金日光漫射入场动画
transform start_camera_push:
    subpixel True
    xalign 0.5
    yalign 0.5
    zoom 1.0
    easein_cubic 0.95 zoom 1.10

transform start_sunlight_wash:
    alpha 0.0
    easein_cubic 0.82 alpha 0.56

## 角落日光棱镜四芒星呼吸闪烁
transform prism_twinkle:
    anchor (0.5, 0.5)
    subpixel True
    alpha 0.62
    zoom 0.88
    block:
        parallel:
            ease 1.6 alpha 1.0
            ease 1.6 alpha 0.55
        parallel:
            ease 1.6 zoom 1.08
            ease 1.6 zoom 0.86
        parallel:
            linear 6.4 rotate 360
        repeat

transform prism_twinkle_slow:
    anchor (0.5, 0.5)
    subpixel True
    alpha 0.48
    zoom 0.78
    block:
        parallel:
            ease 2.2 alpha 0.95
            ease 2.2 alpha 0.42
        parallel:
            ease 2.2 zoom 1.02
            ease 2.2 zoom 0.76
        repeat

## 点击继续（CTC）风铃晶芒轻跃动画
transform ctc_chime_bob:
    subpixel True
    yoffset 0
    alpha 0.85
    block:
        parallel:
            easein 0.55 yoffset -6
            easeout 0.55 yoffset 2
        parallel:
            ease 0.55 alpha 1.0
            ease 0.55 alpha 0.72
        repeat

image ctc_chime_anim = At(Transform("gui/textbox/ctc_chime.png", zoom=0.72), ctc_chime_bob)

## 选项丝带悬停轻盈浮现
transform choice_ticket_hover:
    subpixel True
    on idle:
        easeout 0.18 zoom 1.0 xoffset 0
    on hover:
        easeout 0.18 zoom 1.018 xoffset 6

## 好感度夏日短册霞光缎带滑入淡出
transform affection_toast_anim:
    subpixel True
    alpha 0.0
    xoffset 54
    easeout_back 0.50 alpha 1.0 xoffset 0
    pause 2.7
    easein 0.45 alpha 0.0 yoffset -16

## 左上电影日历水签入场动效
transform location_ribbon_anim:
    subpixel True
    alpha 0.0
    xoffset -22
    easeout_cubic 0.45 alpha 1.0 xoffset 0

## ---------------------------------------------------------------------------
## 2. 新海诚夏日晴海日光 Bokeh 光斑与花瓣粒子系统
## ---------------------------------------------------------------------------

image shinkai_bokeh_blue = SnowBlossom(
    Transform("gui/textbox/bokeh_orb_blue.png", zoom=0.85, alpha=0.52),
    count=12, border=80, xspeed=(12, 34), yspeed=(-28, -10), start=6, fast=True,
)
image shinkai_bokeh_gold = SnowBlossom(
    Transform("gui/textbox/bokeh_orb_gold.png", zoom=0.72, alpha=0.58),
    count=10, border=80, xspeed=(16, 40), yspeed=(-36, -14), start=8, fast=True,
)
image shinkai_bokeh_pink = SnowBlossom(
    Transform("gui/textbox/bokeh_orb_pink.png", zoom=0.64, alpha=0.45),
    count=8, border=80, xspeed=(8, 28), yspeed=(-22, -8), start=5, fast=True,
)

image shinkai_bokeh_field:
    contains:
        "shinkai_bokeh_blue"
    contains:
        "shinkai_bokeh_gold"
    contains:
        "shinkai_bokeh_pink"

image summer_petals_drift = SnowBlossom(
    Transform("gui/textbox/floating_petal.png", zoom=0.76, alpha=0.82),
    count=14, border=60, xspeed=(-68, -22), yspeed=(26, 62), start=4, fast=True,
)

image glass_shimmer_dust = SnowBlossom(
    Transform("gui/textbox/prism_sparkle.png", zoom=0.38, alpha=0.70),
    count=14, border=60, xspeed=(-12, 18), yspeed=(-26, -8), start=5, fast=True,
)

## ---------------------------------------------------------------------------
## 3. 契约站位与立绘动画库（pos_left / pos_center / pos_right / pos_midleft / pos_midright）
## ---------------------------------------------------------------------------

transform pos_left:
    xalign 0.18
    yalign 1.0
    subpixel True

transform pos_midleft:
    xalign 0.34
    yalign 1.0
    subpixel True

transform pos_center:
    xalign 0.50
    yalign 1.0
    subpixel True

transform pos_midright:
    xalign 0.66
    yalign 1.0
    subpixel True

transform pos_right:
    xalign 0.82
    yalign 1.0
    subpixel True

transform sprite_center:
    xalign 0.50
    yalign 1.0
    subpixel True

transform sprite_left:
    xalign 0.22
    yalign 1.0
    subpixel True

transform sprite_right:
    xalign 0.78
    yalign 1.0
    subpixel True

transform sprite_breathe:
    subpixel True
    yoffset 0
    block:
        ease 2.2 yoffset -6
        ease 2.2 yoffset 0
        repeat

transform sprite_hop:
    subpixel True
    yoffset 0
    easeout_quad 0.14 yoffset -28
    easein_quad 0.14 yoffset 0
    easeout_quad 0.10 yoffset -12
    easein_quad 0.10 yoffset 0

transform sprite_shy:
    subpixel True
    xoffset 0
    ease 0.12 xoffset -10
    ease 0.16 xoffset 10
    ease 0.14 xoffset -6
    ease 0.12 xoffset 0

transform sprite_shock:
    subpixel True
    yoffset 0
    linear 0.05 yoffset -18 xoffset -8
    linear 0.05 yoffset 6 xoffset 8
    linear 0.05 yoffset -8 xoffset -4
    linear 0.05 yoffset 0 xoffset 0

transform sprite_closer:
    subpixel True
    easein_cubic 0.45 zoom 1.10 yoffset 32

transform sprite_step_back:
    subpixel True
    easeout_cubic 0.45 zoom 1.0 yoffset 0

## ---------------------------------------------------------------------------
## 4. ENGINE_CONTRACT 第 6 节全部主题转场
## ---------------------------------------------------------------------------

define sunlight_fade = Fade(0.42, 0.16, 0.54, color="#FFF8EE")
define ocean_dissolve = Dissolve(0.65)
define glass_flash = Fade(0.10, 0.04, 0.36, color="#E4F4FF")
define tram_wipe = CropMove(0.58, "wiperight")
define petal_dissolve = Dissolve(0.75)
define dream_fade = Fade(0.65, 0.25, 0.72, color="#FCE8F0")
define sunset_fade = Fade(0.45, 0.18, 0.55, color="#F29AB8")
define night_fade = Fade(0.50, 0.20, 0.55, color="#1A2B4C")
define breeze_wipe = CropMove(0.55, "wiperight")
