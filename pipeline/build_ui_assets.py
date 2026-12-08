#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
《汐见风铃与盛夏微光》手工精细主题 UI 资产生成管线 (v3 完整旗舰版)
====================================================================
核心特性：
  1. 彻底零圆角胶囊 AI 味：日系电影日历雾带 / 浮嵌快捷光带 / 宽敞风铃短册好感缎带 / 羽化璃光选项丝带
  2. 双语 + 纯日配架构：为 5 位主役生成 `name_bi_*.png`（日文渐变主名+假名/中文副注）、`name_ja_*.png`、`name_zh_*.png`
  3. 旧玻璃花房彩窗 × 夏日临海手账对话框 (`textbox_base.png`, 1780×286) + 立体摇曳琉璃风铃挂件
  4. 创意非对称主界面资产：花房彩窗上檐横梁 + 错落悬垂「琉璃风铃短册书签」按钮 + 艺体书名徽标 + True Epilogue 星光书签
  5. 精细分栏设置页卡片与平直羽化选卡 (`prefs_card.png`, `pref_tab_*.png`)
  6. 同步渲染 3 张 1920×1080 实机组件高清预览图（含最长双语字数防超框极限实测）：
     - `docs/ui_preview_mockup.png`
     - `docs/ui_main_menu_preview.png`
     - `docs/ui_preferences_preview.png`
