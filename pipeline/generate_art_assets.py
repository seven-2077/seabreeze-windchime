#!/usr/bin/env python3
"""
ComfyUI Krea2 Art Production Pipeline for 《汐见风铃与盛夏微光》 (Seabreeze Windchime)
Phase G1 — Exclusive RTX 5060 8GB sequential generation (1 job at a time).

Generates all 41 required 2D assets per docs/ENGINE_CONTRACT.md:
  - 14 Backgrounds (1920x1080 RGB PNG) -> game/images/bg/
  - 20 Transparent Heroine Sprites (1024x1536 RGBA PNG, RMBG-2.0 + defringe) -> game/images/sprites/
  - 7 Core Event CGs (1920x1080 RGB PNG) -> game/images/cg/

Supports resume (skips existing valid assets unless --force or --only is given).
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image, ImageFilter

PROJECT_ROOT = Path(r"D:\Work\09-flagship--大型制作项目\seabreeze-windchime--视觉小说")
IMAGES_DIR = PROJECT_ROOT / "game" / "images"
RAW_CACHE_DIR = PROJECT_ROOT / "pipeline" / "raw_cache"
MANIFEST_PATH = PROJECT_ROOT / "pipeline" / "art_generation_manifest.json"

COMFY_URL = "http://127.0.0.1:8188"
COMFY_OUTPUT_DIR = Path(r"D:\Project Software\ComfyUI-aki\ComfyUI-aki-v3.2\ComfyUI\output")

# Locked Krea2 core models
CORE_UNET = "krea2_turbo_nvfp4.safetensors"
CORE_CLIP = "qwen3vl_4b_fp8_scaled.safetensors"
CORE_VAE = "qwen_image_vae.safetensors"
CORE_UPSCALER = "4x-UltraSharp.pth"

# Verified local LoRA presets (exact filenames in ComfyUI/models/loras)
LORA_PRESETS: dict[str, list[tuple[str, float]]] = {
    "bg_day": [
        ("【Krea2】TextFusion-新海诚风标准.safetensors", 0.52),
        ("【Krea2】Aesthetic Quality Modifiers - Masterpiece.safetensors", 0.35),
        ("【Krea2】airy-anime-watercolor-轻盈动漫水彩.safetensors", 0.24),
    ],
    "bg_dusk": [
        ("【Krea2】TextFusion-新海诚风标准.safetensors", 0.50),
        ("【Krea2】sunsetblur-夕暮虚焦.safetensors", 0.28),
        ("【Krea2】Aesthetic Quality Modifiers - Masterpiece.safetensors", 0.35),
    ],
    "bg_night": [
        ("【Krea2】TextFusion-新海诚风标准.safetensors", 0.48),
        ("【Krea2】AURORAL Nostalgia · 极光旧梦.safetensors", 0.25),
        ("【Krea2】Aesthetic Quality Modifiers - Masterpiece.safetensors", 0.35),
    ],
    "bg_rain": [
        ("【Krea2】TextFusion-新海诚风标准.safetensors", 0.52),
        ("【Krea2】airy-anime-watercolor-轻盈动漫水彩.safetensors", 0.26),
        ("【Krea2】Aesthetic Quality Modifiers - Masterpiece.safetensors", 0.35),
    ],
    "sprite_heroine": [
        ("【Krea2】 - BArtstyle-KREA2-V2-1024.safetensors", 0.38),
        ("【Krea2】better-anime-style-更优动漫风.safetensors", 0.32),
        ("【Krea2】sunlit-pastel-anime-暖阳粉彩动漫.safetensors", 0.25),
        ("【Krea2】Aesthetic Quality Modifiers - Masterpiece.safetensors", 0.32),
        ("【Krea2】TextFusion-新海诚风标准.safetensors", 0.15),
    ],
    "cg_day": [
        ("【Krea2】TextFusion-新海诚风标准.safetensors", 0.46),
        ("【Krea2】better-anime-style-更优动漫风.safetensors", 0.28),
        ("【Krea2】sunlit-pastel-anime-暖阳粉彩动漫.safetensors", 0.22),
        ("【Krea2】Aesthetic Quality Modifiers - Masterpiece.safetensors", 0.35),
    ],
    "cg_dusk": [
        ("【Krea2】TextFusion-新海诚风标准.safetensors", 0.46),
        ("【Krea2】sunsetblur-夕暮虚焦.safetensors", 0.26),
        ("【Krea2】better-anime-style-更优动漫风.safetensors", 0.28),
        ("【Krea2】Aesthetic Quality Modifiers - Masterpiece.safetensors", 0.35),
    ],
    "cg_night": [
        ("【Krea2】TextFusion-新海诚风标准.safetensors", 0.46),
        ("【Krea2】AURORAL Nostalgia · 极光旧梦.safetensors", 0.25),
        ("【Krea2】better-anime-style-更优动漫风.safetensors", 0.28),
        ("【Krea2】Aesthetic Quality Modifiers - Masterpiece.safetensors", 0.35),
    ],
}

# =============================================================================
# 1. 14 BACKGROUNDS (1920x1080 RGB)
# =============================================================================
BG_STYLE_SUFFIX = (
    "masterpiece Makoto Shinkai anime movie background art, ultra-clear translucent summer lighting, "
    "crisp architectural linework, luminous sky and volumetric light rays, soft prismatic bokeh, "
    "clean fresh color palette, high-resolution visual novel background, "
    "no humans, no people, empty scenery, no text, no watermark, no plastic glossy 3D look, no muddy dark shadows"
)

BACKGROUNDS: list[dict[str, Any]] = [
    {
        "id": "bg_title_seabreeze",
        "path": IMAGES_DIR / "bg" / "bg_title_seabreeze.png",
        "preset": "bg_day",
        "seed": 50010815,
        "prompt": (
            "breathtaking Japanese coastal cape overlooking a sparkling cerulean summer ocean, "
            "an antique sunlit glass conservatory greenhouse perched on a grassy hill with dozens of translucent "
            "blue and gold glass windchimes hanging under its eaves catching rainbow prism sunlight, "
            "a mint-white single-car retro seaside tram gliding along the coastal slope road below, "
            "towering luminous white summer cumulonimbus clouds in a vivid azure sky, drifting light motes and lens flare, "
            "iconic key visual wide composition, " + BG_STYLE_SUFFIX
        ),
    },
    {
        "id": "bg_slope_day",
        "path": IMAGES_DIR / "bg" / "bg_slope_day.png",
        "preset": "bg_day",
        "seed": 50020815,
        "prompt": (
            "scenic steep Japanese seaside town slope road descending straight toward a glittering turquoise summer ocean, "
            "a charming mint-green and cream-white single-car coastal tram passing a classic yellow-and-black railway crossing "
            "near the bottom of the hill, utility poles and summer hydrangeas lining the sidewalk, "
            "towering bright white cumulonimbus clouds against a crystal blue sky, crisp afternoon sunbeams, " + BG_STYLE_SUFFIX
        ),
    },
    {
        "id": "bg_slope_dusk",
        "path": IMAGES_DIR / "bg" / "bg_slope_dusk.png",
        "preset": "bg_dusk",
        "seed": 50030815,
        "prompt": (
            "scenic steep Japanese seaside town slope road descending toward a shimmering ocean at golden-pink sunset, "
            "warm tangerine apricot and rose-pink twilight clouds reflected on the sea surface, "
            "a mint-white coastal railway crossing glowing with warm amber sunset rays, long gentle shadows on the asphalt, "
            "nostalgic romantic summer dusk atmosphere, " + BG_STYLE_SUFFIX
        ),
    },
    {
        "id": "bg_conservatory_day",
        "path": IMAGES_DIR / "bg" / "bg_conservatory_day.png",
        "preset": "bg_day",
        "seed": 50040815,
        "prompt": (
            "interior of a charming old European-Japanese vintage glass conservatory workshop overlooking the summer sea, "
            "hundreds of delicate handcrafted aqua, sky-blue, amber, and clear glass windchimes hanging from white iron arches, "
            "brilliant summer sunlight pouring through tall glass panes casting colorful rainbow prism light spots across "
            "a tidy wooden workbench with glassblowing tools, potted herbs and blooming white flowers, airy luminous atmosphere, "
            + BG_STYLE_SUFFIX
        ),
    },
    {
        "id": "bg_conservatory_dusk",
        "path": IMAGES_DIR / "bg" / "bg_conservatory_dusk.png",
        "preset": "bg_dusk",
        "seed": 50050815,
        "prompt": (
            "interior of an antique seaside glass conservatory windchime workshop at golden-blue sunset hour, "
            "dramatic warm golden Tyndall sunbeams slicing diagonally through tall arched glass windows, "
            "dozens of suspended aqua and amber glass windchimes glowing with warm amber and cerulean twilight reflections, "
            "wooden craft table, shimmering floating dust motes, deep azure sea visible outside the glass, " + BG_STYLE_SUFFIX
        ),
    },
    {
        "id": "bg_conservatory_night",
        "path": IMAGES_DIR / "bg" / "bg_conservatory_night.png",
        "preset": "bg_night",
        "seed": 50060815,
        "prompt": (
            "interior of a seaside glass conservatory during a magical summer night glass windchime exhibition, "
            "hundreds of translucent sky-blue and crystal glass windchimes illuminated by warm fairy string lights and soft lanterns, "
            "ethereal blue-gold bioluminescent starlight reflections glowing through the glass dome, "
            "deep indigo starry night sky and moonlight over the ocean visible through the glass ceiling, dreamy enchanting glow, "
            + BG_STYLE_SUFFIX
        ),
    },
    {
        "id": "bg_classroom_day",
        "path": IMAGES_DIR / "bg" / "bg_classroom_day.png",
        "preset": "bg_day",
        "seed": 50070815,
        "prompt": (
            "bright sunlit Japanese coastal high school classroom in summer, neat rows of wooden desks and chairs, "
            "tall open windows on the left with sheer white curtains billowing softly in the ocean breeze, "
            "a vivid blue summer sky with towering white clouds and a glimpse of sparkling blue sea outside the windows, "
            "warm clean sunlight across the polished wooden floor, chalkboard in front, fresh transparent anime lighting, "
            + BG_STYLE_SUFFIX
        ),
    },
    {
        "id": "bg_rooftop_day",
        "path": IMAGES_DIR / "bg" / "bg_rooftop_day.png",
        "preset": "bg_day",
        "seed": 50080815,
        "prompt": (
            "Japanese coastal high school rooftop terrace on a dazzling clear summer day, "
            "silver chain-link safety fence along the edge looking out over a vast glittering cerulean ocean and seaside town roofs, "
            "enormous radiant white cumulonimbus clouds filling a deep azure sky, warm bright sunlit concrete floor, "
            "a shaded wooden bench and rooftop access door on one side, crisp refreshing sea-breeze atmosphere, " + BG_STYLE_SUFFIX
        ),
    },
    {
        "id": "bg_shopping_street_day",
        "path": IMAGES_DIR / "bg" / "bg_shopping_street_day.png",
        "preset": "bg_day",
        "seed": 50090815,
        "prompt": (
            "charming nostalgic Japanese seaside town shopping street on a bright summer afternoon, "
            "retro pastel striped shop awnings, a cozy traditional shaved-ice kakigori and glass ramune soda stall with "
            "blue glass bottles sparkling in ice buckets, fluttering summer windchimes under wooden eaves, "
            "warm sunlit stone-paved lane leading toward blue sky and bright clouds, clean lively coastal atmosphere, "
            + BG_STYLE_SUFFIX
        ),
    },
    {
        "id": "bg_flower_terrace_day",
        "path": IMAGES_DIR / "bg" / "bg_flower_terrace_day.png",
        "preset": "bg_day",
        "seed": 50100815,
        "prompt": (
            "picturesque terraced coastal wildflower garden on a sunny hillside overlooking a serene sapphire bay, "
            "rustic light-wood garden steps winding through abundant blooming pale-pink cosmos, white daisies, "
            "soft sakura-tinted summer blossoms and baby's-breath flowers, a cute wooden garden bench and white picket fence, "
            "gentle drifting petals in clear golden-white morning sunlight, pure bright first-love summer mood, " + BG_STYLE_SUFFIX
        ),
    },
    {
        "id": "bg_station_rain",
        "path": IMAGES_DIR / "bg" / "bg_station_rain.png",
        "preset": "bg_rain",
        "seed": 50110815,
        "prompt": (
            "small rustic wooden coastal train station platform right as a summer rain shower clears into sunshine, "
            "wet gleaming wooden shelter roof and glistening damp steel railway tracks reflecting the bright sky, "
            "sparkling raindrops dripping from the eaves, a delicate pastel rainbow arcing through parted silver-blue rain clouds "
            "over the calm ocean beyond the single-track platform, crisp poetic Makoto Shinkai rain-after-sunlight glow, "
            + BG_STYLE_SUFFIX
        ),
    },
    {
        "id": "bg_festival_night",
        "path": IMAGES_DIR / "bg" / "bg_festival_night.png",
        "preset": "bg_night",
        "seed": 50120815,
        "prompt": (
            "Japanese seaside seawall promenade during a magical summer fireworks festival at night, "
            "rows of cozy festival food stalls draped with warm glowing orange-red paper lanterns along the harbor walkway, "
            "magnificent colorful golden, peach-pink, and aqua fireworks bursting high across the starry indigo night sky "
            "and shimmering brightly over the dark blue bay water, sparkling festive bokeh, " + BG_STYLE_SUFFIX
        ),
    },
    {
        "id": "bg_lighthouse_dusk",
        "path": IMAGES_DIR / "bg" / "bg_lighthouse_dusk.png",
        "preset": "bg_dusk",
        "seed": 50130815,
        "prompt": (
            "slender white seaside lighthouse standing at the tip of a calm coastal breakwater pier at magical twilight, "
            "luminous lavender-violet, rose-pink, and soft apricot sunset horizon fading smoothly into deep twilight blue "
            "with the first twinkling evening stars emerging overhead, gentle warm lantern beam glowing softly from the lighthouse, "
            "calm sea reflecting pastel dusk colors, serene romantic mood, " + BG_STYLE_SUFFIX
        ),
    },
    {
        "id": "bg_tram_interior",
        "path": IMAGES_DIR / "bg" / "bg_tram_interior.png",
        "preset": "bg_dusk",
        "seed": 50140815,
        "prompt": (
            "interior of a charming retro Japanese single-car coastal tram during late golden afternoon, "
            "warm polished honey-wood paneling, vintage mint-green plush seats, hanging white hand straps, "
            "expansive panoramic side windows framing a breathtaking sunlit blue-gold summer ocean and coastal horizon, "
            "long slanting golden sunbeams streaming across the wooden floor with floating luminous dust particles, "
            + BG_STYLE_SUFFIX
        ),
    },
    # --- Batch 2 (+6 Backgrounds -> 20 total) ---
    {
        "id": "bg_cafe_day",
        "path": IMAGES_DIR / "bg" / "bg_cafe_day.png",
        "preset": "bg_day",
        "seed": 50150815,
        "prompt": (
            "bright airy interior of a seaside dessert cafe named White Sail Cafe overlooking a dazzling summer ocean, "
            "tall floor-to-ceiling panoramic glass windows framing turquoise waves and bright white clouds, "
            "warm light-wood tables with white lace coasters, a chilled glass cup of creamy strawberry panna cotta dessert "
            "and sparkling glass of iced lemon water catching sparkling summer sunlight, hanging small blue glass windchime by the window, "
            + BG_STYLE_SUFFIX
        ),
    },
    {
        "id": "bg_cafe_dusk",
        "path": IMAGES_DIR / "bg" / "bg_cafe_dusk.png",
        "preset": "bg_dusk",
        "seed": 50160815,
        "prompt": (
            "cozy seaside dessert cafe interior during warm tangerine-orange golden sunset hour, "
            "low slanting sunset sunbeams pouring through tall ocean-view windows casting glowing prismatic light reflections "
            "through clear water glasses across honey-colored wooden tables, soft golden-rose sky and shimmering sea outside, "
            "warm nostalgic romantic summer twilight atmosphere, " + BG_STYLE_SUFFIX
        ),
    },
    {
        "id": "bg_beach_day",
        "path": IMAGES_DIR / "bg" / "bg_beach_day.png",
        "preset": "bg_day",
        "seed": 50170815,
        "prompt": (
            "pristine Japanese coastal white sand beach with crystal-clear pale aqua shallow waves gently lapping the shore, "
            "brilliant summer sunlight sparkling like diamonds on the turquoise ocean water, "
            "vast deep azure sky filled with towering luminous white cumulonimbus clouds, distant green seaside headland and tiny white lighthouse, "
            "fresh transparent summer breeze mood, " + BG_STYLE_SUFFIX
        ),
    },
    {
        "id": "bg_beach_night",
        "path": IMAGES_DIR / "bg" / "bg_beach_night.png",
        "preset": "bg_night",
        "seed": 50180815,
        "prompt": (
            "serene Japanese seaside bay beach under a crystal-clear starry summer Milky Way night sky, "
            "shimmering silver moonlight ripples and star reflections dancing across gentle dark-sapphire ocean waves, "
            "soft pale sand curving along the bay toward a distant slender white lighthouse emitting a warm gentle beam of light, "
            "ethereal peaceful nocturnal summer atmosphere, " + BG_STYLE_SUFFIX
        ),
    },
    {
        "id": "bg_corridor_dusk",
        "path": IMAGES_DIR / "bg" / "bg_corridor_dusk.png",
        "preset": "bg_dusk",
        "seed": 50190815,
        "prompt": (
            "long sunlit hallway corridor of a Japanese coastal high school at after-school sunset, "
            "tall open seaside windows lining the left side with sheer white curtains billowing gracefully in the warm sea breeze, "
            "dramatic long golden-tangerine slanting sunlight beams and window-frame shadows stretching across the gleaming wooden floor, "
            "glittering sunset ocean and apricot-pink clouds visible outside, nostalgic anime youth atmosphere, " + BG_STYLE_SUFFIX
        ),
    },
    {
        "id": "bg_workshop_night",
        "path": IMAGES_DIR / "bg" / "bg_workshop_night.png",
        "preset": "bg_night",
        "seed": 50200815,
        "prompt": (
            "cozy wooden craft study desk by an open seaside bedroom window on a quiet summer night, "
            "a warm golden-amber vintage desk lamp illuminating delicate glass kintsugi repair tools, fine sanding stones, "
            "a half-repaired translucent sky-blue glass windchime with golden seam, and a retro silver-and-black film camera, "
            "sheer curtains swaying gently in the cool summer night breeze with a starry indigo sky and distant sea horizon outside the window, "
            + BG_STYLE_SUFFIX
        ),
    },
]

# =============================================================================
# 2. 20 HEROINE TRANSPARENT SPRITES (1024x1536 RGBA)
# =============================================================================
SPRITE_PREFIX = (
    "masterpiece high-resolution Japanese visual novel character sprite, Yuzusoft clean translucent cel-shaded anime art, "
    "delicate crisp lineart, clear luminous anime eyes, soft natural sunlit shading, no plastic glossy shine, "
    "solo, single anime teenage girl, upper body to thighs portrait, standing straight facing viewer, "
    "relaxed natural standing posture with arms gracefully by her sides, centered composition with generous empty margin above head and on both sides, "
    "clean flat solid medium light gray background, uniform studio background, no drop shadow, no cast shadow, no frame, no border, no text, no watermark"
)

HEROINE_BASES: dict[str, dict[str, Any]] = {
    "hina": {
        "seed": 41010815,
        "appearance": (
            "17-year-old lively cheerful Japanese high school girl with honey caramel brown shoulder-length medium-short hair, "
            "cute small braided strands by both ears, a tiny playful ahoge on top of her head, "
            "wearing an orange braided hair ribbon and a cute mini sunflower fabric hair clip on the right side of her head, "
            "bright clear translucent warm amber-orange anime eyes, healthy fair skin, "
            "wearing a crisp white short-sleeve Japanese summer sailor uniform with sky-blue double-striped sailor collar, "
            "a slightly loosely tied sky-blue ribbon bow at the collar, pleated navy school skirt, "
            "and a slim cream canvas crossbody bag strap across her shoulder with a tiny translucent lemon-yellow glass marble charm hanging at her hip"
        ),
    },
    "shiori": {
        "seed": 42021118,
        "appearance": (
            "17-year-old graceful ethereal Japanese high school girl with long straight waist-length silver-white hair "
            "gently fading to soft pale sea-blue at the tips, delicate side-parted bangs, "
            "wearing a translucent sky-blue glass windchime hairpin on her left temple and a matching tiny single crystal glass windchime earring on her left ear, "
            "clear crystalline pale ice-blue anime eyes, fair porcelain skin, "
            "wearing a neat white and sky-blue Japanese summer sailor uniform with a lightweight sheer cream-white linen shawl draped softly over her shoulders, "
            "a small multifaceted transparent crystal glass prism pendant on a thin silver chain at her collarbone, and a pleated navy school skirt"
        ),
    },
    "honoka": {
        "seed": 43030819,
        "appearance": (
            "16-year-old pure gentle sweet Japanese high school girl with soft fluffy light sakura-milk-tea brown shoulder-length wavy hair "
            "curving softly inward at the ends, light wispy airy bangs, "
            "wearing two matching small pearl and pale pink cherry-blossom sakura hair clips pinned symmetrically on both sides of her bangs, "
            "soft clear watery peach-brown pink-tinted anime eyes, delicate fair skin with pure first-love transparency, "
            "wearing a white and sky-blue Japanese summer sailor uniform featuring a signature delicate white lace ribbon bow tie at the collar, "
            "a pleated navy school skirt, and a tiny translucent pressed-flower glass bookmark pendant with a miniature pink sakura flower suspended gently at her chest"
        ),
    },
    "rion": {
        "seed": 44040906,
        "appearance": (
            "17-year-old spirited refined tsundere Japanese high school girl with sleek midnight navy-blue-black long hair "
            "with subtle cool silver sheen styled into lively asymmetrical high side twintails, neat straight bangs, "
            "wearing two crisp silver-blue metallic star-shaped hairpins neatly clipped on the left side of her bangs, "
            "bright clear starlight violet-blue anime eyes with slightly spirited upturned outer corners, fair skin, "
            "wearing an immaculately neat white and dark-navy Japanese summer sailor uniform with crisp double-striped navy collar, "
            "tidy navy ribbon bow, pleated navy school skirt, and a blue-white-silver woven ocean-wave friendship bracelet visible on her right wrist"
        ),
    },
}

EXPRESSIONS: dict[str, dict[str, str]] = {
    "hina": {
        "neutral": "gentle natural calm expression, soft relaxed closed-mouth smile, bright attentive eyes looking at viewer",
        "smile": "warm sunny cheerful smile, bright sparkling amber eyes, radiant friendly expression",
        "happy": "joyful beaming open-mouth laugh, happy curved crescent smiling eyes, energetic glowing smile",
        "blush": "shy rosy blushing cheeks, bashful flustered little smile, slightly shy wavering eyes, adorable embarrassed look",
        "surprised": "cute startled surprised expression, wide open sparkling amber eyes, small cute O-shaped mouth, raised eyebrows",
        "sad": "tender bittersweet melancholic expression, gently drooping eyebrows, glistening wistful amber eyes looking softly vulnerable, small fragile pursed lips",
    },
    "shiori": {
        "neutral": "serene calm poised expression, quiet gentle gaze looking softly at viewer, composed relaxed lips",
        "smile": "soft delicate gentle smile, warm translucent eyes full of quiet kindness, subtle peaceful glow",
        "happy": "radiant genuinely happy gentle open smile, softly curved shimmering pale blue eyes, heartwarming joyful expression",
        "blush": "delicate soft pink blush across cheeks and ear tips, shy bashful expression, slightly averted gentle eyes, timidly pursed lips",
        "surprised": "cute mild surprised expression, widened clear pale blue eyes, tiny parted lips, slightly raised eyebrows",
        "sad": "quietly lonely fragile melancholic expression, softly lowered gaze with glistening pale blue eyes, delicate worried eyebrows, tender poignant expression",
    },
    "honoka": {
        "neutral": "soft polite gentle expression, calm innocent closed-mouth smile, clear sincere eyes looking at viewer",
        "smile": "sweet first-love gentle smile with subtle cute cheek dimples, warm sparkling peach-brown eyes, healing tender expression",
        "happy": "bright beaming innocent joyful smile with cute dimples, happy softly curved eyes, pure radiant delight",
        "blush": "soft peach-pink blushing cheeks, deeply shy heart-fluttering bashful smile, slightly glistening tender eyes",
        "surprised": "adorable flustered surprised expression, wide clear eyes, tiny cute parted mouth, gentle surprised eyebrows",
        "sad": "gentle tear-rimmed wistful expression, softly worried drooping eyebrows, moist tender peach-brown eyes looking endearing and fragile, soft quiet pout",
    },
    "rion": {
        "neutral": "composed slightly proud poised expression, neat confident gaze looking at viewer, calm closed lips",
        "smile": "soft genuine gentle smile with melted tsundere warmth, bright clear violet-blue eyes, subtly affectionate expression",
        "happy": "bright cheerful joyful smile, sparkling delighted violet-blue eyes, open warm happy expression",
        "blush": "vivid rosy blushing cheeks, classic flustered tsundere embarrassed expression, slightly pouting shy lips, glancing slightly sideways",
        "surprised": "cute startled flustered surprised expression, wide sparkling violet-blue eyes, tiny open mouth, raised brows",
        "sad": "vulnerable softly downcast expression, slightly knitted worried eyebrows, glistening violet-blue eyes hiding quiet sadness, gentle hesitant lips",
    },
}

SPRITES: list[dict[str, Any]] = []
for char_id in ("hina", "shiori", "honoka", "rion"):
    base = HEROINE_BASES[char_id]
    for expr in ("neutral", "smile", "happy", "blush", "surprised", "sad"):
        SPRITES.append(
            {
                "id": f"{char_id}_{expr}",
                "char_id": char_id,
                "expr": expr,
                "path": IMAGES_DIR / "sprites" / f"{char_id}_{expr}.png",
                "preset": "sprite_heroine",
                "seed": base["seed"],
                "prompt": f"{SPRITE_PREFIX}, {base['appearance']}, {EXPRESSIONS[char_id][expr]}",
            }
        )

# =============================================================================
# 3. 7 CORE EVENT CGs (1920x1080 RGB)
# =============================================================================
CG_STYLE_SUFFIX = (
    "masterpiece Makoto Shinkai anime movie keyframe CG × Yuzusoft visual novel event CG illustration, "
    "cinematic 16:9 widescreen framing, ultra-transparent luminous lighting, delicate anime faces and crisp lineart, "
    "emotional romantic summer atmosphere, rich light particles and soft depth of field, "
    "no text, no subtitles, no UI, no watermark, no plastic 3D shine, no dark muddy shadows"
)

CGS: list[dict[str, Any]] = [
    {
        "id": "cg_common_opening",
        "path": IMAGES_DIR / "cg" / "cg_common_opening.png",
        "preset": "cg_dusk",
        "seed": 60010815,
        "prompt": (
            "breathtaking cinematic anime event CG inside a sunlit antique seaside glass conservatory at golden sunset, "
            "a graceful 17-year-old girl with long straight silver-white hair fading to pale sea-blue, wearing a translucent aqua glass windchime hairpin, "
            "white linen shawl over a summer sailor uniform, and crystal prism pendant stands beside a gentle 17-year-old boy with neat warm dark-brown short hair "
            "in a white summer school shirt, both gazing upward in quiet awe at an antique sky-blue glass windchime hanging from the glass dome "
            "that mysteriously chimes and glows with swirling golden-aqua prismatic light motes and rainbow sunbeams without any wind, "
            + CG_STYLE_SUFFIX
        ),
    },
    {
        "id": "cg_common_festival",
        "path": IMAGES_DIR / "cg" / "cg_common_festival.png",
        "preset": "cg_night",
        "seed": 60020815,
        "prompt": (
            "magical summer fireworks festival anime event CG on a Japanese seaside harbor seawall at night, "
            "four teenage anime girls standing together by the stone railing turning back with radiant happy smiles in colorful summer yukata: "
            "a honey-caramel short-haired girl with a mini sunflower hair clip in a sunny yellow yukata, "
            "a long silver-white sea-blue haired girl with a glass windchime hairpin in a pale indigo water-pattern yukata, "
            "a soft sakura-brown wavy-haired girl with pearl sakura clips in a white-peach pink yukata, "
            "and a midnight-navy twintail girl with two silver star hairpins in a starry navy yukata; "
            "enormous shimmering golden, peach, and aqua fireworks blooming across the starry night sky over the sparkling sea, warm orange festival lantern glow, "
            + CG_STYLE_SUFFIX
        ),
    },
    {
        "id": "cg_hina_confession",
        "path": IMAGES_DIR / "cg" / "cg_hina_confession.png",
        "preset": "cg_dusk",
        "seed": 60030815,
        "prompt": (
            "heartfelt romantic anime confession event CG on a scenic Japanese seaside slope overlooking a glittering golden sunset ocean, "
            "close-medium romantic shot of a 17-year-old girl with honey-caramel shoulder-length hair, small side braids, orange hair ribbon, "
            "and a mini sunflower hair clip on her right temple, bright amber eyes sparkling with happy tears and rosy blushing cheeks, "
            "wearing a white and sky-blue summer sailor uniform, holding a radiant bouquet of bright summer sunflowers in one arm "
            "while her other hand is warmly clasped with a teenage boy's hand in golden-pink sunset backlight, wind sweeping hair and sunlit petals, "
            + CG_STYLE_SUFFIX
        ),
    },
    {
        "id": "cg_shiori_resonance",
        "path": IMAGES_DIR / "cg" / "cg_shiori_resonance.png",
        "preset": "cg_night",
        "seed": 60040815,
        "prompt": (
            "breathtaking magical anime miracle event CG inside a glass conservatory under a vast starry summer night sky, "
            "hundreds of translucent sky-blue and crystal glass windchimes suspended throughout the arched glass dome resonating together "
            "in luminous streams of aurora aqua-blue and warm gold starlight sparkles, "
            "at the center a 17-year-old ethereal girl with flowing long silver-white hair fading to pale sea-blue, "
            "wearing an aqua glass windchime hairpin, crystal prism pendant, and flowing white-and-sky-blue summer dress with a white linen shawl, "
            "smiling softly with shimmering emotional tears as she gently reaches her hand out toward the viewer surrounded by glowing windchime light motes, "
            + CG_STYLE_SUFFIX
        ),
    },
    {
        "id": "cg_honoka_flowers",
        "path": IMAGES_DIR / "cg" / "cg_honoka_flowers.png",
        "preset": "cg_dusk",
        "seed": 60050815,
        "prompt": (
            "pure first-love romantic anime confession event CG in a blooming coastal terraced wildflower garden overlooking a pastel sunset bay, "
            "a 16-year-old gentle sweet anime girl with fluffy sakura-milk-tea brown shoulder-length wavy hair, twin pearl-and-sakura hair clips, "
            "warm peach-brown eyes, soft blushing cheeks and tender dimpled smile, wearing a white and sky-blue summer sailor uniform with a white lace ribbon bow tie, "
            "shyly extending both hands forward to gift a translucent pressed-flower glass bookmark enclosing a delicate pink cherry blossom and blue flowers, "
            "soft white-peach flower petals drifting through dreamy golden-pink sunset bokeh, " + CG_STYLE_SUFFIX
        ),
    },
    {
        "id": "cg_rion_starlight",
        "path": IMAGES_DIR / "cg" / "cg_rion_starlight.png",
        "preset": "cg_night",
        "seed": 60060815,
        "prompt": (
            "tender romantic anime embrace event CG beside a tall white coastal lighthouse on a calm seaside breakwater under a glittering indigo starry twilight sky, "
            "a 17-year-old petite anime girl with sleek midnight navy-blue-black side twintails, two silver-blue star-shaped hairpins on her left bangs, "
            "and a blue-white woven wave bracelet on her wrist, her cheeks vividly blushing and clear violet-blue eyes glistening softly with relieved happiness, "
            "dropping her proud guard as she leans warmly into a gentle embrace with a neat dark-brown-haired teenage boy in a summer shirt, "
            "soft lavender dusk horizon, shimmering stars reflected on the quiet sea, " + CG_STYLE_SUFFIX
        ),
    },
    {
        "id": "cg_true_epilogue",
        "path": IMAGES_DIR / "cg" / "cg_true_epilogue.png",
        "preset": "cg_day",
        "seed": 60070815,
        "prompt": (
            "radiant theatrical finale anime event CG on the sunlit veranda of a restored antique seaside glass conservatory overlooking a brilliant cerulean summer sea "
            "and towering white cumulonimbus clouds, dozens of colorful crystal glass windchimes twinkling above, "
            "four happy teenage anime heroines standing together in summer dresses and sailor uniforms turning toward the viewer with joyful welcoming smiles: "
            "honey-caramel short-haired girl with a mini sunflower clip, long silver-white sea-blue haired girl with a glass windchime hairpin and white shawl, "
            "sakura-brown wavy-haired girl with pearl sakura clips and white lace ribbon, and midnight-navy twintail girl with silver star hairpins, "
            "plus a fluffy white cat with ice-blue eyes and a tiny blue glass charm sitting on the sunlit wooden railing, rainbow prism flares and drifting summer light, "
            + CG_STYLE_SUFFIX
        ),
    },
    # --- Batch 2 (+6 Core Event CGs -> 13 total) ---
    {
        "id": "cg_common_tram",
        "path": IMAGES_DIR / "cg" / "cg_common_tram.png",
        "preset": "cg_day",
        "seed": 60080815,
        "prompt": (
            "heartwarming summer seaside trip anime event CG inside a sunlit retro single-car coastal tram with polished wood trim and mint seats, "
            "brilliant summer sunlight pouring through wide panoramic windows framing a sparkling cerulean ocean and white clouds, "
            "four cheerful teenage anime girls laughing and gazing out at the sea together in summer outfits and sailor uniforms: "
            "honey-caramel short-haired girl with a mini sunflower clip pointing excitedly toward the ocean, "
            "long silver-white sea-blue haired girl with a glass windchime hairpin and white shawl smiling gently beside her, "
            "fluffy sakura-brown wavy-haired girl with pearl sakura clips and white lace ribbon holding a small basket, "
            "and midnight-navy twintail girl with two silver star hairpins leaning near the window with a bright happy grin, "
            "floating sunlit dust motes, joyful youth friendship atmosphere, " + CG_STYLE_SUFFIX
        ),
    },
    {
        "id": "cg_common_rain",
        "path": IMAGES_DIR / "cg" / "cg_common_rain.png",
        "preset": "cg_night",
        "seed": 60090815,
        "prompt": (
            "touching healing anime event CG inside an antique seaside glass conservatory dome during a dramatic summer rainstorm night, "
            "heavy rain streaks glistening across the dark-blue arched glass roof outside while warm amber lantern light glows warmly inside, "
            "four teenage anime girls (honey-caramel short hair with sunflower clip, silver-white sea-blue long hair with white shawl, "
            "sakura-brown wavy hair with pearl sakura clips, midnight-navy twintails with silver star pins) gathered together around a wooden workbench "
            "carefully shielding and cradling glowing sky-blue crystal glass windchimes together in warm golden candlelight and gentle aqua prism glow, "
            "cozy emotional solidarity against the summer storm, " + CG_STYLE_SUFFIX
        ),
    },
    {
        "id": "cg_hina_sunflower",
        "path": IMAGES_DIR / "cg" / "cg_hina_sunflower.png",
        "preset": "cg_day",
        "seed": 60100815,
        "prompt": (
            "dazzling sunlit summer anime event CG on a scenic Japanese coastal slope road overlooking a vivid turquoise sea and towering white cumulonimbus clouds, "
            "medium close-up of a vibrant 17-year-old girl with honey-caramel shoulder-length hair, small side braids, orange braided hair ribbon, "
            "and a bright mini sunflower hair clip sparkling in direct golden sunlight, clear amber eyes squinting into a radiant cheerful smile as she turns back over her shoulder, "
            "wearing a crisp white-and-sky-blue summer sailor uniform, joyfully holding up a frosty blue glass bottle of Japanese ramune marble soda catching dazzling lens flare, "
            "refreshing sea-breeze hair motion, " + CG_STYLE_SUFFIX
        ),
    },
    {
        "id": "cg_shiori_repair",
        "path": IMAGES_DIR / "cg" / "cg_shiori_repair.png",
        "preset": "cg_dusk",
        "seed": 60110815,
        "prompt": (
            "intimate poetic anime event CG at a sunlit wooden craft workbench inside an antique seaside glass conservatory at golden sunset, "
            "warm amber-gold sunbeams streaming through glass panes casting sparkling aqua prism light spots, "
            "a delicate 17-year-old girl with long straight silver-white hair fading to pale sea-blue, wearing a translucent sky-blue glass windchime hairpin, "
            "crystal prism pendant, and white linen shawl over her summer sailor uniform leans close beside a gentle dark-brown-haired teenage boy, "
            "both gazing intently and fondly at an exquisite antique blue glass windchime being repaired with gleaming golden kintsugi lines resting between their hands, "
            "quiet heart-fluttering closeness, " + CG_STYLE_SUFFIX
        ),
    },
    {
        "id": "cg_honoka_dessert",
        "path": IMAGES_DIR / "cg" / "cg_honoka_dessert.png",
        "preset": "cg_day",
        "seed": 60120815,
        "prompt": (
            "sweet pure first-love anime event CG seated across a sunlit wooden table by the ocean-view window of a bright seaside cafe, "
            "glittering blue summer sea and soft white clouds outside the window, "
            "a 16-year-old gentle sweet anime girl with fluffy sakura-milk-tea brown wavy shoulder-length hair, twin pearl and pink sakura hair clips, "
            "watery peach-brown eyes, soft rosy blush and tender cute dimpled smile, wearing a white-and-sky-blue summer sailor uniform with a white lace ribbon bow tie, "
            "shyly offering a chilled glass dessert cup of creamy white-peach strawberry panna cotta alongside a delicate translucent pressed-flower cherry blossom glass bookmark across the table, "
            "soft luminous pastel bokeh, " + CG_STYLE_SUFFIX
        ),
    },
    {
        "id": "cg_rion_flute",
        "path": IMAGES_DIR / "cg" / "cg_rion_flute.png",
        "preset": "cg_dusk",
        "seed": 60130815,
        "prompt": (
            "breathtaking cinematic anime event CG on a coastal high school rooftop terrace at glowing rose-apricot and lavender sunset overlooking the sparkling sea, "
            "a graceful 17-year-old girl with sleek midnight navy-blue-black asymmetrical side twintails, two silver-blue metallic star hairpins on her left bangs, "
            "and a blue-white woven wave bracelet on her wrist, wearing a neat white-and-navy summer sailor uniform, "
            "standing beside the rooftop chain-link fence playing a gleaming silver concert flute with serene expressive violet-blue eyes gently half-closed, "
            "her dark twintails and collar ribbon fluttering beautifully in the golden evening sea breeze, glowing sunset particles, " + CG_STYLE_SUFFIX
        ),
    },
]


# =============================================================================
# COMFYUI API CLIENT
# =============================================================================
def post_json(endpoint: str, payload: dict[str, Any]) -> dict[str, Any]:
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        f"{COMFY_URL}{endpoint}",
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def get_json(endpoint: str) -> dict[str, Any]:
    with urllib.request.urlopen(f"{COMFY_URL}{endpoint}", timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def wait_for_comfy(timeout_sec: int = 120) -> dict[str, Any]:
    t0 = time.time()
    while time.time() - t0 < timeout_sec:
        try:
            return get_json("/system_stats")
        except Exception:
            time.sleep(2.0)
    raise TimeoutError(f"ComfyUI at {COMFY_URL} did not become ready within {timeout_sec}s")


def wait_for_prompt(prompt_id: str, timeout_sec: int = 360) -> dict[str, Any]:
    t0 = time.time()
    while time.time() - t0 < timeout_sec:
        hist = get_json(f"/history/{prompt_id}")
        if prompt_id in hist:
            rec = hist[prompt_id]
            status = rec.get("status", {})
            if status.get("status_str") == "error":
                raise RuntimeError(f"ComfyUI execution error: {json.dumps(status, ensure_ascii=False)}")
            if rec.get("outputs"):
                return rec
        time.sleep(1.2)
    raise TimeoutError(f"Prompt {prompt_id} timed out after {timeout_sec}s")


def build_workflow(
    prompt_text: str,
    width: int,
    height: int,
    seed: int,
    loras: list[tuple[str, float]],
    filename_prefix: str,
    steps: int = 8,
    cfg: float = 1.0,
    sampler: str = "euler",
    scheduler: str = "simple",
    upscale: bool = True,
    rmbg: bool = False,
) -> dict[str, Any]:
    g: dict[str, Any] = {
        "1": {
            "class_type": "UNETLoader",
            "inputs": {"unet_name": CORE_UNET, "weight_dtype": "default"},
        },
        "2": {
            "class_type": "CLIPLoader",
            "inputs": {"clip_name": CORE_CLIP, "type": "krea2", "device": "default"},
        },
        "3": {
            "class_type": "VAELoader",
            "inputs": {"vae_name": CORE_VAE},
        },
    }

    model_ref = ["1", 0]
    nid = 10
    for lora_name, strength in loras:
        if strength == 0:
            continue
        g[str(nid)] = {
            "class_type": "LoraLoaderModelOnly",
            "inputs": {
                "model": model_ref,
                "lora_name": lora_name,
                "strength_model": float(strength),
            },
        }
        model_ref = [str(nid), 0]
        nid += 1

    g["40"] = {
        "class_type": "CLIPTextEncode",
        "inputs": {"clip": ["2", 0], "text": prompt_text},
    }
    g["41"] = {
        "class_type": "ConditioningZeroOut",
        "inputs": {"conditioning": ["40", 0]},
    }
    g["42"] = {
        "class_type": "EmptyLatentImage",
        "inputs": {"width": int(width), "height": int(height), "batch_size": 1},
    }
    g["50"] = {
        "class_type": "KSampler",
        "inputs": {
            "model": model_ref,
            "positive": ["40", 0],
            "negative": ["41", 0],
            "latent_image": ["42", 0],
            "seed": int(seed),
            "steps": int(steps),
            "cfg": float(cfg),
            "sampler_name": sampler,
            "scheduler": scheduler,
            "denoise": 1.0,
        },
    }
    g["51"] = {
        "class_type": "VAEDecode",
        "inputs": {"samples": ["50", 0], "vae": ["3", 0]},
    }
    img_ref = ["51", 0]

    if rmbg:
        g["55"] = {
            "class_type": "RMBG",
            "inputs": {
                "image": img_ref,
                "model": "RMBG-2.0",
                "sensitivity": 1.0,
                "process_res": 1024,
                "mask_blur": 0,
                "mask_offset": 0,
                "invert_output": False,
                "refine_foreground": True,
                "unload_model": True,
                "background": "Alpha",
                "background_color": "#ffffff",
            },
        }
        g["59"] = {
            "class_type": "SaveImage",
            "inputs": {"images": img_ref, "filename_prefix": filename_prefix + "_raw"},
        }
        g["60"] = {
            "class_type": "SaveImage",
            "inputs": {"images": ["55", 0], "filename_prefix": filename_prefix + "_cutout"},
        }
        return g

    if upscale:
        g["52"] = {
            "class_type": "UpscaleModelLoader",
            "inputs": {"model_name": CORE_UPSCALER},
        }
        g["53"] = {
            "class_type": "ImageUpscaleWithModel",
            "inputs": {"upscale_model": ["52", 0], "image": img_ref},
        }
        g["54"] = {
            "class_type": "ImageScaleBy",
            "inputs": {
                "image": ["53", 0],
                "upscale_method": "lanczos",
                "scale_by": 0.5,
            },
        }
        img_ref = ["54", 0]

    g["60"] = {
        "class_type": "SaveImage",
        "inputs": {"images": img_ref, "filename_prefix": filename_prefix},
    }
    return g


# =============================================================================
# POST-PROCESSING (1920x1080 RGB & 1024x1536 DEFRINGED RGBA)
# =============================================================================
def _dilate_interior_rgb(rgb: np.ndarray, solid_mask: np.ndarray, iterations: int = 4) -> np.ndarray:
    """Propagate interior solid RGB outward into semi-transparent halo pixels to eliminate background color bleed."""
    out = rgb.copy()
    filled = solid_mask.copy()
    h, w = filled.shape
    for _ in range(iterations):
        need = ~filled
        if not need.any():
            break
        acc = np.zeros_like(out, dtype=np.float32)
        cnt = np.zeros((h, w), dtype=np.float32)
        for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (-1, 1), (1, -1), (1, 1)):
            sy0 = max(0, -dy)
            sy1 = h - max(0, dy)
            sx0 = max(0, -dx)
            sx1 = w - max(0, dx)
            ty0 = max(0, dy)
            ty1 = h - max(0, -dy)
            tx0 = max(0, dx)
            tx1 = w - max(0, -dx)
            nb = filled[sy0:sy1, sx0:sx1]
            m = nb.astype(np.float32)
            acc[ty0:ty1, tx0:tx1] += out[sy0:sy1, sx0:sx1] * m[:, :, None]
            cnt[ty0:ty1, tx0:tx1] += m
        upd = need & (cnt > 0)
        if not upd.any():
            break
        out[upd] = acc[upd] / cnt[upd, None]
        filled[upd] = True
    return out


def _erode_binary(mask: np.ndarray, steps: int = 1) -> np.ndarray:
    cur = mask.copy()
    for _ in range(steps):
        eroded = cur.copy()
        eroded[1:, :] &= cur[:-1, :]
        eroded[:-1, :] &= cur[1:, :]
        eroded[:, 1:] &= cur[:, :-1]
        eroded[:, :-1] &= cur[:, 1:]
        cur = eroded
    return cur


def defringe_and_frame_sprite(src_path: Path, dst_path: Path, choke_px: int = 1) -> dict[str, Any]:
    """
    Remove edge background color bleed / white fringe from RMBG-2.0 cutout
    and frame cleanly onto a 1024x1536 RGBA canvas:
      - ~8% top safety headroom (~124px)
      - horizontally centered with >= 16px side safety margin
      - bottom anchored at y=1532 (4px transparent pad at bottom -> visually flush behind textbox
        and strictly passes gate2d.check_cropping with 0% edge occupancy!)
    """
    im = Image.open(src_path).convert("RGBA")
    arr = np.asarray(im, dtype=np.float32)
    rgb = arr[:, :, :3]
    alpha = arr[:, :, 3]

    # 1. Remove low-alpha dust noise
    alpha[alpha < 18.0] = 0.0

    # 2. Gentle 1px alpha choke on outer silhouette to peel off background halo
    if choke_px > 0:
        a_img = Image.fromarray(np.clip(alpha, 0, 255).astype(np.uint8), mode="L")
        min_a = np.asarray(a_img.filter(ImageFilter.MinFilter(3)), dtype=np.float32)
        # Apply choke softly on edge pixels (keep interior 255 intact)
        edge_zone = (alpha > 0) & (min_a < 250)
        alpha = np.where(edge_zone, np.minimum(alpha, min_a * 0.85 + alpha * 0.15), alpha)
        alpha[alpha < 20.0] = 0.0
        if choke_px >= 2:
            a_img2 = Image.fromarray(np.clip(alpha, 0, 255).astype(np.uint8), mode="L")
            min_a2 = np.asarray(a_img2.filter(ImageFilter.MinFilter(3)), dtype=np.float32)
            edge_zone2 = (alpha > 0) & (min_a2 < 250)
            alpha = np.where(edge_zone2, np.minimum(alpha, min_a2), alpha)
            alpha[alpha < 24.0] = 0.0

    # 3. Color decontamination (defringe): replace halo pixel RGB with interior solid RGB
    solid = alpha >= 242.0
    if solid.any():
        defringed_rgb = _dilate_interior_rgb(rgb, solid, iterations=5)
        semi = (alpha > 0) & (alpha < 245.0)
        blend = np.clip((245.0 - alpha) / 245.0, 0.0, 1.0)
        rgb = np.where(
            semi[:, :, None],
            rgb * (1.0 - blend[:, :, None]) + defringed_rgb * blend[:, :, None],
            rgb,
        )

    # 4. Suppress any lingering pure-white desaturated halo pixels in outer 2px band
    mask = alpha >= 8.0
    if mask.any():
        outer_band = mask & ~_erode_binary(mask, steps=2)
        mx = rgb.max(axis=2)
        mn = rgb.min(axis=2)
        lum = (0.2126 * rgb[:, :, 0] + 0.7152 * rgb[:, :, 1] + 0.0722 * rgb[:, :, 2]) / 255.0
        sat = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0.0)
        white_halo = outer_band & (lum > 0.94) & (sat < 0.07) & (alpha < 235.0)
        alpha[white_halo] = 0.0

    cleaned = np.dstack([np.clip(rgb, 0, 255), np.clip(alpha, 0, 255)]).astype(np.uint8)
    clean_img = Image.fromarray(cleaned, mode="RGBA")

    # 5. Tight crop to subject bbox and place onto exact 1024x1536 canvas
    ys, xs = np.where(cleaned[:, :, 3] >= 16)
    if len(ys) == 0:
        raise RuntimeError(f"Empty alpha after cutout for {src_path}")
    x0, y0, x1, y1 = int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1
    cropped = clean_img.crop((x0, y0, x1, y1))

    cw, ch = 1024, 1536
    top_margin = int(round(ch * 0.08))  # ~123 px headroom
    bottom_margin = 4  # 4 px transparent pad -> passes gate2d.check_cropping (0% bottom edge occupancy)
    side_margin = 16
    max_w = cw - side_margin * 2
    max_h = ch - top_margin - bottom_margin

    scale = min(max_w / cropped.width, max_h / cropped.height)
    nw = max(1, int(round(cropped.width * scale)))
    nh = max(1, int(round(cropped.height * scale)))
    resized = cropped.resize((nw, nh), Image.Resampling.LANCZOS)

    # Zero out sub-threshold Lanczos ringing alpha
    r_arr = np.asarray(resized, dtype=np.uint8).copy()
    r_arr[:, :, 3] = np.where(r_arr[:, :, 3] < 8, 0, r_arr[:, :, 3])
    # Clear any remaining high-lum desaturated semi-transparent Lanczos fringe on outer 2px
    r_mask = r_arr[:, :, 3] >= 8
    if r_mask.any():
        r_band = r_mask & ~_erode_binary(r_mask, steps=2)
        r_rgb = r_arr[:, :, :3].astype(np.float32)
        r_mx = r_rgb.max(axis=2)
        r_mn = r_rgb.min(axis=2)
        r_lum = (0.2126 * r_rgb[:, :, 0] + 0.7152 * r_rgb[:, :, 1] + 0.0722 * r_rgb[:, :, 2]) / 255.0
        r_sat = np.where(r_mx > 0, (r_mx - r_mn) / np.maximum(r_mx, 1e-6), 0.0)
        bad_edge = r_band & (r_lum > 0.95) & (r_sat < 0.05) & (r_arr[:, :, 3] < 240)
        r_arr[bad_edge, 3] = 0
    resized = Image.fromarray(r_arr, mode="RGBA")

    canvas = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    paste_x = (cw - nw) // 2
    paste_y = ch - bottom_margin - nh
    canvas.paste(resized, (paste_x, paste_y), resized)

    dst_path.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(dst_path, "PNG", optimize=True)
    return {"bbox": [x0, y0, x1, y1], "placed": [paste_x, paste_y, nw, nh]}


def postprocess_bg_or_cg(src_path: Path, dst_path: Path) -> None:
    dst_path.parent.mkdir(parents=True, exist_ok=True)
    im = Image.open(src_path).convert("RGB")
    tw, th = 1920, 1080
    if im.size != (tw, th):
        target_ratio = tw / th
        w, h = im.size
        cur_ratio = w / h
        if cur_ratio > target_ratio + 0.005:
            nw = int(round(h * target_ratio))
            left = (w - nw) // 2
            im = im.crop((left, 0, left + nw, h))
        elif cur_ratio < target_ratio - 0.005:
            nh = int(round(w / target_ratio))
            top = (h - nh) // 2
            im = im.crop((0, top, w, top + nh))
        im = im.resize((tw, th), Image.Resampling.LANCZOS)
    im.save(dst_path, "PNG", optimize=True)


def is_valid_existing(path: Path, mode: str) -> bool:
    if not path.is_file() or path.stat().st_size < 10_000:
        return False
    try:
        with Image.open(path) as im:
            if mode in ("bg", "cg"):
                return im.size == (1920, 1080)
            if mode == "sprite":
                if im.size != (1024, 1536) or im.mode != "RGBA":
                    return False
                arr = np.asarray(im)
                alpha = arr[:, :, 3]
                return bool(alpha.min() == 0 and alpha.max() > 200)
    except Exception:
        return False
    return False


def run_single(item: dict[str, Any], mode: str, force: bool = False) -> dict[str, Any]:
    out_path: Path = item["path"]
    asset_id: str = item["id"]
    if not force and is_valid_existing(out_path, mode):
        print(f"[SKIP] {asset_id} already exists and valid -> {out_path.name}", flush=True)
        return {"id": asset_id, "mode": mode, "status": "skipped", "path": str(out_path)}

    loras = LORA_PRESETS[item["preset"]]
    if mode in ("bg", "cg"):
        width, height, upscale, rmbg = 1344, 768, True, False
    else:
        width, height, upscale, rmbg = 832, 1216, False, True

    prefix = f"Seabreeze/{mode}_{asset_id}"
    wf = build_workflow(
        prompt_text=item["prompt"],
        width=width,
        height=height,
        seed=item["seed"],
        loras=loras,
        filename_prefix=prefix,
        steps=8,
        cfg=1.0,
        sampler="euler",
        scheduler="simple",
        upscale=upscale,
        rmbg=rmbg,
    )

    t0 = time.time()
    resp = post_json("/prompt", {"prompt": wf})
    pid = resp["prompt_id"]
    rec = wait_for_prompt(pid, timeout_sec=360)
    elapsed = time.time() - t0

    outputs = rec.get("outputs", {})
    main_imgs = outputs.get("60", {}).get("images", [])
    if not main_imgs:
        raise RuntimeError(f"No output image in node 60 for {asset_id} ({pid})")
    info = main_imgs[0]
    sub = info.get("subfolder", "")
    src_path = (COMFY_OUTPUT_DIR / sub / info["filename"]) if sub else (COMFY_OUTPUT_DIR / info["filename"])

    meta: dict[str, Any] = {}
    if mode in ("bg", "cg"):
        postprocess_bg_or_cg(src_path, out_path)
    else:
        RAW_CACHE_DIR.mkdir(parents=True, exist_ok=True)
        # Preserve raw cutout for optional re-defringe without regenerating
        cutout_copy = RAW_CACHE_DIR / f"{asset_id}_cutout.png"
        shutil.copy2(src_path, cutout_copy)
        if "59" in outputs and outputs["59"].get("images"):
            rinfo = outputs["59"]["images"][0]
            rsub = rinfo.get("subfolder", "")
            rsrc = (COMFY_OUTPUT_DIR / rsub / rinfo["filename"]) if rsub else (COMFY_OUTPUT_DIR / rinfo["filename"])
            shutil.copy2(rsrc, RAW_CACHE_DIR / f"{asset_id}_raw.png")
        meta = defringe_and_frame_sprite(src_path, out_path, choke_px=1)

    print(
        f"[OK] {mode:6s} | {asset_id:24s} | seed={item['seed']} | {elapsed:5.1f}s -> {out_path.name}",
        flush=True,
    )
    return {
        "id": asset_id,
        "mode": mode,
        "status": "generated",
        "seed": item["seed"],
        "preset": item["preset"],
        "elapsed_sec": round(elapsed, 2),
        "path": str(out_path),
        "meta": meta,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate all 41 Krea2 art assets for Seabreeze Windchime")
    parser.add_argument("--category", choices=["all", "bg", "sprite", "cg"], default="all")
    parser.add_argument("--only", nargs="*", default=[], help="Generate only specific asset IDs")
    parser.add_argument("--force", action="store_true", help="Overwrite existing valid assets")
    parser.add_argument("--seed-offset", type=int, default=0, help="Add offset to seeds (for re-rolling)")
    args = parser.parse_args()

    stats = wait_for_comfy(timeout_sec=120)
    gpu_name = stats.get("devices", [{}])[0].get("name", "unknown")
    print(f"=== ComfyUI READY | GPU: {gpu_name} ===", flush=True)

    queue: list[tuple[str, dict[str, Any]]] = []
    if args.category in ("all", "bg"):
        queue.extend(("bg", item) for item in BACKGROUNDS)
    if args.category in ("all", "sprite"):
        queue.extend(("sprite", item) for item in SPRITES)
    if args.category in ("all", "cg"):
        queue.extend(("cg", item) for item in CGS)

    if args.only:
        want = set(args.only)
        queue = [(m, it) for m, it in queue if it["id"] in want]
    else:
        # Group by (mode, preset) so ComfyUI reuses cached LoRA patches and skips model reloads
        mode_order = {"bg": 0, "sprite": 1, "cg": 2}
        queue.sort(key=lambda pair: (mode_order.get(pair[0], 9), pair[1]["preset"], pair[1]["id"]))

    results: list[dict[str, Any]] = []
    t_all = time.time()
    for idx, (mode, item) in enumerate(queue, 1):
        run_item = dict(item)
        if args.seed_offset:
            run_item["seed"] = int(item["seed"]) + args.seed_offset
        print(f"[{idx:02d}/{len(queue):02d}] Processing {mode}:{run_item['id']} ...", flush=True)
        res = run_single(run_item, mode, force=args.force)
        results.append(res)

    total_sec = time.time() - t_all
    MANIFEST_PATH.parent.mkdir(parents=True, exist_ok=True)
    MANIFEST_PATH.write_text(
        json.dumps(
            {
                "generated_at": time.strftime("%Y-%m-%d %H:%M:%S"),
                "total_items": len(results),
                "total_elapsed_sec": round(total_sec, 1),
                "items": results,
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )
    print(f"=== DONE: {len(results)} assets processed in {total_sec:.1f}s ===", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