"""

from __future__ import annotations

import math
import os
from pathlib import Path
from typing import List, Sequence, Tuple

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

# ---------------------------------------------------------------------------
# Paths & Palette (严格对齐 STYLE_BIBLE.json)
# ---------------------------------------------------------------------------
PROJECT_ROOT = Path(__file__).resolve().parent.parent
GAME_DIR = PROJECT_ROOT / "game"
GUI_DIR = GAME_DIR / "gui"
BUTTON_DIR = GUI_DIR / "button"
BAR_DIR = GUI_DIR / "bar"
TEXTBOX_DIR = GUI_DIR / "textbox"
COLLAGE_DIR = GUI_DIR / "menu_collage"
ICONS_DIR = GUI_DIR / "icons"
SLIDER_DIR = GUI_DIR / "slider"
SCROLLBAR_DIR = GUI_DIR / "scrollbar"
CURSOR_DIR = GUI_DIR / "cursor"
OVERLAY_DIR = GUI_DIR / "overlay"
FONTS_DIR = GAME_DIR / "fonts"
DOCS_DIR = PROJECT_ROOT / "docs"

SKY_BLUE = (88, 166, 232)       # #58A6E8
SKY_BRIGHT = (146, 212, 255)    # #92D4FF
SKY_PALE = (206, 238, 255)      # #CEEEFF
CREAM = (255, 248, 238)         # #FFF8EE
CREAM_WARM = (255, 240, 214)    # #FFF0D6
SAKURA = (242, 154, 184)        # #F29AB8
SAKURA_BRIGHT = (255, 198, 218) # #FFC6DA
DEEP_INDIGO = (26, 43, 76)      # #1A2B4C
DEEP_NAVY = (12, 24, 48)        # #0C1830
GOLD = (233, 200, 139)          # #E9C88B
GOLD_BRIGHT = (252, 234, 188)   # #FCEABC
GOLD_DEEP = (188, 144, 82)      # #BC9052
SEAFOAM = (138, 228, 224)       # #8AE4E0
WHITE = (255, 255, 255)


def ensure_dirs() -> None:
    for d in (
        GUI_DIR, BUTTON_DIR, BAR_DIR, TEXTBOX_DIR, COLLAGE_DIR, ICONS_DIR, SLIDER_DIR,
        SCROLLBAR_DIR, CURSOR_DIR, OVERLAY_DIR, DOCS_DIR
    ):
        d.mkdir(parents=True, exist_ok=True)


def rgba(rgb: Tuple[int, int, int], a: int) -> Tuple[int, int, int, int]:
    return (rgb[0], rgb[1], rgb[2], max(0, min(255, int(a))))


def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


def lerp_color(c1: Sequence[int], c2: Sequence[int], t: float) -> Tuple[int, ...]:
    t = max(0.0, min(1.0, t))
    return tuple(int(round(lerp(a, b, t))) for a, b in zip(c1, c2))


def load_font(name: str, size: int) -> ImageFont.FreeTypeFont:
    path = FONTS_DIR / name
    if path.exists():
        return ImageFont.truetype(str(path), size)
    for fallback in (
        r"C:\Windows\Fonts\msyh.ttc",
        r"C:\Windows\Fonts\simhei.ttf",
        r"C:\Windows\Fonts\arial.ttf",
    ):
        if os.path.exists(fallback):
            return ImageFont.truetype(fallback, size)
    return ImageFont.load_default()


# ---------------------------------------------------------------------------
# Alpha-Safe Vector, Gradient & Feathered Mist Helpers
# ---------------------------------------------------------------------------
def linear_gradient_v(w: int, h: int, stops: List[Tuple[float, Tuple[int, int, int, int]]]) -> Image.Image:
    strip = Image.new("RGBA", (1, h), (0, 0, 0, 0))
    px = strip.load()
    for y in range(h):
        t = y / max(1, h - 1)
        c = stops[-1][1]
        for i in range(len(stops) - 1):
            t0, c0 = stops[i]
            t1, c1 = stops[i + 1]
            if t0 <= t <= t1:
                c = lerp_color(c0, c1, (t - t0) / max(1e-6, t1 - t0))
                break
        px[0, y] = c
    return strip.resize((w, h), Image.Resampling.BILINEAR)


def linear_gradient_h(w: int, h: int, stops: List[Tuple[float, Tuple[int, int, int, int]]]) -> Image.Image:
    strip = Image.new("RGBA", (w, 1), (0, 0, 0, 0))
    px = strip.load()
    for x in range(w):
        t = x / max(1, w - 1)
        c = stops[-1][1]
        for i in range(len(stops) - 1):
            t0, c0 = stops[i]
            t1, c1 = stops[i + 1]
            if t0 <= t <= t1:
                c = lerp_color(c0, c1, (t - t0) / max(1e-6, t1 - t0))
                break
        px[x, 0] = c
    return strip.resize((w, h), Image.Resampling.BILINEAR)


def radial_glow(size: int, color: Tuple[int, int, int], max_alpha: int = 200, power: float = 2.0) -> Image.Image:
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    px = img.load()
    half = (size - 1) / 2.0
    for y in range(size):
        dy = (y - half) / half
        for x in range(size):
            dx = (x - half) / half
            d = math.hypot(dx, dy)
            if d < 1.0:
                px[x, y] = (color[0], color[1], color[2], int(max_alpha * ((1.0 - d) ** power)))
    return img


def composite_glow(canvas: Image.Image, cx: float, cy: float, radius: int, color: Tuple[int, int, int], max_alpha: int = 160, power: float = 2.2) -> None:
    glow = radial_glow(radius * 2, color, max_alpha=max_alpha, power=power)
    layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    layer.paste(glow, (int(cx - radius), int(cy - radius)))
    canvas.alpha_composite(layer)


def apply_mask(img: Image.Image, mask_l: Image.Image) -> Image.Image:
    r, g, b, a = img.split()
    return Image.merge("RGBA", (r, g, b, ImageChops.multiply(a, mask_l)))


def feathered_mist_mask(w: int, h: int, pad_x: int, pad_y: int, blur_r: float, max_val: int = 255, ellipse: bool = False) -> Image.Image:
    m = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(m)
    box = [pad_x, pad_y, w - pad_x, h - pad_y]
    if ellipse:
        d.ellipse(box, fill=max_val)
    else:
        d.rounded_rectangle(box, radius=min(w, h) // 3, fill=max_val)
    return m.filter(ImageFilter.GaussianBlur(blur_r))


def draw_fading_hline(canvas: Image.Image, x0: int, x1: int, y: int, color: Tuple[int, int, int], max_alpha: int = 230, thickness: int = 2, peak_pos: float = 0.5) -> None:
    length = max(2, x1 - x0)
    bar = linear_gradient_h(
        length, thickness,
        [
            (0.0, rgba(color, 0)),
            (max(0.08, peak_pos * 0.45), rgba(color, int(max_alpha * 0.72))),
            (peak_pos, rgba(color, max_alpha)),
            (min(0.92, peak_pos + (1.0 - peak_pos) * 0.55), rgba(color, int(max_alpha * 0.72))),
            (1.0, rgba(color, 0)),
        ],
    )
    layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    layer.paste(bar, (x0, y - thickness // 2))
    canvas.alpha_composite(layer)


def rounded_chamfer_polygon(x0: float, y0: float, x1: float, y1: float, cut: float) -> List[Tuple[float, float]]:
    return [
        (x0 + cut, y0), (x1 - cut, y0), (x1, y0 + cut), (x1, y1 - cut),
        (x1 - cut, y1), (x0 + cut, y1), (x0, y1 - cut), (x0, y0 + cut),
    ]


def draw_four_point_star(draw, cx, cy, rx, ry, inner_ratio=0.24, fill=None, outline=None, width=1):
    ix, iy = rx * inner_ratio, ry * inner_ratio
    pts = [
        (cx, cy - ry), (cx + ix, cy - iy), (cx + rx, cy), (cx + ix, cy + iy),
        (cx, cy + ry), (cx - ix, cy + iy), (cx - rx, cy), (cx - ix, cy - iy),
    ]
    if fill:
        draw.polygon(pts, fill=fill)
    if outline:
        draw.line(pts + [pts[0]], fill=outline, width=width, joint="curve")


def draw_diamond(draw, cx, cy, rx, ry, fill=None, outline=None, width=2):
    pts = [(cx, cy - ry), (cx + rx, cy), (cx, cy + ry), (cx - rx, cy)]
    if fill:
        draw.polygon(pts, fill=fill)
    if outline:
        draw.line(pts + [pts[0]], fill=outline, width=width)


def draw_five_star(draw, cx, cy, r_outer, r_inner, angle_deg=-90.0, fill=None, outline=None, width=2):
    pts = []
    for i in range(10):
        ang = math.radians(angle_deg + i * 36.0)
        r = r_outer if i % 2 == 0 else r_inner
        pts.append((cx + math.cos(ang) * r, cy + math.sin(ang) * r))
    if fill:
        draw.polygon(pts, fill=fill)
    if outline:
        draw.line(pts + [pts[0]], fill=outline, width=width)


def draw_wave_line(draw, x0, x1, y_base, amp, freq, phase, color, width=3, steps=80):
    pts = [(lerp(x0, x1, i / steps), y_base + math.sin((i / steps) * freq * math.tau + phase) * amp) for i in range(steps + 1)]
    draw.line(pts, fill=color, width=width, joint="curve")


def bezier_quad(p0, p1, p2, steps=32):
    return [((1 - i / steps) ** 2 * p0[0] + 2 * (1 - i / steps) * (i / steps) * p1[0] + (i / steps) ** 2 * p2[0],
             (1 - i / steps) ** 2 * p0[1] + 2 * (1 - i / steps) * (i / steps) * p1[1] + (i / steps) ** 2 * p2[1])
            for i in range(steps + 1)]


def bezier_cubic(p0, p1, p2, p3, steps=40):
    pts = []
    for i in range(steps + 1):
        t = i / steps
        u = 1.0 - t
        pts.append(((u**3) * p0[0] + 3 * (u**2) * t * p1[0] + 3 * u * (t**2) * p2[0] + (t**3) * p3[0],
                    (u**3) * p0[1] + 3 * (u**2) * t * p1[1] + 3 * u * (t**2) * p2[1] + (t**3) * p3[1]))
    return pts


def render_gradient_text(
    canvas: Image.Image,
    pos: Tuple[int, int],
    text: str,
    font: ImageFont.FreeTypeFont,
    grad_stops: List[Tuple[float, Tuple[int, int, int, int]]],
    stroke_color: Tuple[int, int, int] = (12, 24, 50),
    stroke_w: int = 4,
    shadow_blur: int = 5,
) -> Tuple[int, int, int, int]:
    """Composite crisp gradient text with precision deep-indigo contour + soft halo shadow."""
    cw, ch = canvas.size
    tx, ty = pos
    bb = ImageDraw.Draw(Image.new("L", (10, 10), 0)).textbbox((0, 0), text, font=font)

    # Soft halo shadow
    if shadow_blur > 0:
        sh = Image.new("L", (cw, ch), 0)
        ImageDraw.Draw(sh).text((tx, ty + 3), text, font=font, fill=240, stroke_width=stroke_w + 3, stroke_fill=240)
        sh = sh.filter(ImageFilter.GaussianBlur(shadow_blur))
        canvas.alpha_composite(apply_mask(Image.new("RGBA", (cw, ch), rgba(stroke_color, 215)), sh))

    # Crisp outline contour
    if stroke_w > 0:
        st = Image.new("L", (cw, ch), 0)
        ImageDraw.Draw(st).text((tx, ty), text, font=font, fill=255, stroke_width=stroke_w, stroke_fill=255)
        canvas.alpha_composite(apply_mask(Image.new("RGBA", (cw, ch), rgba(stroke_color, 248)), st))

    # Radiant gradient fill
    fm = Image.new("L", (cw, ch), 0)
    ImageDraw.Draw(fm).text((tx, ty), text, font=font, fill=255)
    y0 = max(0, ty + bb[1])
    y1 = min(ch - 1, ty + bb[3])
    g_layer = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    g_layer.paste(linear_gradient_v(cw, max(1, y1 - y0), grad_stops), (0, y0))
    canvas.alpha_composite(apply_mask(g_layer, fm))
    return (tx + bb[0], ty + bb[1], tx + bb[2], ty + bb[3])


# ---------------------------------------------------------------------------
# Handcrafted Micro-Motif Painters
# ---------------------------------------------------------------------------
def draw_seashell(layer, cx, cy, scale, angle_deg=-12.0, alpha_scale=1.0):
    sz = int(160 * scale)
    sub = Image.new("RGBA", (sz, sz), (0, 0, 0, 0))
    d = ImageDraw.Draw(sub)
    ox, oy, r = sz * 0.5, sz * 0.72, sz * 0.42
    fan_pts = [(ox, oy + r * 0.12)]
    for i in range(8):
        ang = math.radians(-155 + i * (130.0 / 7))
        if i > 0:
            ma = math.radians(-155 + (i - 0.5) * (130.0 / 7))
            fan_pts.append((ox + math.cos(ma) * r * 1.09, oy + math.sin(ma) * r * 1.09))
        fan_pts.append((ox + math.cos(ang) * r, oy + math.sin(ang) * r))
    d.polygon(fan_pts, fill=rgba(CREAM, int(68 * alpha_scale)))
    d.polygon([(ox - r * 0.24, oy + r * 0.08), (ox + r * 0.24, oy + r * 0.08), (ox + r * 0.14, oy + r * 0.22), (ox - r * 0.14, oy + r * 0.22)],
              fill=rgba(SAKURA_BRIGHT, int(92 * alpha_scale)), outline=rgba(GOLD_BRIGHT, int(175 * alpha_scale)))
    d.line(fan_pts + [fan_pts[0]], fill=rgba(GOLD_BRIGHT, int(195 * alpha_scale)), width=max(2, int(2.6 * scale)), joint="curve")
    for i in range(1, 7):
        ang = math.radians(-155 + i * (130.0 / 7))
        d.line([(ox, oy + r * 0.06), (ox + math.cos(ang) * r * 0.94, oy + math.sin(ang) * r * 0.94)], fill=rgba(GOLD, int(140 * alpha_scale)), width=max(1, int(1.8 * scale)))
    d.ellipse([ox - 7 * scale, oy - 4 * scale, ox + 7 * scale, oy + 10 * scale], fill=rgba(WHITE, int(210 * alpha_scale)), outline=rgba(GOLD_BRIGHT, int(185 * alpha_scale)), width=1)
    rot = sub.rotate(angle_deg, resample=Image.Resampling.BICUBIC, expand=True)
    tmp = Image.new("RGBA", layer.size, (0, 0, 0, 0))
    tmp.paste(rot, (int(cx - rot.width / 2), int(cy - rot.height / 2)))
    layer.alpha_composite(tmp)


def draw_origami_star(layer, cx, cy, r, angle_deg=16.0, fill_rgb=SAKURA_BRIGHT, alpha_scale=1.0):
    sz = int(r * 3.2)
    sub = Image.new("RGBA", (sz, sz), (0, 0, 0, 0))
    d = ImageDraw.Draw(sub)
    ox = oy = sz / 2.0
    outer_pts = [(ox + math.cos(math.radians(-90 + i * 72)) * r, oy + math.sin(math.radians(-90 + i * 72)) * r) for i in range(5)]
    inner_pts = [(ox + math.cos(math.radians(-54 + i * 72)) * r * 0.48, oy + math.sin(math.radians(-54 + i * 72)) * r * 0.48) for i in range(5)]
    poly = [p for pair in zip(outer_pts, inner_pts) for p in pair]
    d.polygon(poly, fill=rgba(fill_rgb, int(105 * alpha_scale)))
    for i in range(5):
        d.polygon([outer_pts[i], inner_pts[i], (ox, oy)], fill=rgba(CREAM, int(62 * alpha_scale)))
        d.line([(ox, oy), outer_pts[i]], fill=rgba(GOLD_BRIGHT, int(155 * alpha_scale)), width=2)
    d.line(poly + [poly[0]], fill=rgba(GOLD_BRIGHT, int(195 * alpha_scale)), width=2)
    rot = sub.rotate(angle_deg, resample=Image.Resampling.BICUBIC, expand=True)
    tmp = Image.new("RGBA", layer.size, (0, 0, 0, 0))
    tmp.paste(rot, (int(cx - rot.width / 2), int(cy - rot.height / 2)))
    layer.alpha_composite(tmp)


def draw_origami_crane(layer, cx, cy, scale=1.0, angle_deg=-10.0, alpha_scale=0.92):
    sz = int(170 * scale)
    sub = Image.new("RGBA", (sz, sz), (0, 0, 0, 0))
    d = ImageDraw.Draw(sub)
    ox, oy = sz * 0.5, sz * 0.56
    pt = lambda dx, dy: (ox + dx * scale, oy + dy * scale)
    d.polygon([pt(-8, -4), pt(-48, -44), pt(4, -22), pt(18, 2)], fill=rgba(SKY_PALE, int(115 * alpha_scale)), outline=rgba(GOLD_BRIGHT, int(175 * alpha_scale)))
    d.polygon([pt(12, 4), pt(54, -36), pt(26, 8)], fill=rgba(CREAM, int(125 * alpha_scale)), outline=rgba(GOLD_BRIGHT, int(180 * alpha_scale)))
    d.polygon([pt(-14, 4), pt(-44, -22), pt(-56, -15), pt(-40, -10), pt(-22, 12)], fill=rgba(CREAM, int(145 * alpha_scale)), outline=rgba(GOLD_BRIGHT, int(195 * alpha_scale)))
    d.polygon([pt(-22, 10), pt(2, -8), pt(28, 6), pt(2, 22)], fill=rgba(SAKURA_BRIGHT, int(125 * alpha_scale)), outline=rgba(GOLD_BRIGHT, int(205 * alpha_scale)))
    d.polygon([pt(-6, 4), pt(26, -46), pt(38, -14), pt(12, 10)], fill=rgba(CREAM, int(165 * alpha_scale)), outline=rgba(GOLD_BRIGHT, int(210 * alpha_scale)))
    d.line([pt(-6, 4), pt(26, -46)], fill=rgba(WHITE, int(210 * alpha_scale)), width=2)
    rot = sub.rotate(angle_deg, resample=Image.Resampling.BICUBIC, expand=True)
    tmp = Image.new("RGBA", layer.size, (0, 0, 0, 0))
    tmp.paste(rot, (int(cx - rot.width / 2), int(cy - rot.height / 2)))
    layer.alpha_composite(tmp)


def draw_compass_dial(layer, cx, cy, r, alpha_scale=0.72):
    d = ImageDraw.Draw(layer)
    c_main, c_soft = rgba(GOLD_BRIGHT, int(110 * alpha_scale)), rgba(SKY_PALE, int(85 * alpha_scale))
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=c_main, width=2)
    d.ellipse([cx - int(r * 0.76), cy - int(r * 0.76), cx + int(r * 0.76), cy + int(r * 0.76)], outline=c_soft, width=1)
    for i in range(24):
        ang = math.radians(i * 15)
        r0 = r * (0.80 if i % 6 == 0 else 0.88)
        d.line([(cx + math.cos(ang) * r0, cy + math.sin(ang) * r0), (cx + math.cos(ang) * r, cy + math.sin(ang) * r)],
               fill=c_main if i % 6 == 0 else c_soft, width=2 if i % 6 == 0 else 1)
    draw_four_point_star(d, cx, cy, r * 0.56, r * 0.56, inner_ratio=0.16, fill=rgba(GOLD_BRIGHT, int(65 * alpha_scale)), outline=c_main, width=1)


def draw_postmark_stamp(layer, cx, cy, radius, angle_deg=-10.0, alpha_scale=1.0):
    w, h = int(radius * 5.2), int(radius * 2.8)
    sub = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(sub)
    ox, oy = int(w * 0.68), int(h * 0.50)
    ink, ink_soft, ink_accent = rgba(GOLD_BRIGHT, int(142 * alpha_scale)), rgba(GOLD, int(98 * alpha_scale)), rgba(SKY_PALE, int(115 * alpha_scale))
    d.ellipse([ox - radius, oy - radius, ox + radius, oy + radius], outline=ink, width=3)
    d.ellipse([ox - radius + 7, oy - radius + 7, ox + radius - 7, oy + radius - 7], outline=ink_soft, width=2)
    ir = int(radius * 0.62)
    d.ellipse([ox - ir, oy - ir, ox + ir, oy + ir], outline=ink_soft, width=2)
    f_tiny = load_font("NotoSansSC-Bold.ttf", max(12, int(radius * 0.21)))
    f_mid = load_font("NotoSerifSC-Bold.ttf", max(14, int(radius * 0.25)))
    d.line([(ox - ir + 6, oy - 15), (ox + ir - 6, oy - 15)], fill=ink_soft, width=2)
    d.line([(ox - ir + 6, oy + 15), (ox + ir - 6, oy + 15)], fill=ink_soft, width=2)
    bb = d.textbbox((0, 0), "08 · 15", font=f_mid)
    d.text((ox - (bb[2] - bb[0]) / 2, oy - (bb[3] - bb[1]) / 2 - 3), "08 · 15", font=f_mid, fill=ink)
    for label, yy in [("汐见町", oy - radius + 12), ("夏风邮戳", oy + radius - 28)]:
        bb1 = d.textbbox((0, 0), label, font=f_tiny)
        d.text((ox - (bb1[2] - bb1[0]) / 2, yy), label, font=f_tiny, fill=ink)
    draw_four_point_star(d, ox - radius + 18, oy, 7, 7, fill=ink)
    draw_four_point_star(d, ox + radius - 18, oy, 7, 7, fill=ink)
    for row_idx in range(-2, 3):
        draw_wave_line(d, ox - radius * 2.8, ox - radius - 10, oy + row_idx * 13, 4.5, 2.2, row_idx * 0.35, ink_accent if row_idx % 2 == 0 else ink_soft, 2, 48)
    rot = sub.rotate(angle_deg, resample=Image.Resampling.BICUBIC, expand=True)
    tmp = Image.new("RGBA", layer.size, (0, 0, 0, 0))
    tmp.paste(rot, (int(cx - rot.width / 2), int(cy - rot.height / 2)))
    layer.alpha_composite(tmp)


def draw_vintage_tram_ticket(layer, cx, cy, angle_deg=-13.0):
    tw, th = 276, 134
    sub = Image.new("RGBA", (tw + 32, th + 32), (0, 0, 0, 0))
    ox, oy = 16, 16
    m = Image.new("L", sub.size, 0)
    md = ImageDraw.Draw(m)
    md.rounded_rectangle([ox, oy, ox + tw, oy + th], radius=10, fill=255)
    md.ellipse([ox + tw - 12, oy + th // 2 - 14, ox + tw + 12, oy + th // 2 + 14], fill=0)
    for py in range(oy + 14, oy + th - 10, 16):
        md.ellipse([ox - 5, py - 5, ox + 5, py + 5], fill=0)
    sh = m.filter(ImageFilter.GaussianBlur(7))
    sub.alpha_composite(apply_mask(Image.new("RGBA", sub.size, rgba(DEEP_NAVY, 155)), sh))
    paper = linear_gradient_v(sub.width, sub.height, [(0.0, rgba((255, 250, 240), 240)), (0.6, rgba((248, 236, 214), 236)), (1.0, rgba((238, 220, 194), 234))])
    pd = ImageDraw.Draw(paper)
    pd.rectangle([ox, oy + 16, ox + tw, oy + 24], fill=rgba((224, 108, 128), 210))
    pd.rectangle([ox, oy + 28, ox + tw, oy + 33], fill=rgba(SKY_BLUE, 210))
    pd.rectangle([ox, oy + th - 20, ox + tw, oy + th - 14], fill=rgba(SKY_BLUE, 185))
    for py in range(oy + 40, oy + th - 24, 10):
        pd.line([(ox + tw - 66, py), (ox + tw - 66, py + 4)], fill=rgba(GOLD_DEEP, 165), width=2)
    pd.text((ox + 22, oy + 42), "汐见临海电车", font=load_font("NotoSerifSC-Bold.ttf", 22), fill=rgba(DEEP_INDIGO, 225))
    pd.text((ox + 22, oy + 72), "汐见临海线 · 单程车票", font=load_font("NotoSansSC-Bold.ttf", 14), fill=rgba((62, 104, 156), 215))
    pd.text((ox + 22, oy + 92), "夏字第 0815 号", font=load_font("NotoSansSC-Bold.ttf", 15), fill=rgba((188, 92, 112), 200))
    draw_wave_line(pd, ox + tw - 54, ox + tw - 16, oy + 74, 4, 1.4, 0.0, rgba(SKY_BLUE, 200), 2, 18)
    draw_four_point_star(pd, ox + tw - 35, oy + 52, 8, 8, fill=rgba(GOLD_DEEP, 210))
    sub.alpha_composite(apply_mask(paper, m))
    ImageDraw.Draw(sub).rounded_rectangle([ox, oy, ox + tw, oy + th], radius=10, outline=rgba(GOLD_BRIGHT, 210), width=2)
    rot = sub.rotate(angle_deg, resample=Image.Resampling.BICUBIC, expand=True)
    tmp = Image.new("RGBA", layer.size, (0, 0, 0, 0))
    tmp.paste(rot, (int(cx - rot.width / 2), int(cy - rot.height / 2)))
    layer.alpha_composite(tmp)


def draw_glass_marble(layer, cx, cy, r, main_rgb, core_rgb):
    composite_glow(layer, cx + r * 0.25, cy + r * 0.35, int(r * 1.9), main_rgb, max_alpha=115, power=2.0)
    sz = r * 4
    sub = Image.new("RGBA", (sz, sz), (0, 0, 0, 0))
    ox = oy = sz // 2
    m = Image.new("L", (sz, sz), 0)
    ImageDraw.Draw(m).ellipse([ox - r, oy - r, ox + r, oy + r], fill=255)
    body = Image.new("RGBA", (sz, sz), (0, 0, 0, 0))
    px = body.load()
    for y in range(ox - r, ox + r + 1):
        dy = (y - oy) / r
        for x in range(ox - r, ox + r + 1):
            dx = (x - ox) / r
            dist = math.hypot(dx, dy)
            if dist <= 1.0:
                caustic = max(0.0, 1.0 - math.hypot(dx - 0.28, dy - 0.34) * 1.45)
                col = lerp_color(main_rgb, core_rgb, min(1.0, caustic * 0.85 + (1.0 - dist) * 0.35))
                col = lerp_color(col, WHITE, min(1.0, caustic * 0.7 + (dist ** 2.6) * 0.25))
                px[x, y] = (col[0], col[1], col[2], int(lerp(185, 245, dist)))
    sub.alpha_composite(apply_mask(body, m))
    d = ImageDraw.Draw(sub)
    d.ellipse([ox - int(r * 0.52), oy - int(r * 0.56), ox - int(r * 0.14), oy - int(r * 0.22)], fill=rgba(WHITE, 238))
    d.ellipse([ox + int(r * 0.16), oy + int(r * 0.22), ox + int(r * 0.42), oy + int(r * 0.44)], fill=rgba(CREAM, 195))
    d.ellipse([ox - r, oy - r, ox + r, oy + r], outline=rgba(WHITE, 215), width=2)
    tmp = Image.new("RGBA", layer.size, (0, 0, 0, 0))
    tmp.paste(sub, (int(cx - ox), int(cy - oy)))
    layer.alpha_composite(tmp)


def draw_botanical_rose_vine(layer, x_start, y_start, flip_x=False, alpha=34):
    d = ImageDraw.Draw(layer)
    sx = -1 if flip_x else 1
    col_stem, col_petal = rgba(SKY_PALE, alpha), rgba(CREAM, int(alpha * 1.25))
    v1 = bezier_cubic((x_start, y_start), (x_start + sx * 120, y_start - 95), (x_start + sx * 240, y_start - 15), (x_start + sx * 340, y_start - 125), steps=44)
    d.line(v1, fill=col_stem, width=3, joint="curve")
    for frac, side in [(0.24, -1), (0.48, 1), (0.72, -1), (0.88, 1)]:
        lx, ly = v1[int(frac * (len(v1) - 1))]
        ang = math.radians((-55 if side < 0 else 35) if not flip_x else (235 if side < 0 else 145))
        d.polygon([(lx, ly), (lx + math.cos(ang - 0.5) * 24, ly + math.sin(ang - 0.5) * 24),
                   (lx + math.cos(ang) * 44, ly + math.sin(ang) * 44), (lx + math.cos(ang + 0.5) * 24, ly + math.sin(ang + 0.5) * 24)], fill=col_stem)
    rx, ry = v1[int(0.35 * len(v1))]
    for ring_r, cnt, offset in [(28, 6, 0), (16, 5, 22)]:
        for i in range(cnt):
            a = math.radians(offset + i * (360.0 / cnt))
            px, py = rx + math.cos(a) * ring_r * 0.55, ry + math.sin(a) * ring_r * 0.55
            d.ellipse([px - ring_r * 0.45, py - ring_r * 0.45, px + ring_r * 0.45, py + ring_r * 0.45], outline=col_petal, width=2)


# ---------------------------------------------------------------------------
# 1. TEXTBOX & DIMENSIONAL WINDCHIME SUITE
# ---------------------------------------------------------------------------
def build_textbox_base() -> None:
    """1780x326 flagship conservatory stained-glass & summer keepsake textbox (roomy for up to 1.40x font scale)."""
    W, H, S = 1780, 326, 2
    cw, ch = W * S, H * S
    canvas = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    x0, y0, x1, y1 = 96, 60, cw - 86, ch - 36
    body_poly = [(x0 + 30, y0), (x1 - 48, y0), (x1, y0 + 44), (x1, y1 - 28), (x1 - 30, y1), (x0 + 52, y1), (x0, y1 - 46), (x0, y0 + 28)]

    sm = Image.new("L", (cw, ch), 0)
    ImageDraw.Draw(sm).polygon([(px, py + 12) for px, py in body_poly], fill=150)
    canvas.alpha_composite(apply_mask(Image.new("RGBA", (cw, ch), rgba(DEEP_NAVY, 255)), sm.filter(ImageFilter.GaussianBlur(18))))

    body_mask = Image.new("L", (cw, ch), 0)
    ImageDraw.Draw(body_mask).polygon(body_poly, fill=255)
    glass = linear_gradient_v(cw, ch, [(0.0, rgba((48, 96, 152), 214)), (0.18, rgba((28, 60, 106), 220)), (0.56, rgba((18, 36, 70), 228)), (1.0, rgba((13, 25, 50), 238))])
    composite_glow(glass, x0 + 420, y0 + 36, 560, SKY_BRIGHT, max_alpha=74, power=2.0)
    composite_glow(glass, x1 - 340, y1 - 44, 520, SAKURA, max_alpha=62, power=2.1)
    composite_glow(glass, (x0 + x1) * 0.50, y0 - 10, 660, CREAM, max_alpha=54, power=2.2)

    beams = Image.new("RGBA", (cw, ch), (255, 250, 244, 0))
    bd = ImageDraw.Draw(beams)
    for bx, bw, col in [(360, 165, rgba(SKY_PALE, 24)), (560, 68, rgba(CREAM, 24)), (1340, 210, rgba(SEAFOAM, 18)), (1580, 95, rgba(GOLD_BRIGHT, 16)), (2520, 175, rgba(SAKURA_BRIGHT, 22)), (2770, 90, rgba(GOLD_BRIGHT, 22))]:
        bd.polygon([(bx, y0 - 20), (bx + bw, y0 - 20), (bx + bw - 280, y1 + 20), (bx - 280, y1 + 20)], fill=col)
    glass.alpha_composite(beams.filter(ImageFilter.GaussianBlur(12)))

    # Conservatory stained-glass lancet arch frieze along top
    eave = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    ed = ImageDraw.Draw(eave)
    eave_h, step_x = 46, 132
    fcols = [rgba(SKY_PALE, 42), rgba(CREAM, 36), rgba(SEAFOAM, 34), rgba(SAKURA_BRIGHT, 34), rgba(GOLD_BRIGHT, 36)]
    for idx_f, fx in enumerate(range(int(x0 + 84), int(x1 - 180), step_x)):
        arch = bezier_quad((fx, y0 + eave_h), (fx + step_x * 0.5, y0 - 6), (fx + step_x, y0 + eave_h), steps=16)
        ed.polygon([(fx, y0 + eave_h)] + arch + [(fx + step_x, y0 + eave_h)], fill=fcols[idx_f % len(fcols)])
        ed.line(arch, fill=rgba(GOLD_BRIGHT, 92), width=2)
        draw_diamond(ed, fx, y0 + 18, 6, 10, fill=rgba(CREAM, 72), outline=rgba(GOLD_BRIGHT, 105), width=1)
    ed.line([(x0 + 40, y0 + eave_h), (x1 - 40, y0 + eave_h)], fill=rgba(GOLD_BRIGHT, 88), width=2)
    glass.alpha_composite(eave)

    # Subtle internal ripples, etched conservatory white-rose vines & journal dot-grid
    tex = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    td = ImageDraw.Draw(tex)
    for ry, ph in [(y0 + 115, 0.4), (y0 + 215, 1.9), (y0 + 325, 3.1)]:
        draw_wave_line(td, x0 + 180, x1 - 280, ry, 11, 4.5, ph, rgba(SKY_PALE, 16), 3, 120)
    draw_botanical_rose_vine(tex, x0 + 92, y1 - 36, flip_x=False, alpha=34)
    draw_botanical_rose_vine(tex, x1 - 92, y0 + 188, flip_x=True, alpha=28)
    for row_y in (y0 + 168, y0 + 258, y0 + 348):
        td.line([(x0 + 260, row_y), (x1 - 360, row_y)], fill=rgba(CREAM, 18), width=2)
        for dx in range(int(x0 + 280), int(x1 - 380), 48):
            td.ellipse([dx - 1, row_y - 1, dx + 1, row_y + 1], fill=rgba(GOLD_BRIGHT, 32))
    glass.alpha_composite(tex)

    # Bottom-right sea-breeze starlight ecology corner
    deco = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    dd = ImageDraw.Draw(deco)
    draw_compass_dial(deco, x1 - 540, y1 - 110, r=92, alpha_scale=0.68)
    draw_wave_line(dd, x1 - 1140, x1 - 34, y1 - 50, 14, 3.4, 0.2, rgba(SKY_BRIGHT, 88), 4, 130)
    draw_wave_line(dd, x1 - 960, x1 - 32, y1 - 30, 10, 2.9, 1.4, rgba(SEAFOAM, 74), 3, 110)
    draw_wave_line(dd, x1 - 800, x1 - 46, y1 - 72, 8, 2.5, 2.5, rgba(GOLD_BRIGHT, 64), 2, 95)
    for fx, fy, fr, fc, fa in [(x1 - 920, y1 - 68, 5, SKY_PALE, 140), (x1 - 835, y1 - 86, 4, CREAM, 130), (x1 - 730, y1 - 54, 6, GOLD_BRIGHT, 155), (x1 - 645, y1 - 80, 4, SAKURA_BRIGHT, 145), (x1 - 540, y1 - 46, 5, SKY_PALE, 140), (x1 - 430, y1 - 96, 5, GOLD_BRIGHT, 150), (x1 - 315, y1 - 52, 4, CREAM, 135), (x1 - 195, y1 - 92, 6, SEAFOAM, 160)]:
        dd.ellipse([fx - fr, fy - fr, fx + fr, fy + fr], fill=rgba(fc, fa))
    draw_four_point_star(dd, x1 - 685, y1 - 98, 12, 12, fill=rgba(CREAM, 155))
    draw_four_point_star(dd, x1 - 480, y1 - 74, 10, 10, fill=rgba(GOLD_BRIGHT, 160))
    draw_four_point_star(dd, x1 - 245, y1 - 128, 14, 14, fill=rgba(SKY_PALE, 155))
    draw_postmark_stamp(deco, x1 - 455, y1 - 122, radius=74, angle_deg=-9.0, alpha_scale=0.90)
    draw_origami_crane(deco, x1 - 285, y1 - 118, scale=0.88, angle_deg=-12.0, alpha_scale=0.95)
    draw_seashell(deco, x1 - 166, y1 - 88, scale=0.82, angle_deg=-14.0, alpha_scale=0.98)
    draw_origami_star(deco, x1 - 102, y1 - 154, r=26, angle_deg=18.0, fill_rgb=SAKURA_BRIGHT, alpha_scale=0.96)
    draw_origami_star(deco, x1 - 224, y1 - 48, r=18, angle_deg=-24.0, fill_rgb=GOLD_BRIGHT, alpha_scale=0.90)
    glass.alpha_composite(deco)
    canvas.alpha_composite(apply_mask(glass, body_mask))

    # Crisp filigree frame + top prism jewel + windchime brass hook
    frame = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    fd = ImageDraw.Draw(frame)
    fd.line(body_poly + [body_poly[0]], fill=rgba(SKY_PALE, 200), width=4, joint="curve")
    inset = 14
    in_poly = [(x0 + 36, y0 + inset), (x1 - 52, y0 + inset), (x1 - inset, y0 + 48), (x1 - inset, y1 - 34), (x1 - 36, y1 - inset), (x0 + 56, y1 - inset), (x0 + inset, y1 - 50), (x0 + inset, y0 + 34)]
    fd.line(in_poly + [in_poly[0]], fill=rgba(GOLD_BRIGHT, 185), width=2, joint="curve")
    draw_fading_hline(frame, int(x0 + 140), int(x1 - 140), int(y0 + 2), CREAM, max_alpha=230, thickness=4)
    draw_fading_hline(frame, int(x0 + 220), int(x1 - 220), int(y1 - 2), SAKURA_BRIGHT, max_alpha=155, thickness=3)
    mid_x = cw * 0.49
    for sgn in (-1, 1):
        fd.line(bezier_cubic((mid_x + sgn * 32, y0), (mid_x + sgn * 90, y0 - 16), (mid_x + sgn * 145, y0 + 10), (mid_x + sgn * 210, y0)), fill=rgba(GOLD_BRIGHT, 225), width=3)
        draw_diamond(fd, mid_x + sgn * 56, y0, 7, 7, fill=rgba(SKY_PALE, 235))
        draw_diamond(fd, mid_x + sgn * 124, y0, 5, 5, fill=rgba(SAKURA_BRIGHT, 225))
    draw_diamond(fd, mid_x, y0, 20, 22, fill=rgba(SKY_BRIGHT, 240), outline=rgba(GOLD_BRIGHT, 255), width=3)
    draw_four_point_star(fd, mid_x, y0, 26, 26, inner_ratio=0.20, fill=rgba(WHITE, 255))
    hook_x, hook_y = x1 - 76, y0 + 4
    fd.ellipse([hook_x - 14, hook_y - 14, hook_x + 14, hook_y + 14], fill=rgba(DEEP_INDIGO, 210), outline=rgba(GOLD_BRIGHT, 255), width=4)
    fd.ellipse([hook_x - 5, hook_y - 5, hook_x + 5, hook_y + 5], fill=rgba(CREAM, 245))
    canvas.alpha_composite(frame)

    # Bottom-Left "Summer Journal Keepsake Corner" (ticket, pressed petal & marbles cleanly separated!)
    keepsake = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    draw_vintage_tram_ticket(keepsake, x0 + 62, y1 - 32, angle_deg=-13.0)
    pm = Image.new("L", (80, 80), 0)
    ImageDraw.Draw(pm).polygon(bezier_cubic((40, 70), (14, 52), (16, 18), (35, 10), 20) + [(40, 20), (45, 10)] + bezier_cubic((45, 10), (64, 18), (66, 52), (40, 70), 20), fill=255)
    petal = apply_mask(linear_gradient_v(80, 80, [(0.1, rgba(CREAM, 240)), (0.6, rgba(SAKURA_BRIGHT, 232)), (0.95, rgba(SAKURA, 225))]), pm).rotate(28, resample=Image.Resampling.BICUBIC, expand=True)
    tmp_p = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    tmp_p.paste(petal, (int(x0 + 162), int(y1 - 92)))
    keepsake.alpha_composite(tmp_p)
    draw_glass_marble(keepsake, x0 + 216, y1 - 12, r=28, main_rgb=SKY_BRIGHT, core_rgb=SEAFOAM)
    draw_glass_marble(keepsake, x0 + 270, y1 + 4, r=19, main_rgb=SAKURA_BRIGHT, core_rgb=GOLD_BRIGHT)
    canvas.alpha_composite(keepsake)

    composite_glow(canvas, mid_x, y0, 54, CREAM, max_alpha=105, power=2.3)
    composite_glow(canvas, hook_x, hook_y, 38, GOLD_BRIGHT, max_alpha=85, power=2.3)
    canvas.resize((W, H), Image.Resampling.LANCZOS).save(TEXTBOX_DIR / "textbox_base.png")


def build_windchime_pendant() -> None:
    W, H, S = 164, 290, 2
    cw, ch = W * S, H * S
    canvas = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    cx = cw / 2.0
    composite_glow(canvas, cx, 192, 110, SKY_BRIGHT, max_alpha=88, power=2.1)
    composite_glow(canvas, cx, 425, 86, SAKURA_BRIGHT, max_alpha=54, power=2.2)

    cord = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    cd = ImageDraw.Draw(cord)
    cd.ellipse([cx - 15, 6, cx + 15, 36], outline=rgba(GOLD_BRIGHT, 255), width=5)
    cd.ellipse([cx - 9, 12, cx + 9, 30], outline=rgba(WHITE, 210), width=2)
    cd.line([(cx, 34), (cx, 94)], fill=rgba(SAKURA, 250), width=6)
    cd.line([(cx - 1, 34), (cx - 1, 94)], fill=rgba(CREAM, 180), width=2)
    cd.line(bezier_cubic((cx, 70), (cx - 38, 50), (cx - 42, 92), (cx, 76)), fill=rgba(SAKURA_BRIGHT, 245), width=5)
    cd.line(bezier_cubic((cx, 70), (cx + 38, 50), (cx + 42, 92), (cx, 76)), fill=rgba(SAKURA_BRIGHT, 245), width=5)
    cd.ellipse([cx - 9, 65, cx + 9, 81], fill=rgba(GOLD_BRIGHT, 255), outline=rgba(GOLD_DEEP, 230), width=2)
    cd.line([(cx, 94), (cx, 336)], fill=rgba(GOLD_BRIGHT, 235), width=3)
    canvas.alpha_composite(cord)

    bell_mask = Image.new("L", (cw, ch), 0)
    left_c = bezier_cubic((cx, 90), (cx - 78, 92), (cx - 94, 184), (cx - 78, 258), 44)
    right_c = bezier_cubic((cx + 78, 258), (cx + 94, 184), (cx + 78, 92), (cx, 90), 44)
    lip_c = bezier_quad((cx - 78, 258), (cx, 276), (cx + 78, 258), 32)
    ImageDraw.Draw(bell_mask).polygon(left_c + lip_c[1:-1] + right_c, fill=255)
    bell_fill = linear_gradient_v(cw, ch, [(0.14, rgba(WHITE, 195)), (0.26, rgba(SKY_PALE, 182)), (0.40, rgba(SKY_BLUE, 172)), (0.48, rgba(SEAFOAM, 198)), (0.58, rgba(SKY_BRIGHT, 215))])
    composite_glow(bell_fill, cx + 46, 216, 72, SAKURA_BRIGHT, max_alpha=128, power=1.8)
    composite_glow(bell_fill, cx - 36, 152, 60, WHITE, max_alpha=110, power=2.0)

    spec = Image.new("RGBA", (cw, ch), (255, 255, 255, 0))
    spd = ImageDraw.Draw(spec)
    spd.polygon(bezier_cubic((cx - 20, 108), (cx - 66, 126), (cx - 70, 190), (cx - 56, 238)) + bezier_cubic((cx - 42, 236), (cx - 50, 192), (cx - 46, 138), (cx - 14, 118)), fill=rgba(WHITE, 210))
    spd.ellipse([cx + 24, 118, cx + 48, 148], fill=rgba(CREAM, 165))
    spd.ellipse([cx + 42, 160, cx + 56, 174], fill=rgba(WHITE, 155))
    draw_wave_line(spd, cx - 70, cx + 70, 228, 7, 1.6, 0.2, rgba(CREAM, 195), 3, 44)
    px_s, py_s = cx + 18, 186
    for i in range(5):
        ang = math.radians(-90 + i * 72)
        ex, ey = px_s + math.cos(ang) * 15, py_s + math.sin(ang) * 15
        spd.ellipse([ex - 8.5, ey - 8.5, ex + 8.5, ey + 8.5], fill=rgba(SAKURA_BRIGHT, 225))
    spd.ellipse([px_s - 5.5, py_s - 5.5, px_s + 5.5, py_s + 5.5], fill=rgba(GOLD_BRIGHT, 250))
    bell_fill.alpha_composite(spec.filter(ImageFilter.GaussianBlur(0.9)))
    canvas.alpha_composite(apply_mask(bell_fill, bell_mask))

    rim = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    rd = ImageDraw.Draw(rim)
    rd.line(left_c, fill=rgba(WHITE, 240), width=4)
    rd.line(right_c, fill=rgba(SKY_PALE, 230), width=4)
    rd.line(bezier_quad((cx - 78, 258), (cx, 240), (cx + 78, 258), 32), fill=rgba(SKY_PALE, 138), width=3)
    rd.line(lip_c, fill=rgba(WHITE, 250), width=5)
    rd.ellipse([cx - 16, 80, cx + 16, 102], fill=rgba(GOLD_BRIGHT, 255), outline=rgba(GOLD_DEEP, 235), width=3)
    rd.ellipse([cx - 13, 260, cx + 13, 286], fill=rgba(SKY_BRIGHT, 240), outline=rgba(GOLD_BRIGHT, 255), width=3)
    rd.ellipse([cx - 6, 265, cx, 271], fill=rgba(WHITE, 245))
    canvas.alpha_composite(rim)

    t_mask = Image.new("L", (cw, ch), 0)
    t_poly = bezier_cubic((cx - 34, 334), (cx - 38, 408), (cx - 26, 474), (cx - 32, 536), 32) + bezier_cubic((cx + 32, 536), (cx + 38, 474), (cx + 26, 408), (cx + 34, 334), 32)
    ImageDraw.Draw(t_mask).polygon(t_poly, fill=255)
    t_grad = linear_gradient_v(cw, ch, [(0.56, rgba(CREAM, 245)), (0.73, rgba(CREAM_WARM, 242)), (0.85, rgba(SAKURA_BRIGHT, 240)), (0.95, rgba(SAKURA, 244))])
    td_layer = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    td = ImageDraw.Draw(td_layer)
    draw_four_point_star(td, cx, 388, 14, 14, fill=rgba(GOLD, 230))
    draw_wave_line(td, cx - 30, cx + 30, 452, 5, 1.5, 0.0, rgba(SKY_BLUE, 170), 3, 24)
    draw_wave_line(td, cx - 30, cx + 30, 468, 4, 1.5, 1.2, rgba(GOLD, 175), 2, 24)
    td.ellipse([cx - 6, 346, cx + 6, 358], fill=rgba(DEEP_INDIGO, 150), outline=rgba(GOLD_DEEP, 225), width=2)
    t_grad.alpha_composite(td_layer)
    canvas.alpha_composite(apply_mask(t_grad, t_mask))

    t_edge = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    ted = ImageDraw.Draw(t_edge)
    ted.line(t_poly + [t_poly[0]], fill=rgba(GOLD_BRIGHT, 242), width=3)
    ted.ellipse([cx - 7, 326, cx + 7, 340], fill=rgba(SAKURA, 255), outline=rgba(GOLD_BRIGHT, 245), width=2)
    ted.line([(cx, 536), (cx - 5, 566)], fill=rgba(GOLD_BRIGHT, 210), width=2)
    ted.line([(cx, 536), (cx, 570)], fill=rgba(SAKURA_BRIGHT, 225), width=3)
    ted.line([(cx, 536), (cx + 5, 566)], fill=rgba(GOLD_BRIGHT, 210), width=2)
    draw_four_point_star(ted, cx - 86, 146, 16, 16, fill=rgba(WHITE, 240))
    draw_four_point_star(ted, cx + 84, 244, 12, 12, fill=rgba(GOLD_BRIGHT, 235))
    canvas.alpha_composite(t_edge)
    canvas.resize((W, H), Image.Resampling.LANCZOS).save(TEXTBOX_DIR / "windchime_pendant.png")


# ---------------------------------------------------------------------------
# 2. BILINGUAL FRAMELESS GRADIENT NAME SYSTEM (bi / ja / zh + 4-edge feathered mist)
# ---------------------------------------------------------------------------
def build_gradient_name_asset(main_text: str, sub_text: str | None, grad_stops, out_path: Path) -> None:
    """High-contrast 2x supersampled frameless gradient nameplate (optional delicate kana/zh subtitle)."""
    W, H, S = 440, 68, 2
    cw, ch = W * S, H * S
    canvas = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    f_main = load_font("NotoSerifSC-Bold.ttf", 38 * S)
    bb_m = ImageDraw.Draw(Image.new("L", (10, 10), 0)).textbbox((0, 0), main_text, font=f_main)
    ty = int((ch - (bb_m[3] - bb_m[1])) / 2) - bb_m[1] - 2
    box = render_gradient_text(canvas, (14, ty), main_text, f_main, grad_stops, stroke_color=(12, 24, 52), stroke_w=6, shadow_blur=7)

    if sub_text:
        f_sub = load_font("NotoSansSC-Bold.ttf", 17 * S)
        sx = box[2] + 18
        sy = box[3] - 24 * S
        render_gradient_text(
            canvas, (sx, sy), sub_text, f_sub,
            [(0.0, rgba(CREAM, 255)), (1.0, rgba(GOLD_BRIGHT, 245))],
            stroke_color=(12, 24, 52), stroke_w=4, shadow_blur=4,
        )
    canvas.resize((W, H), Image.Resampling.LANCZOS).save(out_path)


def build_frameless_name_system_and_accessories() -> None:
    S = 2
    # 1) name_frost_ribbon.png (540x88) — Pure 4-edge Gaussian-feathered frosted mist + fading gold hairline
    W, H = 540, 88
    cw, ch = W * S, H * S
    canvas = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    mist_m = feathered_mist_mask(cw, ch, pad_x=115, pad_y=34, blur_r=46, max_val=202, ellipse=True)
    mist_fill = linear_gradient_h(cw, ch, [(0.0, rgba((14, 30, 62), 255)), (0.35, rgba((18, 40, 78), 255)), (0.75, rgba((26, 44, 82), 255)), (1.0, rgba((18, 34, 66), 255))])
    canvas.alpha_composite(apply_mask(mist_fill, mist_m))
    inner_m = feathered_mist_mask(cw, ch, pad_x=185, pad_y=50, blur_r=34, max_val=46, ellipse=True)
    canvas.alpha_composite(apply_mask(Image.new("RGBA", (cw, ch), rgba(SKY_PALE, 255)), inner_m))
    draw_fading_hline(canvas, 76, cw - 72, ch - 26, GOLD_BRIGHT, max_alpha=235, thickness=3, peak_pos=0.35)
    ov = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    draw_four_point_star(ImageDraw.Draw(ov), cw - 112, ch - 26, 12, 12, fill=rgba(CREAM, 225))
    canvas.alpha_composite(ov)
    canvas.resize((W, H), Image.Resampling.LANCZOS).save(TEXTBOX_DIR / "name_frost_ribbon.png")

    # 2) Bilingual / JA / ZH gradient nameplates for all 5 main cast members
    cast_specs = [
        ("hina", "日向 陽菜", "日向 阳菜", "/ 日向阳菜", [(0.0, rgba(WHITE, 255)), (0.45, rgba((255, 224, 148), 255)), (1.0, rgba((255, 146, 54), 255))]),
        ("shiori", "白露 栞", "白露 栞", "/ しおり", [(0.0, rgba(WHITE, 255)), (0.45, rgba((168, 234, 255), 255)), (1.0, rgba((80, 192, 255), 255))]),
        ("honoka", "浅羽 穂花", "浅羽 穗花", "/ 浅羽穗花", [(0.0, rgba(WHITE, 255)), (0.46, rgba((255, 214, 228), 255)), (1.0, rgba((255, 134, 172), 255))]),
        ("rion", "星野 凛音", "星野 凛音", "/ りおん", [(0.0, rgba(WHITE, 255)), (0.45, rgba((206, 214, 255), 255)), (1.0, rgba((134, 148, 255), 255))]),
        ("haruma", "夏川 晴真", "夏川 晴真", "/ はるま", [(0.0, rgba(WHITE, 255)), (0.48, rgba((184, 220, 252), 255)), (1.0, rgba((110, 168, 228), 255))]),
    ]
    for cid, ja_name, zh_name, bi_sub, stops in cast_specs:
        build_gradient_name_asset(ja_name, bi_sub, stops, TEXTBOX_DIR / f"name_bi_{cid}.png")
        build_gradient_name_asset(ja_name, None, stops, TEXTBOX_DIR / f"name_ja_{cid}.png")
        build_gradient_name_asset(zh_name, None, stops, TEXTBOX_DIR / f"name_zh_{cid}.png")
        # Keep short alias for backward compatibility
        build_gradient_name_asset(zh_name, None, stops, TEXTBOX_DIR / f"name_{cid}.png")

    build_character_badges()

    # Small accessories
    for W, fname, fn in [
        (84, "windchime_charm_small.png", "charm"),
        (64, "prism_sparkle.png", "sparkle"),
        (44, "ctc_chime.png", "ctc"),
    ]:
        cw = W * S
        c = Image.new("RGBA", (cw, cw), (0, 0, 0, 0))
        d = ImageDraw.Draw(c)
        cx = cy = cw / 2.0
        if fn == "charm":
            composite_glow(c, cx, cy, 64, SKY_BRIGHT, 95, 2.2)
            d.ellipse([cx - 40, cy - 40, cx + 40, cy + 40], outline=rgba(GOLD_BRIGHT, 220), width=4)
            draw_diamond(d, cx, cy, 24, 34, fill=rgba(SKY_BRIGHT, 215), outline=rgba(CREAM, 245), width=3)
            draw_diamond(d, cx, cy, 12, 18, fill=rgba(CREAM, 215))
            draw_four_point_star(d, cx + 30, cy - 28, 14, 14, fill=rgba(GOLD_BRIGHT, 245))
        elif fn == "sparkle":
            composite_glow(c, cx, cy, 54, SKY_PALE, 135, 2.4)
            composite_glow(c, cx, cy, 34, GOLD_BRIGHT, 168, 2.0)
            draw_four_point_star(d, cx, cy, 46, 46, 0.18, fill=rgba(CREAM, 250))
            draw_four_point_star(d, cx, cy, 28, 28, 0.22, fill=rgba(WHITE, 255))
        else:
            composite_glow(c, cx, cy, 38, GOLD_BRIGHT, 135, 2.0)
            draw_diamond(d, cx, cy - 4, 24, 24, fill=rgba(SKY_BRIGHT, 175), outline=rgba(GOLD_BRIGHT, 250), width=3)
            draw_four_point_star(d, cx, cy - 4, 30, 30, 0.22, fill=rgba(WHITE, 255))
            d.polygon([(cx - 8, cy + 22), (cx + 8, cy + 22), (cx, cy + 36)], fill=rgba(GOLD_BRIGHT, 250))
        c.resize((W, W), Image.Resampling.LANCZOS).save(TEXTBOX_DIR / fname)

    # floating_petal.png
    cw = 96
    pm = Image.new("L", (cw, cw), 0)
    ImageDraw.Draw(pm).polygon(bezier_cubic((48, 84), (16, 62), (18, 22), (42, 12), 24) + [(48, 24), (54, 12)] + bezier_cubic((54, 12), (78, 22), (80, 62), (48, 84), 24), fill=255)
    apply_mask(linear_gradient_v(cw, cw, [(0.1, rgba(CREAM, 238)), (0.55, rgba(SAKURA_BRIGHT, 228)), (0.95, rgba(SAKURA, 218))]), pm).rotate(-22, resample=Image.Resampling.BICUBIC).resize((48, 48), Image.Resampling.LANCZOS).save(TEXTBOX_DIR / "floating_petal.png")

    # Bokeh orbs
    for fname, rgb_main, rgb_ring in [("bokeh_orb_blue.png", SKY_BRIGHT, CREAM), ("bokeh_orb_gold.png", GOLD_BRIGHT, WHITE), ("bokeh_orb_pink.png", SAKURA_BRIGHT, CREAM)]:
        sz = 96
        img = Image.new("RGBA", (sz, sz), (0, 0, 0, 0))
        px = img.load()
        half = (sz - 1) / 2.0
        for y in range(sz):
            dy = (y - half) / half
            for x in range(sz):
                dx = (x - half) / half
                r = math.hypot(dx, dy)
                if r < 1.0:
                    core = max(0.0, 1.0 - (r / 0.85) ** 3) * 0.42
                    ring = math.exp(-((r - 0.72) / 0.13) ** 2) * 0.65
                    halo = max(0.0, (1.0 - r) ** 2.2) * 0.35
                    col = lerp_color(rgb_main, rgb_ring, min(1.0, ring * 1.1))
                    px[x, y] = (col[0], col[1], col[2], int(min(255, (core + ring + halo) * 195)))
        img.save(TEXTBOX_DIR / fname)


def build_character_badges() -> None:
    W, S = 44, 2
    cw = W * S
    cx = cy = cw / 2.0
    # Hina
    im = Image.new("RGBA", (cw, cw), (0, 0, 0, 0))
    composite_glow(im, cx, cy, 40, (255, 186, 88), 95, 2.2)
    d = ImageDraw.Draw(im)
    for i in range(10):
        a = math.radians(i * 36)
        d.ellipse([cx - 3 + math.cos(a) * 18 - 7.5, cy + 2 + math.sin(a) * 18 - 7.5, cx - 3 + math.cos(a) * 18 + 7.5, cy + 2 + math.sin(a) * 18 + 7.5], fill=rgba((255, 178, 76), 252))
    d.ellipse([cx - 13, cy - 8, cx + 7, cy + 12], fill=rgba((184, 96, 38), 250), outline=rgba(CREAM, 235), width=2)
    d.ellipse([cx + 10, cy - 26, cx + 26, cy - 10], fill=rgba((255, 242, 130), 240), outline=rgba(WHITE, 250), width=2)
    im.resize((W, W), Image.Resampling.LANCZOS).save(TEXTBOX_DIR / "badge_hina.png")

    # Shiori
    im = Image.new("RGBA", (cw, cw), (0, 0, 0, 0))
    composite_glow(im, cx, cy, 40, (92, 200, 255), 100, 2.2)
    d = ImageDraw.Draw(im)
    d.pieslice([cx - 19, cy - 26, cx + 19, cy + 12], 180, 360, fill=rgba((92, 200, 255), 242), outline=rgba(WHITE, 250), width=2)
    d.rectangle([cx - 19, cy - 7, cx + 19, cy + 1], fill=rgba(SEAFOAM, 225))
    d.line([(cx, cy + 1), (cx, cy + 14)], fill=rgba(GOLD_BRIGHT, 250), width=3)
    d.rectangle([cx - 6, cy + 14, cx + 6, cy + 31], fill=rgba(CREAM, 240), outline=rgba((92, 200, 255), 245), width=2)
    for deg in (0, 60, 120):
        rad = math.radians(deg)
        d.line([(cx + 20 - math.cos(rad) * 8, cy - 20 - math.sin(rad) * 8), (cx + 20 + math.cos(rad) * 8, cy - 20 + math.sin(rad) * 8)], fill=rgba(WHITE, 250), width=2)
    im.resize((W, W), Image.Resampling.LANCZOS).save(TEXTBOX_DIR / "badge_shiori.png")

    # Honoka (Pressed-sakura bookmark + white-peach bow)
    im = Image.new("RGBA", (cw, cw), (0, 0, 0, 0))
    composite_glow(im, cx, cy, 40, (255, 179, 198), 105, 2.2)
    d = ImageDraw.Draw(im)
    d.polygon([(cx - 16, cy - 20), (cx + 16, cy - 20), (cx + 16, cy + 30), (cx, cy + 19), (cx - 16, cy + 30)], fill=rgba((255, 240, 244), 246), outline=rgba(GOLD_BRIGHT, 250), width=2)
    sx, sy = cx, cy + 4
    for i in range(5):
        a = math.radians(-90 + i * 72)
        d.ellipse([sx + math.cos(a) * 8.5 - 5.2, sy + math.sin(a) * 8.5 - 5.2, sx + math.cos(a) * 8.5 + 5.2, sy + math.sin(a) * 8.5 + 5.2], fill=rgba((255, 158, 186), 250))
    d.ellipse([sx - 3.5, sy - 3.5, sx + 3.5, sy + 3.5], fill=rgba(GOLD_BRIGHT, 255))
    d.polygon([(cx, cy - 20), (cx - 19, cy - 30), (cx - 20, cy - 13)], fill=rgba((255, 206, 220), 252), outline=rgba(WHITE, 245))
    d.polygon([(cx, cy - 20), (cx + 19, cy - 30), (cx + 20, cy - 13)], fill=rgba((255, 206, 220), 252), outline=rgba(WHITE, 245))
    d.ellipse([cx - 5, cy - 25, cx + 5, cy - 15], fill=rgba((255, 134, 172), 255), outline=rgba(CREAM, 245), width=2)
    im.resize((W, W), Image.Resampling.LANCZOS).save(TEXTBOX_DIR / "badge_honoka.png")

    # Rion (Twin star hairpins + wave note)
    im = Image.new("RGBA", (cw, cw), (0, 0, 0, 0))
    composite_glow(im, cx, cy, 40, (142, 155, 255), 100, 2.2)
    d = ImageDraw.Draw(im)
    draw_five_star(d, cx - 8, cy - 12, 15, 7, fill=rgba((194, 204, 255), 252), outline=rgba(WHITE, 245), width=2)
    draw_five_star(d, cx + 13, cy - 4, 10, 4.5, fill=rgba((142, 155, 255), 252), outline=rgba(CREAM, 240), width=2)
    draw_wave_line(d, cx - 23, cx + 14, cy + 19, 4.5, 1.4, 0.2, rgba(SKY_PALE, 240), 3, 20)
    d.ellipse([cx + 7, cy + 14, cx + 19, cy + 25], fill=rgba(GOLD_BRIGHT, 250))
    d.line([(cx + 18, cy + 19), (cx + 18, cy + 3), (cx + 27, cy + 6)], fill=rgba(GOLD_BRIGHT, 250), width=3)
    im.resize((W, W), Image.Resampling.LANCZOS).save(TEXTBOX_DIR / "badge_rion.png")

    # Default
    im = Image.new("RGBA", (cw, cw), (0, 0, 0, 0))
    composite_glow(im, cx, cy, 38, SKY_BRIGHT, 90, 2.2)
    d = ImageDraw.Draw(im)
    draw_diamond(d, cx, cy, 20, 25, fill=rgba((123, 167, 217), 235), outline=rgba(GOLD_BRIGHT, 250), width=3)
    draw_four_point_star(d, cx, cy, 16, 16, fill=rgba(WHITE, 255))
    im.resize((W, W), Image.Resampling.LANCZOS).save(TEXTBOX_DIR / "badge_default.png")


# ---------------------------------------------------------------------------
# 3. v4 THEATRICAL MULTI-MATERIAL SUMMER COLLAGE MAIN MENU ASSETS
#    Precision-composed around real ComfyUI bg_title_seabreeze.png!
# ---------------------------------------------------------------------------
def build_creative_main_menu_assets() -> None:
    """Theatrical poster logo + 5 bespoke distinct-material summer collage menu artifacts + footer mist."""
    S = 2

    # 1) Theatrical Movie-Poster Asymmetric Title Logo (`gui/title_logo.png`, 860x320)
    W, H = 860, 320
    cw, ch = W * S, H * S
    canvas = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    # Subtle feathered cerulean-indigo mist halo strictly behind letters (zero box!) so white clouds never reduce contrast
    tm = feathered_mist_mask(cw, ch, pad_x=130, pad_y=64, blur_r=72, max_val=108, ellipse=True)
    canvas.alpha_composite(apply_mask(Image.new("RGBA", (cw, ch), rgba((14, 34, 72), 255)), tm))

    f_en = load_font("NotoSansSC-Bold.ttf", 18 * S)
    f_jp = load_font("NotoSerifSC-Bold.ttf", 25 * S)
    f_big1 = load_font("NotoSerifSC-Bold.ttf", 86 * S)
    f_big2 = load_font("NotoSerifSC-Bold.ttf", 68 * S)
    f_seal = load_font("NotoSerifSC-Bold.ttf", 19 * S)

    # Top refined Chinese + Japanese poetic theatrical header (zero English)
    render_gradient_text(canvas, (76, 28), "盛夏纯爱视觉小说  ·  潮見風鈴と真夏の微光", f_en,
                         [(0.0, rgba(WHITE, 255)), (1.0, rgba(GOLD_BRIGHT, 255))],
                         stroke_color=(14, 32, 68), stroke_w=3, shadow_blur=4)

    # Hero Line 1: Large sculptural "汐见风铃"
    b1 = render_gradient_text(
        canvas, (62, 74), "汐见风铃", f_big1,
        [(0.0, rgba(WHITE, 255)), (0.58, rgba(CREAM, 255)), (1.0, rgba(GOLD_BRIGHT, 255))],
        stroke_color=(16, 36, 76), stroke_w=8, shadow_blur=12,
    )

    # Jewel-like dimensional miniature glass windchime + prismatic starflare nestled right beside "汐见风铃"
    wc_mini = Image.open(TEXTBOX_DIR / "windchime_pendant.png").convert("RGBA").resize((136, 240), Image.Resampling.LANCZOS)
    _paste(canvas, wc_mini.rotate(-7.0, resample=Image.Resampling.BICUBIC, expand=True), b1[2] + 18, 44)
    composite_glow(canvas, b1[2] + 92, 134, 82, SKY_PALE, max_alpha=95, power=2.2)

    # Classic Japanese vermilion-coral Hanko seal stamp「夏・汐見」
    sx0, sy0, sx1, sy1 = b1[2] + 168, 108, b1[2] + 228, 224
    seal = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    sd = ImageDraw.Draw(seal)
    sd.rounded_rectangle([sx0, sy0, sx1, sy1], radius=10, fill=rgba((216, 86, 98), 218), outline=rgba(CREAM, 220), width=3)
    sd.rounded_rectangle([sx0 + 5, sy0 + 5, sx1 - 5, sy1 - 5], radius=6, outline=rgba(CREAM, 170), width=2)
    for idx_ch, ch_s in enumerate(("夏", "汐", "見")):
        bb_s = sd.textbbox((0, 0), ch_s, font=f_seal)
        sd.text(((sx0 + sx1) / 2 - (bb_s[2] - bb_s[0]) / 2, sy0 + 8 + idx_ch * 33), ch_s, font=f_seal, fill=rgba(CREAM, 248))
    canvas.alpha_composite(seal)

    # Hero Line 2 (staggered gracefully right): "与盛夏微光"
    b2 = render_gradient_text(
        canvas, (226, 286), "与盛夏微光", f_big2,
        [(0.0, rgba(WHITE, 255)), (0.50, rgba(SKY_PALE, 255)), (1.0, rgba(GOLD_BRIGHT, 255))],
        stroke_color=(16, 36, 76), stroke_w=7, shadow_blur=10,
    )

    # Delicate hand-drawn golden wave line + Japanese poetic subtitle
    ov = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    draw_wave_line(od, 68, 208, 356, 7, 1.8, 0.2, rgba(GOLD_BRIGHT, 235), 3, 36)
    draw_four_point_star(od, 48, 356, 16, 16, 0.22, fill=rgba(WHITE, 250))
    draw_four_point_star(od, b2[2] + 34, 344, 20, 20, 0.22, fill=rgba(GOLD_BRIGHT, 250))
    canvas.alpha_composite(ov)
    draw_fading_hline(canvas, 76, cw - 110, 456, GOLD_BRIGHT, max_alpha=225, thickness=3, peak_pos=0.40)

    render_gradient_text(
        canvas, (82, 476), "潮見風鈴と真夏の微光  ·  旧玻璃花房与海风的盛夏之约", f_jp,
        [(0.0, rgba(WHITE, 255)), (1.0, rgba(SAKURA_BRIGHT, 252))],
        stroke_color=(14, 32, 68), stroke_w=4, shadow_blur=6,
    )
    canvas.resize((W, H), Image.Resampling.LANCZOS).save(GUI_DIR / "title_logo.png")

    # 2) HERO BUTTON: `START · 开启盛夏` — Prism-Glass Rainbow Ribbon (430x94, idle & hover)
    W, H = 430, 94
    cw, ch = W * S, H * S
    cy = ch // 2
    for hover in (False, True):
        c = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
        # Asymmetric swept crystal ribbon with feathered right tail
        poly = [(44, 16), (cw - 64, 16), (cw - 14, cy), (cw - 64, ch - 16), (44, ch - 16), (14, cy)]
        m = Image.new("L", (cw, ch), 0)
        ImageDraw.Draw(m).polygon(poly, fill=255)
        # Soft luminous drop shadow
        sm = m.filter(ImageFilter.GaussianBlur(14))
        c.alpha_composite(apply_mask(Image.new("RGBA", (cw, ch), rgba(GOLD_BRIGHT if hover else DEEP_NAVY, 165 if hover else 145)), sm))

        if hover:
            bg = linear_gradient_h(cw, ch, [(0.0, rgba((44, 98, 168), 240)), (0.48, rgba((58, 86, 152), 238)), (0.82, rgba((134, 88, 142), 228)), (1.0, rgba((154, 102, 146), 195))])
        else:
            bg = linear_gradient_h(cw, ch, [(0.0, rgba((22, 62, 118), 226)), (0.55, rgba((20, 48, 92), 222)), (0.88, rgba((36, 66, 114), 198)), (1.0, rgba((36, 66, 114), 130))])
        # Slanted Makoto Shinkai rainbow prism refraction sheen across glass
        prism = Image.new("RGBA", (cw, ch), (255, 255, 255, 0))
        pd = ImageDraw.Draw(prism)
        for bx, bw, col in [(220, 74, rgba(SKY_PALE, 56 if hover else 36)), (295, 58, rgba(GOLD_BRIGHT, 52 if hover else 32)), (354, 62, rgba(SAKURA_BRIGHT, 58 if hover else 36)), (540, 88, rgba(SEAFOAM, 44 if hover else 26))]:
            pd.polygon([(bx, 0), (bx + bw, 0), (bx + bw - 95, ch), (bx - 95, ch)], fill=col)
        bg.alpha_composite(prism.filter(ImageFilter.GaussianBlur(8)))
        composite_glow(bg, 110, cy, 130, SKY_BRIGHT, 115 if hover else 80, 2.0)
        composite_glow(bg, cw - 170, cy, 150, SAKURA_BRIGHT, 120 if hover else 68, 2.0)
        c.alpha_composite(apply_mask(bg, m))

        # Crisp double gold-prism rim + left glowing glass windchime orb icon!
        ov = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
        od = ImageDraw.Draw(ov)
        od.line(poly + [poly[0]], fill=rgba(GOLD_BRIGHT if hover else SKY_PALE, 250 if hover else 210), width=4)
        draw_fading_hline(ov, 64, cw - 72, 24, WHITE, 220 if hover else 155, 2, 0.35)
        draw_fading_hline(ov, 64, cw - 72, ch - 24, SAKURA_BRIGHT if hover else GOLD_BRIGHT, 210 if hover else 145, 2, 0.65)
        # Left crystal orb housing + mini bell emblem
        ox, oy = 96, cy
        composite_glow(ov, ox, oy, 56, GOLD_BRIGHT if hover else SKY_BRIGHT, 135 if hover else 95, 2.0)
        od.ellipse([ox - 40, oy - 40, ox + 40, oy + 40], fill=rgba((24, 58, 108), 215), outline=rgba(GOLD_BRIGHT, 250), width=3)
        od.pieslice([ox - 20, oy - 24, ox + 20, oy + 14], 180, 360, fill=rgba(SKY_PALE, 240), outline=rgba(WHITE, 255), width=2)
        od.line([(ox - 20, oy - 5), (ox + 20, oy - 5)], fill=rgba(WHITE, 255), width=2)
        od.line([(ox, oy - 5), (ox, oy + 9)], fill=rgba(GOLD_BRIGHT, 255), width=2)
        od.rectangle([ox - 6, oy + 9, ox + 6, oy + 26], fill=rgba(SAKURA_BRIGHT, 245), outline=rgba(GOLD_BRIGHT, 250), width=2)
        draw_four_point_star(od, cw - 86, cy, 17 if hover else 13, 17 if hover else 13, 0.22, fill=rgba(WHITE if hover else GOLD_BRIGHT, 250))
        c.alpha_composite(ov)

        # Render crisp serif "开启盛夏" + pure Chinese subtitle "初夏启程 · 新的故事"
        render_gradient_text(
            c, (166, 22), "开启盛夏", load_font("NotoSerifSC-Bold.ttf", 36 * S),
            [(0.0, rgba(WHITE, 255)), (1.0, rgba(GOLD_BRIGHT if hover else CREAM, 255))],
            stroke_color=(14, 30, 62), stroke_w=4, shadow_blur=4,
        )
        ImageDraw.Draw(c).text((168, 122), "初夏启程  ·  新的故事", font=load_font("NotoSansSC-Bold.ttf", 15 * S), fill=rgba(SAKURA_BRIGHT if hover else GOLD_BRIGHT, 248))
        c.resize((W, H), Image.Resampling.LANCZOS).save(COLLAGE_DIR / ("btn_start_hover.png" if hover else "btn_start_idle.png"))

    # 3) 2ND ARTIFACT: `CONTINUE · 续写夏风` — Vintage Mint-and-Cream「汐见临海电车」Paper Ticket! (316x106)
    W, H = 316, 106
    cw, ch = W * S, H * S
    for hover in (False, True):
        c = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
        ox, oy, tw, th = 18, 14, cw - 36, ch - 28
        m = Image.new("L", (cw, ch), 0)
        md = ImageDraw.Draw(m)
        md.rounded_rectangle([ox, oy, ox + tw, oy + th], radius=12, fill=255)
        # Vintage conductor punch notch on right + tear teeth on left
        md.ellipse([ox + tw - 14, oy + th // 2 - 16, ox + tw + 14, oy + th // 2 + 16], fill=0)
        for py in range(oy + 18, oy + th - 12, 18):
            md.ellipse([ox - 6, py - 6, ox + 6, py + 6], fill=0)
        sh = m.filter(ImageFilter.GaussianBlur(10))
        c.alpha_composite(apply_mask(Image.new("RGBA", (cw, ch), rgba(GOLD_BRIGHT if hover else DEEP_NAVY, 165 if hover else 135)), sh))

        # Warm Japanese cotton washi paper gradient
        paper = linear_gradient_v(cw, ch, [(0.0, rgba((255, 252, 246), 248)), (0.6, rgba((250, 240, 224), 244)), (1.0, rgba((240, 226, 204), 242))])
        pd = ImageDraw.Draw(paper)
        # Mint-teal & coral-sakura vintage tram stripes echoing the real mint tram in the illustration!
        pd.rectangle([ox, oy + 14, ox + tw, oy + 24], fill=rgba((102, 188, 186), 230))
        pd.rectangle([ox, oy + 28, ox + tw, oy + 34], fill=rgba((232, 122, 138), 220))
        pd.rectangle([ox, oy + th - 20, ox + tw, oy + th - 13], fill=rgba((102, 188, 186), 215))
        # Perforated stub vertical dotted line
        for py in range(oy + 42, oy + th - 26, 12):
            pd.line([(ox + tw - 118, py), (ox + tw - 118, py + 5)], fill=rgba(GOLD_DEEP, 185), width=2)
        if hover:
            composite_glow(paper, cw * 0.5, ch * 0.5, 220, GOLD_BRIGHT, 85, 2.0)
        c.alpha_composite(apply_mask(paper, m))
        od = ImageDraw.Draw(c)
        od.rounded_rectangle([ox, oy, ox + tw, oy + th], radius=12, outline=rgba(GOLD_BRIGHT if hover else GOLD_DEEP, 245 if hover else 190), width=4 if hover else 2)
        # Dark coastal indigo crisp pure-Chinese typography on warm cream paper
        od.text((ox + 34, oy + 40), "续写夏风", font=load_font("NotoSerifSC-Bold.ttf", 29 * S), fill=rgba((24, 46, 82), 255))
        od.text((ox + 36, oy + 118), "续写前缘 · 临海电车", font=load_font("NotoSansSC-Bold.ttf", 14 * S), fill=rgba((62, 108, 146), 240))
        od.text((ox + tw - 102, oy + 50), "八月", font=load_font("NotoSerifSC-Bold.ttf", 16 * S), fill=rgba((204, 96, 114), 240))
        od.text((ox + tw - 104, oy + 86), "15日", font=load_font("NotoSerifSC-Bold.ttf", 16 * S), fill=rgba((34, 72, 112), 240))
        draw_wave_line(od, ox + tw - 104, ox + tw - 26, oy + 132, 4, 1.4, 0.2, rgba(SKY_BLUE, 210), 2, 18)
        c.resize((W, H), Image.Resampling.LANCZOS).save(COLLAGE_DIR / ("btn_continue_hover.png" if hover else "btn_continue_idle.png"))

    # 4) 3RD ARTIFACT: `LOAD · 拾光记忆` — Washi-Taped Summer Polaroid Postcard Mini-Card! (272x128)
    W, H = 272, 128
    cw, ch = W * S, H * S
    for hover in (False, True):
        c = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
        x0, y0, x1, y1 = 18, 30, cw - 18, ch - 16
        m = Image.new("L", (cw, ch), 0)
        ImageDraw.Draw(m).rectangle([x0, y0, x1, y1], fill=255)
        sh = m.filter(ImageFilter.GaussianBlur(10))
        c.alpha_composite(apply_mask(Image.new("RGBA", (cw, ch), rgba(GOLD_BRIGHT if hover else DEEP_NAVY, 160 if hover else 135)), sh))

        # Frosted pearl-cream coastal postcard
        card = linear_gradient_v(cw, ch, [(0.0, rgba((248, 252, 255), 245)), (0.72, rgba((234, 244, 254), 242)), (1.0, rgba((255, 246, 238), 244))])
        cd = ImageDraw.Draw(card)
        # Delicate inner postcard frame + postage box top-right + wave sketch bottom-left
        cd.rectangle([x0 + 14, y0 + 14, x1 - 14, y1 - 14], outline=rgba(SKY_BLUE if not hover else GOLD_DEEP, 150), width=2)
        cd.rectangle([x1 - 76, y0 + 24, x1 - 28, y0 + 80], fill=rgba(SKY_PALE, 130), outline=rgba(SKY_BLUE, 170), width=2)
        draw_four_point_star(cd, x1 - 52, y0 + 52, 12, 12, fill=rgba(GOLD_DEEP, 200))
        draw_wave_line(cd, x0 + 26, x1 - 92, y1 - 36, 5, 2.2, 0.2, rgba(SKY_BLUE, 165), 2, 30)
        # Faint circular postmark overlap near stamp
        cd.ellipse([x1 - 116, y0 + 30, x1 - 58, y0 + 88], outline=rgba((204, 114, 132), 145), width=2)
        if hover:
            composite_glow(card, cw * 0.5, ch * 0.55, 200, SAKURA_BRIGHT, 75, 2.0)
        c.alpha_composite(apply_mask(card, m))
        ImageDraw.Draw(c).rectangle([x0, y0, x1, y1], outline=rgba(GOLD_BRIGHT if hover else WHITE, 245), width=3)

        # Angled translucent sky-blue striped washi tape across top center!
        tape = Image.new("RGBA", (180, 44), (0, 0, 0, 0))
        td = ImageDraw.Draw(tape)
        td.rectangle([6, 4, 174, 40], fill=rgba(SAKURA_BRIGHT if hover else SKY_BRIGHT, 185), outline=rgba(WHITE, 180), width=2)
        for sx in range(-18, 180, 20):
            td.line([(sx, 40), (sx + 20, 4)], fill=rgba(WHITE, 125), width=4)
        tr = tape.rotate(-4.5, resample=Image.Resampling.BICUBIC, expand=True)
        _paste(c, tr, int(cw / 2 - tr.width / 2), 2)

        od = ImageDraw.Draw(c)
        od.text((x0 + 34, y0 + 30), "拾光记忆", font=load_font("NotoSerifSC-Bold.ttf", 28 * S), fill=rgba((24, 46, 84), 255))
        od.text((x0 + 36, y0 + 112), "明信片读档", font=load_font("NotoSansSC-Bold.ttf", 15 * S), fill=rgba((76, 118, 162), 240))
        c.resize((W, H), Image.Resampling.LANCZOS).save(COLLAGE_DIR / ("btn_load_hover.png" if hover else "btn_load_idle.png"))

    # 5) 4TH ARTIFACT: `GALLERY · 夏日画册` — Translucent White-Peach Pressed-Sakura Bookmark! (186x104)
    W, H = 186, 104
    cw, ch = W * S, H * S
    for hover in (False, True):
        c = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
        poly = [(34, 14), (cw - 16, 14), (cw - 16, ch - 14), (34, ch - 14), (10, ch // 2)]
        m = Image.new("L", (cw, ch), 0)
        ImageDraw.Draw(m).polygon(poly, fill=255)
        sh = m.filter(ImageFilter.GaussianBlur(10))
        c.alpha_composite(apply_mask(Image.new("RGBA", (cw, ch), rgba(SAKURA_BRIGHT if hover else DEEP_NAVY, 160 if hover else 130)), sh))

        bg = linear_gradient_h(cw, ch, [(0.0, rgba((255, 232, 238), 240)), (0.65, rgba((255, 214, 226), 236)), (1.0, rgba((255, 238, 234), 240))])
        if hover:
            composite_glow(bg, cw * 0.6, ch * 0.5, 160, GOLD_BRIGHT, 90, 2.0)
        # Subtle pressed sakura blossom on right
        bd = ImageDraw.Draw(bg)
        sx, sy = cw - 54, ch // 2 + 8
        for i in range(5):
            a = math.radians(-90 + i * 72)
            bd.ellipse([sx + math.cos(a) * 16 - 11, sy + math.sin(a) * 16 - 11, sx + math.cos(a) * 16 + 11, sy + math.sin(a) * 16 + 11], fill=rgba((246, 148, 178), 160))
        bd.ellipse([sx - 6, sy - 6, sx + 6, sy + 6], fill=rgba(GOLD_BRIGHT, 220))
        c.alpha_composite(apply_mask(bg, m))
        od = ImageDraw.Draw(c)
        od.line(poly + [poly[0]], fill=rgba(GOLD_BRIGHT if hover else (228, 152, 176), 248), width=4 if hover else 3)
        # Ribbon punch hole on left tip + blush bow tie
        od.ellipse([36, ch // 2 - 9, 54, ch // 2 + 9], fill=rgba((28, 48, 86), 175), outline=rgba(GOLD_BRIGHT, 240), width=2)
        od.text((68, 40), "夏日画册", font=load_font("NotoSerifSC-Bold.ttf", 26 * S), fill=rgba((78, 34, 58), 255))
        od.text((70, 108), "珍藏画册", font=load_font("NotoSansSC-Bold.ttf", 15 * S), fill=rgba((148, 72, 102), 240))
        c.resize((W, H), Image.Resampling.LANCZOS).save(COLLAGE_DIR / ("btn_gallery_hover.png" if hover else "btn_gallery_idle.png"))

    # 6) 5TH ARTIFACT: `MUSIC · 风铃音盒` — Translucent Sea-Blue Glass Musical Slip! (188x104)
    W, H = 188, 104
    cw, ch = W * S, H * S
    for hover in (False, True):
        c = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
        poly = rounded_chamfer_polygon(14, 14, cw - 14, ch - 14, 18)
        m = Image.new("L", (cw, ch), 0)
        ImageDraw.Draw(m).polygon(poly, fill=255)
        sh = m.filter(ImageFilter.GaussianBlur(10))
        c.alpha_composite(apply_mask(Image.new("RGBA", (cw, ch), rgba(SKY_BRIGHT if hover else DEEP_NAVY, 165 if hover else 135)), sh))

        bg = linear_gradient_v(cw, ch, [(0.0, rgba((44, 108, 178), 228 if not hover else 242)), (0.55, rgba((26, 72, 134), 232)), (1.0, rgba((20, 48, 96), 236))])
        if hover:
            composite_glow(bg, cw * 0.5, ch * 0.4, 160, SEAFOAM, 105, 2.0)
        # Delicate translucent musical staff waves inside glass
        mdw = ImageDraw.Draw(bg)
        for row_y in (ch - 56, ch - 44, ch - 32):
            draw_wave_line(mdw, 28, cw - 28, row_y, 3, 2.0, 0.3, rgba(SKY_PALE, 92), 2, 24)
        # Golden eighth note on right
        mdw.ellipse([cw - 74, ch - 68, cw - 52, ch - 48], fill=rgba(GOLD_BRIGHT, 225))
        mdw.line([(cw - 54, ch - 58), (cw - 54, ch - 108), (cw - 34, ch - 96)], fill=rgba(GOLD_BRIGHT, 235), width=4)
        c.alpha_composite(apply_mask(bg, m))
        od = ImageDraw.Draw(c)
        od.line(poly + [poly[0]], fill=rgba(GOLD_BRIGHT if hover else SKY_PALE, 248 if hover else 205), width=4 if hover else 3)
        od.text((38, 40), "风铃音盒", font=load_font("NotoSerifSC-Bold.ttf", 26 * S), fill=rgba(WHITE, 255))
        od.text((40, 108), "夏日曲库", font=load_font("NotoSansSC-Bold.ttf", 15 * S), fill=rgba(GOLD_BRIGHT, 245))
        c.resize((W, H), Image.Resampling.LANCZOS).save(COLLAGE_DIR / ("btn_music_hover.png" if hover else "btn_music_idle.png"))

    # 6.5) 6TH PROMINENT COLLAGE CARD: `追更更新` — Warm Sakura-Gold Glass Theater Pass! (420x104)
    W, H = 420, 104
    cw, ch = W * S, H * S
    for hover in (False, True):
        c = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
        poly = rounded_chamfer_polygon(14, 14, cw - 14, ch - 14, 22)
        m = Image.new("L", (cw, ch), 0)
        ImageDraw.Draw(m).polygon(poly, fill=255)
        sh = m.filter(ImageFilter.GaussianBlur(12))
        c.alpha_composite(apply_mask(Image.new("RGBA", (cw, ch), rgba(SAKURA_BRIGHT if hover else DEEP_NAVY, 175 if hover else 145)), sh))

        if hover:
            bg = linear_gradient_h(cw, ch, [(0.0, rgba((58, 96, 164), 244)), (0.55, rgba((96, 78, 148), 240)), (1.0, rgba((162, 92, 134), 236))])
        else:
            bg = linear_gradient_h(cw, ch, [(0.0, rgba((28, 62, 118), 234)), (0.60, rgba((44, 58, 114), 232)), (1.0, rgba((96, 62, 108), 226))])
        composite_glow(bg, 110, ch // 2, 140, GOLD_BRIGHT, 115 if hover else 78, 2.0)
        composite_glow(bg, cw - 120, ch // 2, 150, SAKURA_BRIGHT, 125 if hover else 82, 2.0)
        c.alpha_composite(apply_mask(bg, m))

        ov = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
        od = ImageDraw.Draw(ov)
        od.line(poly + [poly[0]], fill=rgba(GOLD_BRIGHT if hover else SAKURA_BRIGHT, 250 if hover else 215), width=4 if hover else 3)
        draw_fading_hline(ov, 44, cw - 44, 22, WHITE, 220 if hover else 155, 2, 0.35)
        draw_fading_hline(ov, 44, cw - 44, ch - 22, GOLD_BRIGHT, 225 if hover else 160, 2, 0.65)
        # Left radiant cloud-bell emblem
        ox, oy = 84, ch // 2
        composite_glow(ov, ox, oy, 50, GOLD_BRIGHT if hover else SKY_BRIGHT, 130 if hover else 95, 2.0)
        od.ellipse([ox - 36, oy - 36, ox + 36, oy + 36], fill=rgba((24, 52, 98), 220), outline=rgba(GOLD_BRIGHT, 250), width=3)
        draw_four_point_star(od, ox, oy - 6, 20, 20, 0.26, fill=rgba(GOLD_BRIGHT, 250), outline=rgba(WHITE, 240), width=1)
        draw_wave_line(od, ox - 20, ox + 20, oy + 18, 4, 1.4, 0.2, rgba(SKY_PALE, 240), 3, 18)
        c.alpha_composite(ov)
        c.resize((W, H), Image.Resampling.LANCZOS).save(COLLAGE_DIR / ("btn_ota_hover.png" if hover else "btn_ota_idle.png"))

    # 7) Bottom-Right True Epilogue Starlight Bookmark + Footer Feathered Mist Strip
    W, H = 400, 86
    cw, ch = W * S, H * S
    for mode in ("idle", "hover", "locked"):
        c = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
        m = feathered_mist_mask(cw, ch, 62, 18, 28, 224 if mode != "locked" else 178)
        if mode == "hover":
            bg = linear_gradient_h(cw, ch, [(0.0, rgba((54, 86, 148), 0)), (0.16, rgba((58, 92, 152), 240)), (0.84, rgba((124, 78, 134), 235)), (1.0, rgba((124, 78, 134), 0))])
            composite_glow(bg, 140, ch // 2, 130, GOLD_BRIGHT, 130, 2.0)
        elif mode == "idle":
            bg = linear_gradient_h(cw, ch, [(0.0, rgba((24, 48, 92), 0)), (0.16, rgba((28, 56, 106), 232)), (0.84, rgba((62, 52, 98), 222)), (1.0, rgba((62, 52, 98), 0))])
        else:
            bg = linear_gradient_h(cw, ch, [(0.0, rgba((16, 30, 58), 0)), (0.18, rgba((18, 36, 68), 205)), (0.82, rgba((20, 38, 68), 195)), (1.0, rgba((20, 38, 68), 0))])
        c.alpha_composite(apply_mask(bg, m))
        draw_fading_hline(c, 58, cw - 58, 18, GOLD_BRIGHT if mode != "locked" else SKY_PALE, 240 if mode == "hover" else 165, 2)
        draw_fading_hline(c, 78, cw - 78, ch - 18, SAKURA_BRIGHT if mode != "locked" else SKY_PALE, 210 if mode == "hover" else 120, 2)
        ov = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
        od = ImageDraw.Draw(ov)
        draw_four_point_star(od, 112, ch // 2, 24 if mode == "hover" else 20, 24 if mode == "hover" else 20, 0.22, fill=rgba(GOLD_BRIGHT if mode != "locked" else SKY_PALE, 245 if mode != "locked" else 175))
        draw_four_point_star(od, 144, ch // 2 - 20, 9, 9, fill=rgba(SAKURA_BRIGHT, 210 if mode != "locked" else 130))
        c.alpha_composite(ov)
        c.resize((W, H), Image.Resampling.LANCZOS).save(COLLAGE_DIR / f"true_epilogue_{mode}.png")

    # Subtle bottom-right feathered mist for pure-Chinese footer star-tags (roomier for larger mobile font)
    W, H = 560, 68
    cw, ch = W * S, H * S
    c = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    c.alpha_composite(apply_mask(linear_gradient_h(cw, ch, [(0.0, rgba(DEEP_NAVY, 0)), (0.14, rgba(DEEP_NAVY, 222)), (0.86, rgba(DEEP_NAVY, 232)), (1.0, rgba(DEEP_NAVY, 0))]), feathered_mist_mask(cw, ch, 48, 14, 24, 222)))
    draw_fading_hline(c, 54, cw - 48, 12, GOLD_BRIGHT, 165, 2, 0.55)
    c.resize((W, H), Image.Resampling.LANCZOS).save(COLLAGE_DIR / "footer_mist.png")


# ---------------------------------------------------------------------------
# 4. 64x64 HANDCRAFTED THEME ICONS (strict STYLE_BIBLE compliance)
# ---------------------------------------------------------------------------
def draw_icon_canvas(draw_fn, hover: bool) -> Image.Image:
    cw = 128
    canvas = Image.new("RGBA", (cw, cw), (0, 0, 0, 0))
    if hover:
        primary, secondary, accent, fill_tint, glow_col, glow_alpha = GOLD_BRIGHT, SAKURA_BRIGHT, CREAM, rgba(SAKURA_BRIGHT, 110), GOLD_BRIGHT, 115
    else:
        primary, secondary, accent, fill_tint, glow_col, glow_alpha = SKY_PALE, GOLD, CREAM, rgba(SKY_BLUE, 90), SKY_BRIGHT, 68
    composite_glow(canvas, 64, 64, 42, glow_col, max_alpha=glow_alpha, power=2.4)
    fg = Image.new("RGBA", (cw, cw), (0, 0, 0, 0))
    draw_fn(ImageDraw.Draw(fg), primary, secondary, accent, fill_tint, hover)
    canvas.alpha_composite(fg)
    safe = Image.new("L", (cw, cw), 0)
    ImageDraw.Draw(safe).rectangle([14, 14, cw - 15, cw - 15], fill=255)
    return apply_mask(canvas, safe).resize((64, 64), Image.Resampling.LANCZOS)


def _ic_menu_start(d, pri, sec, acc, fill, hov):
    draw_four_point_star(d, 64, 64, 38, 38, 0.25, fill=fill, outline=rgba(pri, 245), width=4)
    draw_four_point_star(d, 64, 64, 20, 20, 0.25, fill=rgba(acc, 245))
    draw_four_point_star(d, 94, 34, 11, 11, fill=rgba(sec, 245))
    d.ellipse([30, 86, 40, 96], fill=rgba(sec, 230))


def _ic_menu_continue(d, pri, sec, acc, fill, hov):
    d.ellipse([58, 22, 70, 34], outline=rgba(sec, 245), width=3)
    d.pieslice([36, 32, 92, 86], 180, 360, fill=fill, outline=rgba(pri, 245), width=4)
    d.line([(36, 59), (92, 59)], fill=rgba(acc, 245), width=4)
    d.line([(64, 59), (64, 72)], fill=rgba(sec, 245), width=3)
    d.rectangle([52, 72, 76, 102], fill=rgba(sec if hov else SAKURA_BRIGHT, 175), outline=rgba(acc, 245), width=3)
    draw_four_point_star(d, 90, 34, 9, 9, fill=rgba(acc, 235))


def _ic_menu_load(d, pri, sec, acc, fill, hov):
    d.rounded_rectangle([24, 34, 104, 94], radius=10, fill=fill, outline=rgba(pri, 245), width=4)
    d.rectangle([78, 43, 95, 59], fill=rgba(sec, 180), outline=rgba(acc, 235), width=2)
    draw_wave_line(d, 32, 96, 74, 5, 1.6, 0.0, rgba(acc, 235), 3, 24)
    d.ellipse([36, 46, 50, 60], fill=rgba(sec, 240))
    d.line([(34, 84), (72, 84)], fill=rgba(sec, 200), width=3)


def _ic_menu_gallery(d, pri, sec, acc, fill, hov):
    d.rounded_rectangle([30, 24, 98, 100], radius=10, fill=fill, outline=rgba(pri, 245), width=4)
    d.line([(44, 24), (44, 100)], fill=rgba(sec, 235), width=4)
    draw_four_point_star(d, 71, 58, 16, 16, fill=rgba(acc, 245))
    d.polygon([(78, 94), (90, 94), (90, 106), (84, 100), (78, 106)], fill=rgba(sec, 245))


def _ic_menu_prefs(d, pri, sec, acc, fill, hov):
    for i in range(8):
        ang = math.radians(i * 45)
        d.line([(64 + math.cos(ang) * 28, 64 + math.sin(ang) * 28), (64 + math.cos(ang) * 40, 64 + math.sin(ang) * 40)], fill=rgba(pri, 245), width=9)
    d.ellipse([34, 34, 94, 94], fill=fill, outline=rgba(pri, 245), width=5)
    draw_diamond(d, 64, 64, 16, 16, fill=rgba(sec, 235), outline=rgba(acc, 245), width=3)


def _ic_menu_about(d, pri, sec, acc, fill, hov):
    d.rounded_rectangle([24, 34, 104, 94], radius=9, fill=fill, outline=rgba(pri, 245), width=4)
    d.line([(26, 38), (64, 68), (102, 38)], fill=rgba(pri, 245), width=4, joint="curve")
    d.ellipse([54, 58, 74, 78], fill=rgba(SAKURA_BRIGHT if not hov else GOLD_BRIGHT, 245), outline=rgba(acc, 250), width=3)


def _ic_menu_quit(d, pri, sec, acc, fill, hov):
    d.polygon([(26, 62), (98, 28), (78, 98), (58, 72)], fill=fill, outline=rgba(pri, 245), width=4)
    d.line([(98, 28), (58, 72)], fill=rgba(acc, 245), width=3)
    d.line([(58, 72), (56, 92), (68, 82)], fill=rgba(sec, 235), width=3)


def _ic_quick_history(d, pri, sec, acc, fill, hov):
    d.ellipse([56, 20, 72, 32], outline=rgba(sec, 245), width=3)
    d.ellipse([30, 32, 98, 100], fill=fill, outline=rgba(pri, 245), width=4)
    d.line([(64, 66), (64, 45)], fill=rgba(acc, 250), width=4)
    d.line([(64, 66), (81, 74)], fill=rgba(sec, 250), width=4)
    d.ellipse([60, 62, 68, 70], fill=rgba(acc, 255))


def _ic_quick_skip(d, pri, sec, acc, fill, hov):
    for ox in (36, 66):
        d.polygon([(ox, 34), (ox + 28, 64), (ox, 94), (ox + 10, 64)], fill=fill, outline=rgba(pri, 245), width=4)
    draw_four_point_star(d, 96, 36, 9, 9, fill=rgba(sec, 240))


def _ic_quick_auto(d, pri, sec, acc, fill, hov):
    d.ellipse([32, 74, 56, 96], fill=rgba(pri, 235), outline=rgba(acc, 245), width=3)
    d.ellipse([68, 66, 92, 88], fill=rgba(sec, 235), outline=rgba(acc, 245), width=3)
    d.line([(54, 82), (54, 34), (90, 26), (90, 74)], fill=rgba(pri, 245), width=5, joint="curve")
    d.line([(54, 46), (90, 38)], fill=rgba(sec, 235), width=4)
    draw_four_point_star(d, 38, 36, 11, 11, fill=rgba(acc, 240))


def _ic_quick_qsave(d, pri, sec, acc, fill, hov):
    d.polygon([(40, 24), (88, 24), (88, 102), (64, 84), (40, 102)], fill=fill, outline=rgba(pri, 245), width=4)
    draw_four_point_star(d, 64, 54, 15, 15, fill=rgba(sec, 250))


def _ic_quick_qload(d, pri, sec, acc, fill, hov):
    d.line([(36, 26), (92, 26)], fill=rgba(sec, 250), width=5)
    d.line([(36, 102), (92, 102)], fill=rgba(sec, 250), width=5)
    d.polygon([(42, 28), (86, 28), (64, 62)], fill=fill, outline=rgba(pri, 245), width=4)
    d.polygon([(64, 66), (86, 100), (42, 100)], fill=rgba(sec, 145), outline=rgba(pri, 245), width=4)
    d.ellipse([61, 61, 67, 67], fill=rgba(acc, 250))


def _ic_quick_save(d, pri, sec, acc, fill, hov):
    d.rounded_rectangle([28, 28, 100, 100], radius=8, fill=fill, outline=rgba(pri, 245), width=4)
    d.rectangle([38, 38, 90, 90], outline=rgba(sec, 225), width=3)
    d.ellipse([66, 46, 80, 60], fill=rgba(sec, 245))
    draw_wave_line(d, 42, 86, 76, 5, 1.4, 0.2, rgba(acc, 240), 3, 20)


def _ic_quick_hide(d, pri, sec, acc, fill, hov):
    pts = [(64, 94)] + [(64 + math.cos(math.radians(-155 + i * 16.25)) * 44, 94 + math.sin(math.radians(-155 + i * 16.25)) * 52) for i in range(9)]
    d.polygon(pts, fill=fill, outline=rgba(pri, 245), width=4)
    for i in (2, 4, 6):
        ang = math.radians(-155 + i * 16.25)
        d.line([(64, 94), (64 + math.cos(ang) * 42, 94 + math.sin(ang) * 50)], fill=rgba(sec, 220), width=3)
    d.ellipse([59, 89, 69, 99], fill=rgba(acc, 250))


def _ic_quick_prefs(d, pri, sec, acc, fill, hov):
    d.ellipse([30, 30, 98, 98], outline=rgba(sec, 200), width=3)
    draw_four_point_star(d, 64, 64, 38, 38, 0.24, fill=fill, outline=rgba(pri, 245), width=4)
    draw_diamond(d, 64, 64, 11, 11, fill=rgba(acc, 250))


def build_all_icons() -> None:
    for name, fn in [
        ("menu_start", _ic_menu_start), ("menu_continue", _ic_menu_continue), ("menu_load", _ic_menu_load),
        ("menu_gallery", _ic_menu_gallery), ("menu_prefs", _ic_menu_prefs), ("menu_about", _ic_menu_about),
        ("menu_quit", _ic_menu_quit), ("quick_history", _ic_quick_history), ("quick_skip", _ic_quick_skip),
        ("quick_auto", _ic_quick_auto), ("quick_qsave", _ic_quick_qsave), ("quick_qload", _ic_quick_qload),
        ("quick_save", _ic_quick_save), ("quick_hide", _ic_quick_hide), ("quick_prefs", _ic_quick_prefs),
    ]:
        draw_icon_canvas(fn, hover=False).save(ICONS_DIR / f"{name}_idle.png")
        draw_icon_canvas(fn, hover=True).save(ICONS_DIR / f"{name}_hover.png")


# ---------------------------------------------------------------------------
# 5. ZERO-CAPSULE RIBBONS, PREFERENCES JOURNAL CARDS & STANDARD CONTROLS
# ---------------------------------------------------------------------------
def build_choice_ribbons() -> None:
    """980x88 feathered glass-prism silk choice ribbons (spacious enough for bilingual JA+ZH without crowding!)."""
    W, H, S = 980, 88, 2
    cw, ch = W * S, H * S
    cy = ch // 2
    for hover in (False, True):
        canvas = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
        band = linear_gradient_h(
            cw, ch,
            [
                (0.00, rgba(DEEP_INDIGO, 0)),
                (0.11, rgba((44, 78, 132) if hover else (22, 46, 86), 218 if hover else 200)),
                (0.50, rgba((58, 72, 128) if hover else (17, 36, 68), 236 if hover else 222)),
                (0.89, rgba((82, 74, 124) if hover else (22, 46, 86), 218 if hover else 200)),
                (1.00, rgba(DEEP_INDIGO, 0)),
            ],
        )
        v_mask = Image.new("L", (cw, ch), 0)
        ImageDraw.Draw(v_mask).polygon([(20, cy), (120, 18), (cw - 120, 18), (cw - 20, cy), (cw - 120, ch - 18), (120, ch - 18)], fill=255)
        if hover:
            composite_glow(band, cw * 0.28, cy, 240, SKY_BRIGHT, 100, 2.0)
            composite_glow(band, cw * 0.72, cy, 260, SAKURA_BRIGHT, 125, 2.0)
            composite_glow(band, cw * 0.50, 22, 320, GOLD_BRIGHT, 95, 2.1)
        else:
            composite_glow(band, cw * 0.50, 20, 260, SKY_BRIGHT, 48, 2.2)
        canvas.alpha_composite(apply_mask(band, v_mask.filter(ImageFilter.GaussianBlur(5))))
        draw_fading_hline(canvas, 96, cw - 96, 18, GOLD_BRIGHT if hover else SKY_PALE, 245 if hover else 175, 3)
        draw_fading_hline(canvas, 118, cw - 118, ch - 18, SAKURA_BRIGHT if hover else GOLD, 210 if hover else 135, 2)
        ov = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
        od = ImageDraw.Draw(ov)
        od.line([(132, 30), (96, cy), (132, ch - 30)], fill=rgba(GOLD_BRIGHT if hover else SKY_PALE, 220 if hover else 145), width=3, joint="curve")
        od.line([(cw - 132, 30), (cw - 96, cy), (cw - 132, ch - 30)], fill=rgba(SAKURA_BRIGHT if hover else SKY_PALE, 220 if hover else 145), width=3, joint="curve")
        sr = 18 if hover else 13
        draw_four_point_star(od, 152, cy, sr, sr, 0.22, fill=rgba(WHITE if hover else GOLD_BRIGHT, 250))
        draw_four_point_star(od, cw - 152, cy, sr - 2, sr - 2, 0.22, fill=rgba(SAKURA_BRIGHT if hover else SKY_PALE, 240))
        if hover:
            composite_glow(ov, 152, cy, 38, GOLD_BRIGHT, 115, 2.2)
            composite_glow(ov, cw - 152, cy, 38, SAKURA_BRIGHT, 110, 2.2)
        canvas.alpha_composite(ov)
        canvas.resize((W, H), Image.Resampling.LANCZOS).save(GUI_DIR / ("choice_hover.png" if hover else "choice_idle.png"))


def build_hud_ribbons_and_prefs_cards() -> None:
    S = 2
    # 1) hud_location_mist.png (520x96)
    W, H = 520, 96
    cw, ch = W * S, H * S
    c = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    mist_m = feathered_mist_mask(cw, ch, 74, 28, 40, 175, ellipse=True)
    c.alpha_composite(apply_mask(linear_gradient_h(cw, ch, [(0.0, rgba((14, 30, 60), 255)), (0.42, rgba((18, 38, 72), 235)), (0.80, rgba((22, 44, 80), 120)), (1.0, rgba((22, 44, 80), 0))]), mist_m))
    draw_fading_hline(c, 46, cw - 68, ch - 28, GOLD_BRIGHT, 225, 2, 0.28)
    ov = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    od.line([(44, ch - 46), (34, ch - 28), (118, ch - 28)], fill=rgba(GOLD_BRIGHT, 215), width=2)
    draw_four_point_star(od, 44, 32, 9, 9, fill=rgba(CREAM, 235))
    c.alpha_composite(ov)
    c.resize((W, H), Image.Resampling.LANCZOS).save(GUI_DIR / "hud_location_mist.png")

    # hud_sun_wave.png (32x32)
    ic = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    idw = ImageDraw.Draw(ic)
    idw.ellipse([18, 12, 42, 36], fill=rgba(GOLD_BRIGHT, 245))
    for i in range(8):
        a = math.radians(i * 45)
        idw.line([(30 + math.cos(a) * 15, 24 + math.sin(a) * 15), (30 + math.cos(a) * 20, 24 + math.sin(a) * 20)], fill=rgba(CREAM, 225), width=2)
    draw_wave_line(idw, 10, 54, 46, 4, 1.6, 0.2, rgba(SKY_PALE, 245), 3, 20)
    ic.resize((32, 32), Image.Resampling.LANCZOS).save(GUI_DIR / "hud_sun_wave.png")

    # 2) quick_mist_band.png (880x78 — spacious mobile thumb-friendly quick bar mist band!)
    W, H = 880, 78
    cw, ch = W * S, H * S
    c = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    c.alpha_composite(apply_mask(linear_gradient_h(cw, ch, [(0.0, rgba((16, 34, 66), 0)), (0.08, rgba((18, 38, 72), 238)), (0.50, rgba((20, 44, 82), 248)), (0.92, rgba((18, 38, 72), 238)), (1.0, rgba((16, 34, 66), 0))]), feathered_mist_mask(cw, ch, 56, 14, 24, 210)))
    draw_fading_hline(c, 64, cw - 64, 10, SKY_PALE, 130, 2)
    draw_fading_hline(c, 64, cw - 64, ch - 10, GOLD_BRIGHT, 185, 2)
    c.resize((W, H), Image.Resampling.LANCZOS).save(GUI_DIR / "quick_mist_band.png")

    # 2.5) Glowing OTA visual progress bar tracks (600x32: ota_progress_fill.png & ota_progress_empty.png)
    W, H = 600, 32
    cw, ch = W * S, H * S
    for filled, fn in [(True, "ota_progress_fill.png"), (False, "ota_progress_empty.png")]:
        c = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
        m = Image.new("L", (cw, ch), 0)
        ImageDraw.Draw(m).rounded_rectangle([6, 6, cw - 6, ch - 6], radius=24, fill=255)
        if filled:
            bg = linear_gradient_h(cw, ch, [
                (0.0, rgba((78, 178, 246), 255)),
                (0.45, rgba((124, 212, 246), 255)),
                (0.78, rgba((246, 168, 200), 255)),
                (1.0, rgba((254, 224, 166), 255)),
            ])
            composite_glow(bg, cw - 60, ch // 2, 120, WHITE, 130, 2.0)
        else:
            bg = linear_gradient_v(cw, ch, [(0.0, rgba((16, 34, 68), 220)), (1.0, rgba((10, 22, 46), 235))])
        c.alpha_composite(apply_mask(bg, m))
        d = ImageDraw.Draw(c)
        d.rounded_rectangle([6, 6, cw - 6, ch - 6], radius=24, outline=rgba(GOLD_BRIGHT if filled else SKY_PALE, 245 if filled else 135), width=3)
        if filled:
            draw_fading_hline(c, 28, cw - 28, 14, WHITE, 200, 3, 0.5)
        c.resize((W, H), Image.Resampling.LANCZOS).save(GUI_DIR / fn)

    # 3) affection_toast.png (580x124) — Spacious Summer Tanzaku Sunset-Glow Silk Ribbon
    W, H = 580, 124
    cw, ch = W * S, H * S
    c = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    afill = linear_gradient_h(cw, ch, [(0.0, rgba((32, 58, 108), 0)), (0.16, rgba((34, 62, 114), 238)), (0.54, rgba((62, 66, 116), 242)), (0.84, rgba((104, 68, 112), 225)), (1.0, rgba((104, 68, 112), 0))])
    composite_glow(afill, 185, ch // 2, 165, SKY_BRIGHT, 115, 2.0)
    composite_glow(afill, cw - 240, ch // 2, 195, SAKURA_BRIGHT, 135, 2.0)
    composite_glow(afill, cw * 0.48, 36, 220, GOLD_BRIGHT, 95, 2.2)
    c.alpha_composite(apply_mask(afill, feathered_mist_mask(cw, ch, 88, 26, 36, 232)))
    draw_fading_hline(c, 84, cw - 84, 24, GOLD_BRIGHT, 245, 3, 0.45)
    draw_fading_hline(c, 108, cw - 108, ch - 24, SAKURA_BRIGHT, 205, 2, 0.55)
    em = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    composite_glow(em, 152, ch // 2, 62, GOLD_BRIGHT, 120, 2.1)
    ed = ImageDraw.Draw(em)
    ex, ey = 152, ch // 2
    ed.ellipse([ex - 8, ey - 48, ex + 8, ey - 32], outline=rgba(GOLD_BRIGHT, 245), width=3)
    ed.pieslice([ex - 27, ey - 34, ex + 27, ey + 18], 180, 360, fill=rgba(SKY_BRIGHT, 228), outline=rgba(WHITE, 250), width=3)
    ed.line([(ex - 27, ey - 8), (ex + 27, ey - 8)], fill=rgba(CREAM, 248), width=3)
    ed.ellipse([ex - 5, ey - 6, ex + 5, ey + 4], fill=rgba(GOLD_BRIGHT, 255))
    ed.line([(ex, ey + 4), (ex, ey + 17)], fill=rgba(GOLD_BRIGHT, 240), width=2)
    ed.polygon([(ex - 9, ey + 15), (ex + 9, ey + 15), (ex + 11, ey + 46), (ex - 11, ey + 46)], fill=rgba(SAKURA_BRIGHT, 245), outline=rgba(GOLD_BRIGHT, 250))
    draw_four_point_star(ed, ex + 30, ey - 28, 13, 13, fill=rgba(WHITE, 250))
    draw_four_point_star(ed, cw - 118, ch // 2 - 12, 13, 13, fill=rgba(GOLD_BRIGHT, 230))
    c.alpha_composite(em)
    c.resize((W, H), Image.Resampling.LANCZOS).save(GUI_DIR / "affection_toast.png")

    # 4) prefs_card.png (650x380, 9-sliceable clean conservatory glass-journal card for Preferences 2x2 grid!)
    W, H = 650, 380
    cw, ch = W * S, H * S
    c = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    poly = rounded_chamfer_polygon(16, 16, cw - 16, ch - 16, 22)
    m = Image.new("L", (cw, ch), 0)
    ImageDraw.Draw(m).polygon(poly, fill=255)
    bg = linear_gradient_v(cw, ch, [(0.0, rgba((26, 54, 96), 218)), (0.55, rgba((17, 36, 68), 226)), (1.0, rgba((14, 28, 56), 232))])
    composite_glow(bg, 180, 40, 260, SKY_BRIGHT, 48, 2.1)
    composite_glow(bg, cw - 160, ch - 60, 240, SAKURA_BRIGHT, 42, 2.2)
    c.alpha_composite(apply_mask(bg, m))
    ov = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    od.line(poly + [poly[0]], fill=rgba(SKY_PALE, 155), width=3)
    draw_fading_hline(ov, 44, cw - 44, 18, GOLD_BRIGHT, 225, 3, 0.35)
    draw_fading_hline(ov, 44, cw - 44, ch - 18, SAKURA_BRIGHT, 145, 2, 0.65)
    c.alpha_composite(ov)
    c.resize((W, H), Image.Resampling.LANCZOS).save(GUI_DIR / "prefs_card.png")

    # 5) Clean flat-ribbon preference selector tabs (pref_tab_idle/hover/selected, 200x48 — ZERO pill boxes!)
    W, H = 200, 48
    cw, ch = W * S, H * S
    for state in ("idle", "hover", "selected"):
        c = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
        poly = rounded_chamfer_polygon(6, 8, cw - 6, ch - 8, 10)
        m = Image.new("L", (cw, ch), 0)
        ImageDraw.Draw(m).polygon(poly, fill=255)
        if state == "selected":
            bg = linear_gradient_h(cw, ch, [(0.0, rgba((54, 96, 152), 236)), (0.55, rgba((68, 82, 134), 238)), (1.0, rgba((108, 78, 128), 232))])
        elif state == "hover":
            bg = linear_gradient_h(cw, ch, [(0.0, rgba((36, 70, 122), 218)), (1.0, rgba((52, 74, 122), 218))])
        else:
            bg = linear_gradient_h(cw, ch, [(0.0, rgba((18, 38, 72), 185)), (1.0, rgba((22, 44, 80), 185))])
        c.alpha_composite(apply_mask(bg, m))
        d = ImageDraw.Draw(c)
        d.line(poly + [poly[0]], fill=rgba(GOLD_BRIGHT if state == "selected" else (SKY_PALE if state == "hover" else SKY_BLUE), 230 if state == "selected" else 135), width=3 if state == "selected" else 2)
        if state == "selected":
            draw_fading_hline(c, 18, cw - 18, ch - 9, GOLD_BRIGHT, 255, 4)
        c.resize((W, H), Image.Resampling.LANCZOS).save(GUI_DIR / f"pref_tab_{state}.png")

    # 6) notify.png, history_card.png, frame.png
    W, H = 620, 62
    cw, ch = W * S, H * S
    c = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    c.alpha_composite(apply_mask(linear_gradient_h(cw, ch, [(0.0, rgba((20, 44, 84), 0)), (0.12, rgba((22, 48, 90), 240)), (0.68, rgba((20, 40, 74), 215)), (1.0, rgba((20, 40, 74), 0))]), feathered_mist_mask(cw, ch, 54, 16, 22, 230)))
    draw_fading_hline(c, 58, cw - 78, 16, GOLD_BRIGHT, 220, 2, 0.32)
    draw_fading_hline(c, 58, cw - 98, ch - 16, SKY_PALE, 175, 2, 0.32)
    ov = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    draw_four_point_star(ImageDraw.Draw(ov), 82, ch // 2, 16, 16, fill=rgba(CREAM, 245))
    c.alpha_composite(ov)
    c.resize((W, H), Image.Resampling.LANCZOS).save(GUI_DIR / "notify.png")

    W, H = 1340, 136
    cw, ch = W * S, H * S
    c = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    p = rounded_chamfer_polygon(14, 10, cw - 14, ch - 10, 18)
    m = Image.new("L", (cw, ch), 0)
    ImageDraw.Draw(m).polygon(p, fill=255)
    bg = linear_gradient_h(cw, ch, [(0.0, rgba((24, 48, 86), 218)), (0.6, rgba((18, 36, 66), 208)), (1.0, rgba((22, 42, 76), 192))])
    ImageDraw.Draw(bg).line([(96, ch - 56), (cw - 70, ch - 56)], fill=rgba(CREAM, 26), width=2)
    c.alpha_composite(apply_mask(bg, m))
    d = ImageDraw.Draw(c)
    d.line(p + [p[0]], fill=rgba(SKY_PALE, 135), width=3)
    d.rectangle([26, 28, 36, ch - 28], fill=rgba(GOLD_BRIGHT, 225))
    draw_four_point_star(d, cw - 44, 38, 11, 11, fill=rgba(GOLD_BRIGHT, 185))
    c.resize((W, H), Image.Resampling.LANCZOS).save(GUI_DIR / "history_card.png")

    W, H = 760, 440
    cw, ch = W * S, H * S
    c = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    poly = rounded_chamfer_polygon(24, 24, cw - 24, ch - 24, 34)
    sm = Image.new("L", (cw, ch), 0)
    ImageDraw.Draw(sm).polygon([(px, py + 10) for px, py in poly], fill=150)
    c.alpha_composite(apply_mask(Image.new("RGBA", (cw, ch), rgba(DEEP_INDIGO, 255)), sm.filter(ImageFilter.GaussianBlur(16))))
    m = Image.new("L", (cw, ch), 0)
    ImageDraw.Draw(m).polygon(poly, fill=255)
    bg = linear_gradient_v(cw, ch, [(0.0, rgba((30, 62, 108), 238)), (0.5, rgba((18, 36, 68), 242)), (1.0, rgba((14, 27, 52), 246))])
    composite_glow(bg, cw // 2, 44, 380, SKY_BRIGHT, 68, 2.0)
    composite_glow(bg, cw - 144, ch - 104, 300, SAKURA_BRIGHT, 58, 2.1)
    c.alpha_composite(apply_mask(bg, m))
    ov = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    od.line(poly + [poly[0]], fill=rgba(SKY_PALE, 200), width=4)
    in_p = rounded_chamfer_polygon(38, 38, cw - 38, ch - 38, 24)
    od.line(in_p + [in_p[0]], fill=rgba(GOLD_BRIGHT, 195), width=2)
    for cx, cy in [(48, 48), (cw - 48, 48), (48, ch - 48), (cw - 48, ch - 48)]:
        draw_diamond(od, cx, cy, 12, 12, fill=rgba(SKY_BRIGHT, 225), outline=rgba(GOLD_BRIGHT, 250), width=3)
        draw_four_point_star(od, cx, cy, 16, 16, fill=rgba(CREAM, 245))
    c.alpha_composite(ov)
    c.resize((W, H), Image.Resampling.LANCZOS).save(GUI_DIR / "frame.png")


def build_menu_nav_slots_sliders_cursor() -> None:
    S = 2
    # Navigation ribbons
    for hover in (False, True):
        cw, ch = 760, 136
        canvas = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
        poly = [(28, 12), (cw - 42, 12), (cw - 18, ch / 2), (cw - 42, ch - 12), (28, ch - 12), (14, ch - 24), (14, 24)]
        m = Image.new("L", (cw, ch), 0)
        ImageDraw.Draw(m).polygon(poly, fill=255)
        bg = linear_gradient_h(cw, ch, [(0.0, rgba((52, 98, 156), 235)), (0.62, rgba((46, 74, 128), 228)), (1.0, rgba((114, 84, 134), 195))] if hover else [(0.0, rgba((20, 42, 78), 212)), (0.76, rgba((18, 36, 66), 195)), (1.0, rgba((26, 52, 92), 120))])
        canvas.alpha_composite(apply_mask(bg, m))
        draw_fading_hline(canvas, 28, cw - 36, 12, GOLD_BRIGHT if hover else SKY_PALE, 235 if hover else 155, 3, 0.35)
        draw_fading_hline(canvas, 28, cw - 36, ch - 12, SAKURA_BRIGHT if hover else GOLD, 200 if hover else 115, 2, 0.35)
        ov = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
        ImageDraw.Draw(ov).line([(24, 28), (24, ch - 28)], fill=rgba(SAKURA_BRIGHT if hover else GOLD, 240), width=6)
        draw_four_point_star(ImageDraw.Draw(ov), cw - 58, ch / 2, 13 if hover else 9, 13 if hover else 9, fill=rgba(CREAM if hover else GOLD, 235))
        canvas.alpha_composite(ov)
        canvas.resize((380, 68), Image.Resampling.LANCZOS).save(GUI_DIR / ("menu_btn_hover.png" if hover else "menu_btn_idle.png"))

    # Save slots
    for hover in (False, True):
        cw, ch = 860, 584
        canvas = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
        x0, y0, x1, y1 = 22, 34, cw - 22, ch - 18
        sm = Image.new("L", (cw, ch), 0)
        ImageDraw.Draw(sm).rectangle([x0, y0 + 8, x1, y1 + 10], fill=145 if hover else 115)
        canvas.alpha_composite(apply_mask(Image.new("RGBA", (cw, ch), rgba(GOLD_BRIGHT if hover else DEEP_INDIGO, 255)), sm.filter(ImageFilter.GaussianBlur(14))))
        p = rounded_chamfer_polygon(x0, y0, x1, y1, 12)
        m = Image.new("L", (cw, ch), 0)
        ImageDraw.Draw(m).polygon(p, fill=255)
        card = linear_gradient_v(cw, ch, [(0.0, rgba((44, 78, 128), 238)), (0.72, rgba((26, 48, 86), 240)), (1.0, rgba((52, 66, 108), 242))] if hover else [(0.0, rgba((24, 48, 86), 226)), (0.72, rgba((17, 34, 64), 232)), (1.0, rgba((20, 38, 70), 236))])
        canvas.alpha_composite(apply_mask(card, m))
        ov = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
        od = ImageDraw.Draw(ov)
        od.line(p + [p[0]], fill=rgba(GOLD_BRIGHT if hover else SKY_PALE, 245 if hover else 175), width=4 if hover else 3)
        od.rectangle([x0 + 24, y0 + 26, x1 - 24, y0 + 400], fill=rgba((12, 24, 46), 195), outline=rgba(GOLD if hover else SKY_PALE, 180 if hover else 120), width=2)
        od.line([(x0 + 36, y0 + 422), (x1 - 36, y0 + 422)], fill=rgba(GOLD_BRIGHT, 110 if hover else 70), width=2)
        od.ellipse([x1 - 82, y1 - 74, x1 - 30, y1 - 22], outline=rgba(GOLD_BRIGHT, 140 if hover else 88), width=2)
        draw_four_point_star(od, x1 - 56, y1 - 48, 11, 11, fill=rgba(SAKURA_BRIGHT if hover else GOLD_BRIGHT, 180 if hover else 125))
        canvas.alpha_composite(ov)
        tape = Image.new("RGBA", (220, 52), (0, 0, 0, 0))
        td = ImageDraw.Draw(tape)
        td.rectangle([8, 6, 212, 46], fill=rgba(SAKURA_BRIGHT if hover else SKY_PALE, 165 if hover else 135), outline=rgba(CREAM, 175), width=2)
        for sx in range(-20, 220, 22):
            td.line([(sx, 46), (sx + 24, 6)], fill=rgba(GOLD_BRIGHT if hover else CREAM, 110), width=4)
        tr = tape.rotate(-3.5, resample=Image.Resampling.BICUBIC, expand=True)
        tl = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
        tl.paste(tr, (int(cw / 2 - tr.width / 2), 4))
        canvas.alpha_composite(tl)
        canvas.resize((430, 292), Image.Resampling.LANCZOS).save(GUI_DIR / ("slot_hover.png" if hover else "slot_idle.png"))

    # Sliders & scrollbars (thicker thumb-friendly sliders for mobile touch!)
    for hover in (False, True):
        st = "hover" if hover else "idle"
        c = Image.new("RGBA", (960, 80), (0, 0, 0, 0))
        d = ImageDraw.Draw(c)
        d.rounded_rectangle([8, 22, 952, 58], radius=18, fill=rgba((18, 40, 76), 225), outline=rgba(GOLD_BRIGHT if hover else SKY_PALE, 225 if hover else 165), width=4)
        d.line([(28, 40), (932, 40)], fill=rgba(SKY_BRIGHT if hover else SKY_BLUE, 175 if hover else 115), width=6)
        c.resize((480, 40), Image.Resampling.LANCZOS).save(SLIDER_DIR / f"horizontal_{st}_bar.png")
        c = Image.new("RGBA", (80, 640), (0, 0, 0, 0))
        ImageDraw.Draw(c).rounded_rectangle([22, 8, 58, 632], radius=18, fill=rgba((18, 40, 76), 225), outline=rgba(GOLD_BRIGHT if hover else SKY_PALE, 225 if hover else 165), width=4)
        c.resize((40, 320), Image.Resampling.LANCZOS).save(SLIDER_DIR / f"vertical_{st}_bar.png")
        c = Image.new("RGBA", (88, 88), (0, 0, 0, 0))
        composite_glow(c, 44, 44, 40, GOLD_BRIGHT if hover else SKY_BRIGHT, 165 if hover else 125, 2.0)
        d = ImageDraw.Draw(c)
        d.ellipse([12, 12, 76, 76], fill=rgba(SAKURA_BRIGHT if hover else SKY_BRIGHT, 245), outline=rgba(GOLD_BRIGHT if hover else CREAM, 255), width=5)
        d.ellipse([24, 22, 40, 36], fill=rgba(WHITE, 235))
        draw_four_point_star(d, 44, 44, 17, 17, fill=rgba(CREAM, 240))
        img = c.resize((44, 44), Image.Resampling.LANCZOS)
        img.save(SLIDER_DIR / f"horizontal_{st}_thumb.png")
        img.save(SLIDER_DIR / f"vertical_{st}_thumb.png")
        for sz_i, sz_o, rect, fn in [
            ((32, 400), (16, 200), [8, 4, 24, 396], f"vertical_{st}_bar.png"),
            ((32, 128), (16, 64), [6, 4, 26, 124], f"vertical_{st}_thumb.png"),
            ((400, 32), (200, 16), [4, 8, 396, 24], f"horizontal_{st}_bar.png"),
            ((128, 32), (64, 16), [4, 6, 124, 26], f"horizontal_{st}_thumb.png"),
        ]:
            c = Image.new("RGBA", sz_i, (0, 0, 0, 0))
            is_th = "thumb" in fn
            ImageDraw.Draw(c).rounded_rectangle(rect, radius=8, fill=rgba(GOLD_BRIGHT if (hover and is_th) else (SKY_BRIGHT if is_th else DEEP_INDIGO), 235 if is_th else 150), outline=rgba(CREAM if is_th else SKY_PALE, 210 if is_th else 90), width=2)
            c.resize(sz_o, Image.Resampling.LANCZOS).save(SCROLLBAR_DIR / fn)

    # Cursor & Window icon
    c = Image.new("RGBA", (72, 72), (0, 0, 0, 0))
    d = ImageDraw.Draw(c)
    pts = [(8, 8), (54, 30), (34, 36), (26, 56)]
    d.polygon([(x + 3, y + 3) for x, y in pts], fill=rgba(DEEP_INDIGO, 145))
    d.polygon(pts, fill=rgba(SKY_PALE, 245), outline=rgba(DEEP_INDIGO, 235), width=3)
    d.polygon([(8, 8), (54, 30), (34, 36)], fill=rgba(SKY_BRIGHT, 235))
    d.line([(8, 8), (34, 36)], fill=rgba(WHITE, 235), width=2)
    draw_four_point_star(d, 52, 52, 13, 13, fill=rgba(GOLD_BRIGHT, 250))
    c.resize((36, 36), Image.Resampling.LANCZOS).save(CURSOR_DIR / "cursor.png")

    cw = 256
    c = Image.new("RGBA", (cw, cw), (0, 0, 0, 0))
    m = Image.new("L", (cw, cw), 0)
    ImageDraw.Draw(m).rounded_rectangle([12, 12, cw - 12, cw - 12], radius=56, fill=255)
    bg = linear_gradient_v(cw, cw, [(0.0, rgba((54, 134, 216), 255)), (0.6, rgba((32, 82, 152), 255)), (1.0, rgba((22, 46, 86), 255))])
    composite_glow(bg, 128, 70, 120, CREAM, 125, 2.0)
    c.alpha_composite(apply_mask(bg, m))
    d = ImageDraw.Draw(c)
    d.rounded_rectangle([12, 12, cw - 12, cw - 12], radius=56, outline=rgba(GOLD_BRIGHT, 245), width=8)
    d.pieslice([70, 54, 186, 168], 180, 360, fill=rgba(SKY_PALE, 225), outline=rgba(WHITE, 250), width=6)
    d.line([(70, 111), (186, 111)], fill=rgba(CREAM, 250), width=6)
    d.line([(128, 111), (128, 144)], fill=rgba(GOLD_BRIGHT, 250), width=6)
    d.rectangle([106, 144, 150, 212], fill=rgba(SAKURA_BRIGHT, 240), outline=rgba(GOLD_BRIGHT, 250), width=5)
    draw_four_point_star(d, 192, 66, 22, 22, fill=rgba(GOLD_BRIGHT, 250))
    c.resize((128, 128), Image.Resampling.LANCZOS).save(GUI_DIR / "window_icon.png")


def build_gui_button_and_fallback_assets() -> None:
    """Build complete theme-matched game/gui/button/, game/gui/bar/, skip.png & nvl.png assets
    so Ren'Py DynamicImage & gui.*_properties resolve 100% cleanly on both desktop and Android phone."""
    BUTTON_DIR.mkdir(parents=True, exist_ok=True)
    BAR_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Generic button backgrounds (260x56, 9-slice friendly for gui.button_borders = Borders(8,6,8,6))
    btn_specs = {
        "background.png": (
            [(0.0, rgba((20, 42, 78), 196)), (1.0, rgba((14, 30, 58), 210))],
            rgba(SKY_PALE, 130), rgba(GOLD, 90), None
        ),
        "idle_background.png": (
            [(0.0, rgba((22, 46, 84), 205)), (1.0, rgba((15, 32, 62), 215))],
            rgba(SKY_PALE, 145), rgba(GOLD, 100), None
        ),
        "hover_background.png": (
            [(0.0, rgba((48, 92, 152), 232)), (0.65, rgba((40, 68, 122), 228)), (1.0, rgba((108, 78, 128), 212))],
            rgba(GOLD_BRIGHT, 235), rgba(SAKURA_BRIGHT, 185), rgba(GOLD_BRIGHT, 235)
        ),
        "insensitive_background.png": (
            [(0.0, rgba((16, 30, 54), 120)), (1.0, rgba((12, 24, 44), 128))],
            rgba((124, 147, 176), 90), rgba((124, 147, 176), 60), None
        ),
        "selected_idle_background.png": (
            [(0.0, rgba((42, 82, 138), 228)), (1.0, rgba((78, 58, 108), 222))],
            rgba(GOLD_BRIGHT, 220), rgba(SAKURA_BRIGHT, 165), rgba(GOLD_BRIGHT, 240)
        ),
        "selected_hover_background.png": (
            [(0.0, rgba((58, 106, 168), 240)), (1.0, rgba((126, 84, 138), 232))],
            rgba(CREAM, 245), rgba(GOLD_BRIGHT, 215), rgba(SAKURA_BRIGHT, 250)
        ),
    }
    for fname, (stops, rim_top, rim_bot, accent_bar) in btn_specs.items():
        cw, ch = 520, 112
        canvas = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
        mask = Image.new("L", (cw, ch), 0)
        ImageDraw.Draw(mask).rounded_rectangle([4, 4, cw - 4, ch - 4], radius=10, fill=255)
        bg = linear_gradient_h(cw, ch, stops)
        canvas.alpha_composite(apply_mask(bg, mask))
        ov = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
        od = ImageDraw.Draw(ov)
        od.rounded_rectangle([4, 4, cw - 4, ch - 4], radius=10, outline=rim_top, width=3)
        od.line([(16, ch - 6), (cw - 16, ch - 6)], fill=rim_bot, width=2)
        if accent_bar is not None:
            od.line([(12, 18), (12, ch - 18)], fill=accent_bar, width=5)
        canvas.alpha_composite(ov)
        canvas.resize((260, 56), Image.Resampling.LANCZOS).save(BUTTON_DIR / fname)

    # 2. Check & Radio foreground indicators (24x56 matching gui.check/radio_button_borders left=24)
    for selected in (False, True):
        c = Image.new("RGBA", (48, 112), (0, 0, 0, 0))
        d = ImageDraw.Draw(c)
        d.rounded_rectangle([8, 38, 40, 74], radius=6, fill=rgba(DEEP_NAVY, 190), outline=rgba(GOLD_BRIGHT if selected else SKY_PALE, 230 if selected else 160), width=3)
        if selected:
            draw_four_point_star(d, 24, 56, 11, 11, fill=rgba(GOLD_BRIGHT, 250), outline=rgba(CREAM, 240), width=1)
        c.resize((24, 56), Image.Resampling.LANCZOS).save(BUTTON_DIR / ("check_selected_foreground.png" if selected else "check_foreground.png"))

        r = Image.new("RGBA", (48, 112), (0, 0, 0, 0))
        rd = ImageDraw.Draw(r)
        rd.ellipse([8, 40, 40, 72], fill=rgba(DEEP_NAVY, 190), outline=rgba(GOLD_BRIGHT if selected else SKY_PALE, 230 if selected else 160), width=3)
        if selected:
            rd.ellipse([16, 48, 32, 64], fill=rgba(SAKURA_BRIGHT, 250), outline=rgba(CREAM, 230), width=2)
        r.resize((24, 56), Image.Resampling.LANCZOS).save(BUTTON_DIR / ("radio_selected_foreground.png" if selected else "radio_foreground.png"))

    # 3. Quick button subtle transparent washes (76x54)
    for hover in (False, True):
        c = Image.new("RGBA", (152, 108), (0, 0, 0, 0))
        d = ImageDraw.Draw(c)
        if hover:
            d.rounded_rectangle([6, 6, 146, 102], radius=12, fill=rgba(GOLD, 52), outline=rgba(GOLD_BRIGHT, 165), width=2)
        else:
            d.rounded_rectangle([6, 6, 146, 102], radius=12, fill=rgba(DEEP_INDIGO, 20), outline=rgba(SKY_PALE, 40), width=1)
        c.resize((76, 54), Image.Resampling.LANCZOS).save(BUTTON_DIR / ("quick_hover_background.png" if hover else "quick_idle_background.png"))

    # 4. Sync choice & slot button backgrounds from existing theme assets
    for src_name, dst_name in [
        ("choice_idle.png", "choice_idle_background.png"),
        ("choice_hover.png", "choice_hover_background.png"),
        ("slot_idle.png", "slot_idle_background.png"),
        ("slot_hover.png", "slot_hover_background.png"),
    ]:
        src = GUI_DIR / src_name
        if src.exists():
            Image.open(src).save(BUTTON_DIR / dst_name)

    # 5. Bar tracks (gui/bar/{left,right,top,bottom}.png)
    for fname, sz_i, sz_o, rect, filled in [
        ("left.png", (960, 56), (480, 28), [8, 16, 952, 40], True),
        ("right.png", (960, 56), (480, 28), [8, 16, 952, 40], False),
        ("bottom.png", (56, 640), (28, 320), [16, 8, 40, 632], True),
        ("top.png", (56, 640), (28, 320), [16, 8, 40, 632], False),
    ]:
        c = Image.new("RGBA", sz_i, (0, 0, 0, 0))
        d = ImageDraw.Draw(c)
        fill_c = rgba(SKY_BRIGHT, 235) if filled else rgba((18, 40, 76), 205)
        out_c = rgba(GOLD_BRIGHT, 225) if filled else rgba(SKY_PALE, 135)
        d.rounded_rectangle(rect, radius=10, fill=fill_c, outline=out_c, width=3)
        c.resize(sz_o, Image.Resampling.LANCZOS).save(BAR_DIR / fname)

    # 6. gui/skip.png & gui/nvl.png fallback assets
    notify_src = GUI_DIR / "notify.png"
    if notify_src.exists():
        Image.open(notify_src).save(GUI_DIR / "skip.png")
    nvl = linear_gradient_v(256, 256, [(0.0, rgba((15, 30, 58), 216)), (1.0, rgba((10, 20, 42), 226))])
    nd = ImageDraw.Draw(nvl)
    nd.line([(0, 1), (255, 1)], fill=rgba(GOLD_BRIGHT, 140), width=2)
    nd.line([(0, 254), (255, 254)], fill=rgba(SKY_PALE, 110), width=2)
    nvl.save(GUI_DIR / "nvl.png")


# ---------------------------------------------------------------------------
# 6. MAKOTO SHINKAI PROCEDURAL BACKGROUNDS & OVERLAYS
# ---------------------------------------------------------------------------
def render_shinkai_summer_sky(w=1920, h=1080, for_menu=False) -> Image.Image:
    horizon = int(h * 0.69)
    bg = linear_gradient_v(w, h, [(0.0, rgba((24, 92, 186), 255)), (0.24, rgba((58, 146, 226), 255)), (0.50, rgba((124, 196, 248), 255)), (0.67, rgba((226, 242, 255), 255)), (0.695, rgba((54, 142, 212), 255)), (0.78, rgba((34, 108, 184), 255)), (0.92, rgba((22, 66, 132), 255)), (1.0, rgba((16, 42, 92), 255))])
    cm = Image.new("L", (w, h), 0)
    cbm = ImageDraw.Draw(cm)
    for px, py, r in [(1420, 440, 220), (1560, 355, 205), (1695, 425, 235), (1255, 515, 190), (1125, 585, 170), (1805, 520, 220), (330, 585, 165), (495, 622, 145), (960, 628, 155), (1440, 595, 260), (1660, 615, 250), (195, 635, 140)]:
        cbm.ellipse([px - r, py - r * 0.85, px + r, py + r * 0.85], fill=235)
    sky_mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(sky_mask).rectangle([0, 0, w, horizon + 4], fill=255)
    cloud_col = linear_gradient_v(w, h, [(0.24, rgba(WHITE, 255)), (0.42, rgba(CREAM, 255)), (0.56, rgba((218, 234, 252), 255)), (0.68, rgba((166, 198, 236), 255)), (1.0, rgba((166, 198, 236), 255))])
    bg.alpha_composite(apply_mask(cloud_col, ImageChops.multiply(cm.filter(ImageFilter.GaussianBlur(18)), sky_mask)))
    cl = Image.new("L", (w, h), 0)
    clm = ImageDraw.Draw(cl)
    for px, py, r in [(1410, 408, 170), (1552, 326, 162), (1680, 392, 182), (1262, 495, 142), (1135, 560, 126), (335, 566, 124), (1508, 505, 172), (1748, 492, 168)]:
        clm.ellipse([px - r, py - r * 0.80, px + r, py + r * 0.80], fill=220)
    bg.alpha_composite(apply_mask(Image.new("RGBA", (w, h), rgba(WHITE, 255)), ImageChops.multiply(cl.filter(ImageFilter.GaussianBlur(14)), sky_mask)))

    land = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ld = ImageDraw.Draw(land)
    ld.polygon([(0, horizon + 4), (0, horizon - 38), (220, horizon - 54), (480, horizon - 26), (720, horizon - 8), (820, horizon + 4)], fill=rgba((58, 108, 162), 185))
    ld.polygon([(1520, horizon + 4), (1640, horizon - 24), (1820, horizon - 46), (1920, horizon - 36), (1920, horizon + 4)], fill=rgba((68, 120, 174), 165))
    ld.line([(1220, 0), (1920, 290)], fill=rgba(DEEP_INDIGO, 65), width=2)
    ld.line([(1260, 0), (1920, 255)], fill=rgba(DEEP_INDIGO, 50), width=1)
    bg.alpha_composite(land)

    sea = Image.new("RGBA", (w, h), (255, 250, 240, 0))
    sd = ImageDraw.Draw(sea)
    sun_x = int(w * 0.66)
    for row in range(horizon + 6, h, 9):
        t = (row - horizon) / max(1, h - horizon)
        span = int(60 + t * 360)
        al = int(155 * (1.0 - t * 0.55))
        for seg in range(-4, 5):
            gx = sun_x + int(seg * span * 0.24 + math.sin(row * 0.13 + seg) * 28)
            gw = int(14 + (1 - abs(seg) / 5.0) * (20 + t * 36))
            sd.rounded_rectangle([gx - gw, row, gx + gw, row + 3], radius=2, fill=rgba(CREAM, al))
        if row % 27 == 0:
            draw_wave_line(sd, 0, w, row, 3, 9.0, row * 0.1, rgba(SKY_PALE, 46), 2, 90)
    bg.alpha_composite(sea.filter(ImageFilter.GaussianBlur(1.2)))

    rays = Image.new("RGBA", (w, h), (255, 248, 238, 0))
    rd = ImageDraw.Draw(rays)
    for rx, rw, col in [(1120, 180, rgba(CREAM, 38)), (1360, 110, rgba(GOLD_BRIGHT, 34)), (860, 140, rgba(SKY_PALE, 28)), (1580, 160, rgba(SAKURA_BRIGHT, 26))]:
        rd.polygon([(rx, 0), (rx + rw, 0), (rx + rw - 540, h), (rx - 540, h)], fill=col)
    bg.alpha_composite(rays.filter(ImageFilter.GaussianBlur(28)))

    composite_glow(bg, sun_x, int(h * 0.22), 360, CREAM, 155, 2.0)
    composite_glow(bg, sun_x, int(h * 0.22), 180, WHITE, 165, 1.8)
    for bx, by, br, bc, ba in [(sun_x - 240, int(h * 0.36), 54, SKY_PALE, 68), (sun_x - 420, int(h * 0.48), 38, GOLD_BRIGHT, 76), (sun_x - 560, int(h * 0.58), 66, SAKURA_BRIGHT, 52), (sun_x + 210, int(h * 0.32), 44, SEAFOAM, 62), (320, 260, 58, CREAM, 48), (1580, 740, 48, GOLD_BRIGHT, 58)]:
        composite_glow(bg, bx, by, br, bc, ba, 1.6)
    if for_menu:
        # Subtle bottom atmospheric veil so bottom-left title & bottom-right True Epilogue shine while upper sea/clouds stay bright!
        bg.alpha_composite(linear_gradient_v(w, h, [(0.0, (0, 0, 0, 0)), (0.66, (0, 0, 0, 0)), (1.0, rgba(DEEP_NAVY, 145))]))
    return bg


def build_backgrounds_and_overlays() -> None:
    render_shinkai_summer_sky(1920, 1080, for_menu=True).save(GUI_DIR / "main_menu_bg.png")
    gm_bg = render_shinkai_summer_sky(1920, 1080, for_menu=False).filter(ImageFilter.GaussianBlur(10))
    gm_bg.alpha_composite(linear_gradient_v(1920, 1080, [(0.0, rgba(DEEP_INDIGO, 182)), (1.0, rgba(DEEP_NAVY, 212))]))
    gm_bg.save(GUI_DIR / "game_menu_bg.png")
    Image.new("RGBA", (1920, 1080), rgba((10, 20, 40), 175)).save(OVERLAY_DIR / "confirm.png")
    linear_gradient_h(1920, 1080, [(0.0, rgba((14, 28, 54), 195)), (0.24, rgba((16, 32, 60), 145)), (0.26, (0, 0, 0, 0)), (1.0, (0, 0, 0, 0))]).save(OVERLAY_DIR / "game_menu.png")


# ---------------------------------------------------------------------------
# 7. THREE HIGH-RES COMPOSITE VERIFICATION PREVIEWS (docs/ui_*.png)
# ---------------------------------------------------------------------------
def _paste(canvas: Image.Image, img: Image.Image, x: int, y: int) -> None:
    tmp = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    tmp.paste(img, (x, y))
    canvas.alpha_composite(tmp)


def _wrap_text(text: str, font: ImageFont.FreeTypeFont, max_w: int) -> List[str]:
    lines, cur = [], ""
    d = ImageDraw.Draw(Image.new("L", (10, 10), 0))
    for ch in text:
        cand = cur + ch
        bb = d.textbbox((0, 0), cand, font=font)
        if bb[2] - bb[0] > max_w and cur:
            lines.append(cur)
            cur = ch
        else:
            cur = cand
    if cur:
        lines.append(cur)
    return lines


def build_ui_preview_mockup() -> None:
    """Preview 1: Bilingual max-length bounds stress test + zero-capsule HUD + frameless gradient name + v2/v3 textbox."""
    W, H = 1920, 1080
    canvas = render_shinkai_summer_sky(W, H, for_menu=False)

    textbox = Image.open(TEXTBOX_DIR / "textbox_base.png").convert("RGBA")
    name_mist = Image.open(TEXTBOX_DIR / "name_frost_ribbon.png").convert("RGBA")
    name_bi = Image.open(TEXTBOX_DIR / "name_bi_honoka.png").convert("RGBA")
    badge_honoka = Image.open(TEXTBOX_DIR / "badge_honoka.png").convert("RGBA")
    pendant = Image.open(TEXTBOX_DIR / "windchime_pendant.png").convert("RGBA")
    sparkle = Image.open(TEXTBOX_DIR / "prism_sparkle.png").convert("RGBA")
    petal = Image.open(TEXTBOX_DIR / "floating_petal.png").convert("RGBA")
    ctc = Image.open(TEXTBOX_DIR / "ctc_chime.png").convert("RGBA")
    choice_idle = Image.open(GUI_DIR / "choice_idle.png").convert("RGBA")
    choice_hover = Image.open(GUI_DIR / "choice_hover.png").convert("RGBA")
    hud_mist = Image.open(GUI_DIR / "hud_location_mist.png").convert("RGBA")
    hud_sun = Image.open(GUI_DIR / "hud_sun_wave.png").convert("RGBA")
    quick_mist = Image.open(GUI_DIR / "quick_mist_band.png").convert("RGBA")
    aff_toast = Image.open(GUI_DIR / "affection_toast.png").convert("RGBA")

    for orb_name, x, y, sc in [("bokeh_orb_gold.png", 240, 170, 1.3), ("bokeh_orb_blue.png", 1620, 190, 1.15), ("bokeh_orb_pink.png", 1480, 410, 0.9), ("bokeh_orb_gold.png", 410, 480, 0.85)]:
        o = Image.open(TEXTBOX_DIR / orb_name).convert("RGBA")
        _paste(canvas, o.resize((int(o.width * sc), int(o.height * sc)), Image.Resampling.LANCZOS), x, y)
    for px, py, ang in [(360, 290, 18), (1540, 250, -32), (1680, 620, 14), (210, 650, -18)]:
        _paste(canvas, petal.rotate(ang, resample=Image.Resampling.BICUBIC, expand=True), px, py)

    # Top-left frameless cinema calendar HUD (pure Chinese, cutout-safe margin x=44)
    _paste(canvas, hud_mist, 44, 22)
    _paste(canvas, hud_sun, 200, 46)
    render_gradient_text(canvas, (80, 34), "08.15", load_font("NotoSerifSC-Bold.ttf", 40), [(0.0, rgba(WHITE, 255)), (0.6, rgba(GOLD_BRIGHT, 255)), (1.0, rgba(GOLD, 255))], stroke_w=2, shadow_blur=3)
    d = ImageDraw.Draw(canvas)
    d.line([(190, 80), (202, 42)], fill=rgba(GOLD_BRIGHT, 215), width=2)
    d.text((240, 36), "汐见町 · 临海电车坡道", font=load_font("NotoSansSC-Bold.ttf", 25), fill=rgba(CREAM, 252))
    d.text((240, 68), "晴  ·  海风微暖", font=load_font("NotoSansSC-Bold.ttf", 19), fill=rgba(GOLD_BRIGHT, 238))

    # Top-right spacious affection ribbon
    tx, ty = W - aff_toast.width - 44, 24
    _paste(canvas, aff_toast, tx, ty)
    d = ImageDraw.Draw(canvas)
    d.text((tx + 128, ty + 25), "风铃轻响 · 浅羽 穗花  +1", font=load_font("NotoSerifSC-Bold.ttf", 28), fill=rgba(DEEP_NAVY, 195))
    d.text((tx + 126, ty + 23), "风铃轻响 · 浅羽 穗花  +1", font=load_font("NotoSerifSC-Bold.ttf", 28), fill=rgba(CREAM, 255))
    d.text((tx + 126, ty + 66), "「好像听见了盛夏里，只属于两个人的清音。」", font=load_font("NotoSansSC-Regular.ttf", 19), fill=rgba(GOLD_BRIGHT, 248))

    # Center bilingual feathered choice ribbons (enlarged for mobile!)
    ch_idle_lg = choice_idle.resize((1120, 110), Image.Resampling.LANCZOS)
    ch_hov_lg = choice_hover.resize((1120, 110), Image.Resampling.LANCZOS)
    cx_ch = (W - ch_idle_lg.width) // 2
    _paste(canvas, ch_hov_lg, cx_ch, 310)
    _paste(canvas, ch_idle_lg, cx_ch, 444)
    f_ch_ja = load_font("NotoSansSC-Bold.ttf", 28)
    f_ch_zh = load_font("NotoSansSC-Regular.ttf", 22)
    d = ImageDraw.Draw(canvas)
    for y_box, ja_c, zh_c, is_h in [
        (310, "「ガラス温室で一緒に風鈴の音を聴こう、今日の風は優しいから。」", "「一起去旧玻璃花房听风铃吧，今天的风刚好很温柔。」", True),
        (444, "「海辺の駅でラムネを二本買って、ゆっくり坂道を登ろう。」", "「先在海边电车站买两瓶弹珠汽水，慢慢走上坡道。」", False),
    ]:
        b1 = d.textbbox((0, 0), ja_c, font=f_ch_ja)
        b2 = d.textbbox((0, 0), zh_c, font=f_ch_zh)
        d.text((W / 2 - (b1[2] - b1[0]) / 2, y_box + 20), ja_c, font=f_ch_ja, fill=rgba(WHITE if is_h else SKY_PALE, 255))
        d.text((W / 2 - (b2[2] - b2[0]) / 2, y_box + 60), zh_c, font=f_ch_zh, fill=rgba(GOLD_BRIGHT if is_h else CREAM, 238))

    # Main textbox (1780x326) + frameless bilingual gradient name + spacious 7-btn touch quick bar + windchime
    tb_x, tb_y = (W - textbox.width) // 2, H - textbox.height - 18
    _paste(canvas, textbox, tb_x, tb_y)
    _paste(canvas, sparkle.resize((42, 42), Image.Resampling.LANCZOS), tb_x + 1696, tb_y + 258)
    _paste(canvas, sparkle.resize((36, 36), Image.Resampling.LANCZOS), tb_x + 855, tb_y + 10)

    nm_x, nm_y = tb_x + 86, tb_y - 36
    _paste(canvas, name_mist, nm_x, nm_y)
    _paste(canvas, badge_honoka, nm_x + 48, nm_y + 18)
    _paste(canvas, name_bi, nm_x + 98, nm_y + 10)

    qm_x, qm_y = tb_x + 756, tb_y - 68
    _paste(canvas, quick_mist, qm_x, qm_y)
    f_ql = load_font("NotoSansSC-Bold.ttf", 22)
    for idx, (ic_name, label, is_hov) in enumerate([
        ("quick_history", "历史", False), ("quick_skip", "快进", False), ("quick_auto", "自动", True),
        ("quick_qsave", "快存", False), ("quick_save", "存档", False), ("quick_hide", "隐藏", False), ("quick_prefs", "设置", False),
    ]):
        ic_img = Image.open(ICONS_DIR / f"{ic_name}_{'hover' if is_hov else 'idle'}.png").convert("RGBA").resize((30, 30), Image.Resampling.LANCZOS)
        ix = qm_x + 42 + idx * 116
        _paste(canvas, ic_img, ix + 34, qm_y + 6)
        d = ImageDraw.Draw(canvas)
        lbb = d.textbbox((0, 0), label, font=f_ql)
        d.text((ix + 49 - (lbb[2] - lbb[0]) / 2, qm_y + 39), label, font=f_ql, fill=rgba(GOLD_BRIGHT if is_hov else SKY_PALE, 250))

    _paste(canvas, pendant.rotate(5.0, resample=Image.Resampling.BICUBIC, expand=True), tb_x + textbox.width - 166, tb_y + 22)

    # STRICT MAX-LENGTH BILINGUAL STRESS TEST AT DEFAULT 1.15x MOBILE FONT SCALE (35px JP + 29px CN inside safe box x=186..1506, y=54..302!)
    safe_x, safe_w = tb_x + 186, 1320
    ja_max = "「晴真くん、見て！この押し花に閉じ込めた桜と汐見の海風、きっと来年の夏までずっと覚えていられるよ。」"
    zh_max = "「晴真君你看！把这瓣压好的樱花和汐见的海风一起封进书签里，明年夏天也一定能清晰回想起来呀。」"
    f_ja = load_font("NotoSansSC-Regular.ttf", 35)
    f_zh = load_font("NotoSansSC-Regular.ttf", 29)
    d = ImageDraw.Draw(canvas)
    cur_y = tb_y + 58
    for ln in _wrap_text(ja_max, f_ja, safe_w):
        d.text((safe_x + 2, cur_y + 2), ln, font=f_ja, fill=rgba((8, 16, 32), 215))
        d.text((safe_x, cur_y), ln, font=f_ja, fill=rgba(WHITE, 255))
        cur_y += 45
    cur_y += 10
    last_w = 0
    for ln in _wrap_text(zh_max, f_zh, safe_w):
        d.text((safe_x + 2, cur_y + 2), ln, font=f_zh, fill=rgba((8, 16, 32), 205))
        d.text((safe_x, cur_y), ln, font=f_zh, fill=rgba((204, 228, 252), 242))
        bb_l = d.textbbox((0, 0), ln, font=f_zh)
        last_w = bb_l[2] - bb_l[0]
        cur_y += 38
    _paste(canvas, ctc.resize((34, 34), Image.Resampling.LANCZOS), safe_x + min(last_w + 14, safe_w - 36), cur_y - 36)

    d = ImageDraw.Draw(canvas)
    d.text((44, H - 24), "手机大字双语满字数防超框实测预览 · 默认 1.15 倍字号 · 《汐见风铃与盛夏微光》", font=load_font("NotoSansSC-Regular.ttf", 16), fill=rgba(CREAM, 185))
    canvas.convert("RGB").save(DOCS_DIR / "ui_preview_mockup.png", optimize=True)


def build_main_menu_preview() -> None:
    """Preview 2: Pure-Chinese Multi-Material Summer Collage Main Menu with prominent 追更更新 card!"""
    W, H = 1920, 1080
    real_bg = GAME_DIR / "images" / "bg" / "bg_title_seabreeze.png"
    if real_bg.exists():
        canvas = Image.open(real_bg).convert("RGBA").resize((W, H), Image.Resampling.LANCZOS)
    else:
        canvas = Image.open(GUI_DIR / "main_menu_bg.png").convert("RGBA")

    petal = Image.open(TEXTBOX_DIR / "floating_petal.png").convert("RGBA")
    for orb_name, x, y, sc in [("bokeh_orb_gold.png", 68, 40, 1.25), ("bokeh_orb_blue.png", 560, 210, 0.95), ("bokeh_orb_pink.png", 920, 520, 0.85)]:
        o = Image.open(TEXTBOX_DIR / orb_name).convert("RGBA")
        _paste(canvas, o.resize((int(o.width * sc), int(o.height * sc)), Image.Resampling.LANCZOS), x, y)
    for px, py, ang in [(490, 320, 22), (830, 180, -28), (1120, 760, 14)]:
        _paste(canvas, petal.rotate(ang, resample=Image.Resampling.BICUBIC, expand=True), px, py)

    logo = Image.open(GUI_DIR / "title_logo.png").convert("RGBA")
    _paste(canvas, logo, 54, 40)

    btn_start = Image.open(COLLAGE_DIR / "btn_start_hover.png").convert("RGBA")
    btn_cont = Image.open(COLLAGE_DIR / "btn_continue_idle.png").convert("RGBA")
    btn_load = Image.open(COLLAGE_DIR / "btn_load_idle.png").convert("RGBA")
    btn_gal = Image.open(COLLAGE_DIR / "btn_gallery_idle.png").convert("RGBA")
    btn_mus = Image.open(COLLAGE_DIR / "btn_music_idle.png").convert("RGBA")

    _paste(canvas, btn_start, 76, 388)
    _paste(canvas, btn_cont.rotate(3.2, resample=Image.Resampling.BICUBIC, expand=True), 74, 506)
    _paste(canvas, btn_load.rotate(-2.8, resample=Image.Resampling.BICUBIC, expand=True), 146, 636)
    _paste(canvas, btn_gal.rotate(2.4, resample=Image.Resampling.BICUBIC, expand=True), 66, 796)
    _paste(canvas, btn_mus.rotate(-2.2, resample=Image.Resampling.BICUBIC, expand=True), 252, 834)

    # Prominent 追更更新 collage card + 终章彩蛋 card (100% pure Chinese!)
    ota_card = Image.open(COLLAGE_DIR / "btn_ota_hover.png").convert("RGBA")
    ox, oy = W - ota_card.width - 44, H - 308
    _paste(canvas, ota_card, ox, oy)
    d = ImageDraw.Draw(canvas)
    d.text((ox + 106, oy + 18), "追更更新", font=load_font("NotoSerifSC-Bold.ttf", 32), fill=rgba(GOLD_BRIGHT, 255))
    d.text((ox + 108, oy + 60), "连载剧场 · 发现新集与在线升级", font=load_font("NotoSansSC-Bold.ttf", 19), fill=rgba(SAKURA_BRIGHT, 248))
    d.rounded_rectangle([ox + 332, oy + 14, ox + 402, oy + 46], radius=12, fill=rgba((220, 74, 120), 235), outline=rgba(GOLD_BRIGHT, 240), width=2)
    d.text((ox + 347, oy + 18), "新集", font=load_font("NotoSansSC-Bold.ttf", 19), fill=rgba(WHITE, 255))

    ep_card = Image.open(COLLAGE_DIR / "true_epilogue_idle.png").convert("RGBA").resize((420, 92), Image.Resampling.LANCZOS)
    ex, ey = W - ep_card.width - 44, H - 196
    _paste(canvas, ep_card, ex, ey)
    d = ImageDraw.Draw(canvas)
    d.text((ex + 92, ey + 15), "终章彩蛋 · 盛夏微光", font=load_font("NotoSerifSC-Bold.ttf", 25), fill=rgba(GOLD_BRIGHT, 252))
    d.text((ex + 92, ey + 52), "全通四位女主后点亮解锁", font=load_font("NotoSansSC-Regular.ttf", 18), fill=rgba(SKY_PALE, 240))

    fmist = Image.open(COLLAGE_DIR / "footer_mist.png").convert("RGBA")
    fx, fy = W - fmist.width - 40, H - fmist.height - 20
    _paste(canvas, fmist, fx, fy)
    d = ImageDraw.Draw(canvas)
    f_ft = load_font("NotoSansSC-Bold.ttf", 26)
    for ox_f, lbl_f, col_f in [(64, "系统设置", CREAM), (232, "关于汐见", SKY_PALE), (400, "告别盛夏", SAKURA_BRIGHT)]:
        draw_four_point_star(d, fx + ox_f - 16, fy + 34, 8, 8, 0.25, fill=rgba(GOLD_BRIGHT, 245))
        d.text((fx + ox_f, fy + 18), lbl_f, font=f_ft, fill=rgba(col_f, 250))

    canvas.convert("RGB").save(DOCS_DIR / "ui_main_menu_preview.png", optimize=True)


def build_preferences_preview() -> None:
    """Preview 3: New Mobile-Friendly 3-Tab Pure-Chinese Preferences Screen (Text & Font Scale + Live Preview)."""
    W, H = 1920, 1080
    canvas = Image.open(GUI_DIR / "game_menu_bg.png").convert("RGBA")
    canvas.alpha_composite(Image.open(OVERLAY_DIR / "game_menu.png").convert("RGBA"))

    card = Image.open(GUI_DIR / "prefs_card.png").convert("RGBA")
    tab_idle = Image.open(GUI_DIR / "pref_tab_idle.png").convert("RGBA")
    tab_sel = Image.open(GUI_DIR / "pref_tab_selected.png").convert("RGBA")
    nav_idle = Image.open(GUI_DIR / "menu_btn_idle.png").convert("RGBA").resize((340, 68), Image.Resampling.LANCZOS)
    nav_hov = Image.open(GUI_DIR / "menu_btn_hover.png").convert("RGBA").resize((340, 68), Image.Resampling.LANCZOS)
    s_bar = Image.open(SLIDER_DIR / "horizontal_idle_bar.png").convert("RGBA").resize((600, 40), Image.Resampling.LANCZOS)
    s_thumb = Image.open(SLIDER_DIR / "horizontal_hover_thumb.png").convert("RGBA").resize((44, 44), Image.Resampling.LANCZOS)
    sparkle = Image.open(TEXTBOX_DIR / "prism_sparkle.png").convert("RGBA").resize((40, 40), Image.Resampling.LANCZOS)

    f_title = load_font("NotoSerifSC-Bold.ttf", 46)
    f_nav = load_font("NotoSansSC-Bold.ttf", 30)
    f_top_tab = load_font("NotoSansSC-Bold.ttf", 32)
    f_lbl = load_font("NotoSansSC-Bold.ttf", 30)
    f_btn = load_font("NotoSansSC-Bold.ttf", 28)
    f_sub = load_font("NotoSansSC-Regular.ttf", 24)
    f_ja = load_font("NotoSansSC-Regular.ttf", 35)
    f_zh = load_font("NotoSansSC-Regular.ttf", 29)

    # Left wide navigation rail (340px wide, 68px tall, 30px pure Chinese!)
    nav_items = [
        ("阅读历史", False), ("保存进度", False), ("读取进度", False), ("夏日画册", False),
        ("风铃音盒", False), ("追更更新", False), ("系统设置", True), ("返回主菜单", False),
    ]
    for i, (lbl, active) in enumerate(nav_items):
        ny = 128 + i * 80
        _paste(canvas, nav_hov if active else nav_idle, 46, ny)
        d = ImageDraw.Draw(canvas)
        d.text((84, ny + 16), lbl, font=f_nav, fill=rgba(GOLD_BRIGHT if active else SKY_PALE, 252))
    _paste(canvas, nav_idle, 46, 976)
    ImageDraw.Draw(canvas).text((84, 992), "返回游戏", font=f_nav, fill=rgba(CREAM, 250))

    # Top title (pure Chinese!)
    _paste(canvas, sparkle, 434, 44)
    d = ImageDraw.Draw(canvas)
    d.text((488, 38), "系统设置", font=f_title, fill=rgba(CREAM, 255))

    # 3 Big Top Category Tabs
    for idx, (tlbl, active) in enumerate([("文字与语言", True), ("声音与配音", False), ("画面与更新", False)]):
        tx = 434 + idx * 484
        _paste(canvas, (tab_sel if active else tab_idle).resize((464, 72), Image.Resampling.LANCZOS), tx, 122)
        d = ImageDraw.Draw(canvas)
        bb = d.textbbox((0, 0), tlbl, font=f_top_tab)
        d.text((tx + 232 - (bb[2] - bb[0]) / 2, 138), tlbl, font=f_top_tab, fill=rgba(WHITE if active else SKY_PALE, 255))

    # Spacious Main Glass Panel
    panel_x, panel_y, panel_w, panel_h = 434, 214, 1432, 830
    _paste(canvas, card.resize((panel_w, panel_h), Image.Resampling.LANCZOS), panel_x, panel_y)
    d = ImageDraw.Draw(canvas)

    # Row 1: 双语显示模式
    d.text((panel_x + 44, panel_y + 30), "文字语言显示", font=f_lbl, fill=rgba(GOLD_BRIGHT, 255))
    for i, (mlbl, sel) in enumerate([("日文 + 中译", True), ("纯简体中文", False), ("纯日文", False)]):
        bx = panel_x + 44 + i * 452
        _paste(canvas, (tab_sel if sel else tab_idle).resize((432, 68), Image.Resampling.LANCZOS), bx, panel_y + 78)
        d = ImageDraw.Draw(canvas)
        bb = d.textbbox((0, 0), mlbl, font=f_btn)
        d.text((bx + 216 - (bb[2] - bb[0]) / 2, panel_y + 94), mlbl, font=f_btn, fill=rgba(WHITE if sel else SKY_PALE, 255))

    # Row 2: 字体大小调节（4 档大按钮）
    d.text((panel_x + 44, panel_y + 174), "字体大小调节（当前：偏大 · 115%）", font=f_lbl, fill=rgba(GOLD_BRIGHT, 255))
    for i, (flbl, sel) in enumerate([("偏小", False), ("标准", False), ("偏大", True), ("超大", False)]):
        bx = panel_x + 44 + i * 340
        _paste(canvas, (tab_sel if sel else tab_idle).resize((320, 68), Image.Resampling.LANCZOS), bx, panel_y + 222)
        d = ImageDraw.Draw(canvas)
        bb = d.textbbox((0, 0), flbl, font=f_btn)
        d.text((bx + 160 - (bb[2] - bb[0]) / 2, panel_y + 238), flbl, font=f_btn, fill=rgba(WHITE if sel else SKY_PALE, 255))

    # Row 3: 文字速度 & 自动等待大滑块
    d.text((panel_x + 44, panel_y + 320), "文字显示速度", font=f_lbl, fill=rgba(CREAM, 250))
    _paste(canvas, s_bar, panel_x + 44, panel_y + 368)
    _paste(canvas, s_thumb, panel_x + 44 + 340, panel_y + 366)
    d = ImageDraw.Draw(canvas)
    d.text((panel_x + 716, panel_y + 320), "自动阅读等待时间", font=f_lbl, fill=rgba(CREAM, 250))
    _paste(canvas, s_bar, panel_x + 716, panel_y + 368)
    _paste(canvas, s_thumb, panel_x + 716 + 260, panel_y + 366)

    # Row 4: 实时字号与双语预览框
    d = ImageDraw.Draw(canvas)
    d.text((panel_x + 44, panel_y + 444), "实时效果预览（切换语言或字体大小立即生效）", font=f_lbl, fill=rgba(GOLD_BRIGHT, 255))
    d.rounded_rectangle([panel_x + 44, panel_y + 496, panel_x + panel_w - 44, panel_y + 778], radius=16, fill=rgba((10, 22, 44), 205), outline=rgba(SKY_PALE, 130), width=2)
    d.text((panel_x + 78, panel_y + 518), "浅羽 穗花", font=load_font("NotoSerifSC-Bold.ttf", 32), fill=rgba((255, 179, 198), 255))
    d.text((panel_x + 78, panel_y + 572), "「潮風が坂道を吹き抜けるたび、ガラス風鈴が想いを鳴らしてくれるの。」", font=f_ja, fill=rgba(WHITE, 255))
    d.text((panel_x + 78, panel_y + 634), "「每当海风吹过汐见坡道，檐下的琉璃风铃就会替心愿轻轻作响哦。」", font=f_zh, fill=rgba((204, 228, 252), 245))
    d.text((panel_x + 78, panel_y + 716), "配音说明：全篇采用纯原创日语配音，发声时自动柔和压低背景音乐。", font=f_sub, fill=rgba(SAKURA_BRIGHT, 240))

    canvas.convert("RGB").save(DOCS_DIR / "ui_preferences_preview.png", optimize=True)


# ---------------------------------------------------------------------------
# 8. STRICT ICON QUALITY AUDIT
# ---------------------------------------------------------------------------
def verify_icons():
    reports = []
    ok = True
    icon_files = sorted(ICONS_DIR.glob("*.png"))
    if len(icon_files) < 30:
        ok = False
        reports.append(f"FAIL: Expected >=30 icons, found {len(icon_files)}")
    for p in icon_files:
        im = Image.open(p)
        if im.size != (64, 64) or im.mode != "RGBA":
            ok = False
            reports.append(f"FAIL {p.name}: size={im.size}, mode={im.mode}")
            continue
        bbox = im.split()[3].point(lambda v: 255 if v > 8 else 0).getbbox()
        if not bbox or min(bbox[0], bbox[1], 64 - bbox[2], 64 - bbox[3]) < 6:
            ok = False
            reports.append(f"FAIL {p.name}: safe margin violation bbox={bbox}")
            continue
        px = im.load()
        if any(px[cx, cy][3] > 0 for cx, cy in ((0, 0), (63, 0), (0, 63), (63, 63))):
            ok = False
            reports.append(f"FAIL {p.name}: non-transparent corner")
    if ok:
        reports.append(f"PASS: All {len(icon_files)} icons verified (64x64 RGBA, >=10% safe zone, zero fringe).")
    return ok, reports


def main() -> None:
    ensure_dirs()
    print("[1/7] Building v3 conservatory textbox & dimensional windchime...")
    build_textbox_base()
    build_windchime_pendant()
    build_frameless_name_system_and_accessories()
    print("[2/7] Building creative asymmetric main menu tanzaku bookmarks & title logo...")
    build_creative_main_menu_assets()
    print("[3/7] Building 64x64 handcrafted theme icons (30 PNGs)...")
    build_all_icons()
    print("[4/7] Building zero-capsule ribbons, preferences glass cards & controls...")
    build_choice_ribbons()
    build_hud_ribbons_and_prefs_cards()
    build_menu_nav_slots_sliders_cursor()
    build_gui_button_and_fallback_assets()
    print("[5/7] Building Makoto Shinkai backgrounds & overlays...")
    build_backgrounds_and_overlays()
    print("[6/7] Rendering 3 high-res composite UI previews (dialogue / main menu / preferences)...")
    build_ui_preview_mockup()
    build_main_menu_preview()
    build_preferences_preview()
    print("[7/7] Auditing 64x64 icons against STYLE_BIBLE ui_spec...")
    ok, msgs = verify_icons()
    for m in msgs:
        print("  ", m)
    if not ok:
        raise SystemExit(1)
    print("ALL v3 FLAGSHIP UI ASSETS & 3 PREVIEWS BUILT SUCCESSFULLY!")


if __name__ == "__main__":
    main()
