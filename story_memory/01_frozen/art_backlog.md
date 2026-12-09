# 待出图美术资产备存清单（Art Backlog · 纯 CPU 写作期登记）

> **层级**：`01_frozen/art_backlog.md`
> **原则**：写作阶段严格纯 CPU 推进，绝不抢占显卡或启动 ComfyUI；凡新剧集启用且已于 `game/definitions.rpy` / `game/episode_player.rpy` 预注册（当前自动回退至相近本体背景）的新增场景，统一在本清单登记完整 ComfyUI 生产参数与正/负向提示词，待后续集中空闲时段批量出图并入库。

---

## 1. `gymnasium_day` — 海风学园室内体育馆（秋高气爽晴天）

- **资产 ID / 注册名**：`gymnasium_day`（`game/definitions.rpy` L526 & `game/episode_player.rpy` L182 已预注册）
- **首登场剧集**：`W02 · EP.03`《海风体育馆球技大会！柠檬蜂蜜片与赛后商业街》（第一、二、三幕主舞台）
- **状态**：`pending_gpu_idle`（未落盘前由引擎自动安全降级至 `bg_classroom_day`，0 报错 0 黑屏）
- **目标落盘路径**：
  - 原始高清图：`pipeline/bg_expansion/comfyui_batch3/bg_gymnasium_day.png`（1920×1080 RGB）
  - 游戏入库 / 场景扩展包：`game/images/bg/bg_gymnasium_day.webp`（同步打包进场景资产包）
- **锁定生产管线（严格对齐 `pipeline/generate_art_assets.py`）**：
  - **Core UNET**：`krea2_turbo_nvfp4.safetensors`
  - **CLIP**：`qwen3vl_4b_fp8_scaled.safetensors`（`type: krea2`）
  - **VAE**：`qwen_image_vae.safetensors`
  - **Upscaler**：`4x-UltraSharp.pth`（最终缩放裁切至 `1920×1080` RGB）
  - **LoRA Preset (`bg_day`)**：
    - `【Krea2】TextFusion-新海诚风标准.safetensors` @ `0.52`
    - `【Krea2】Aesthetic Quality Modifiers - Masterpiece.safetensors` @ `0.35`
    - `【Krea2】airy-anime-watercolor-轻盈动漫水彩.safetensors` @ `0.24`
  - **建议种子（Seed）**：`70310925`（对齐故事内 09 月 25 日球技大会日期）

### Positive Prompt（ComfyUI Krea2 / 通用正向提示词）

```text
empty sunlit interior of a spacious Japanese coastal high school gymnasium on a crisp bright early-autumn morning, polished warm honey-maple wooden court floorboards gleaming with clean reflections and crisp white and sky-blue painted volleyball and badminton court boundary lines, a taut white-taped volleyball net stretched cleanly across the center court on slender steel posts, an adjacent badminton court area visible further back, tall rows of wide open clerestory and upper-gallery windows along the seaside wall letting in brilliant diagonal shafts of clear autumn morning sunlight and fresh ocean breeze, luminous floating sunlight dust motes suspended in the air, pale cream plaster upper walls with steel roof trusses, a second-floor wooden spectator gallery railing and folded timber sideline benches, a wooden stage with folded deep-navy curtains at the far end and retracted wall-mounted basketball hoops, through the bright high windows glimpses of vivid cerulean sky, crisp autumn white clouds, and green coastal hillside trees, refreshing youthful Japanese high school sports festival day atmosphere, masterpiece Makoto Shinkai and Kyoto Animation anime movie background art, Yuzusoft crisp translucent coastal school romance lighting, clean delicate architectural linework, luminous sky and volumetric light rays, soft prismatic bokeh, fresh airy color palette, high-resolution visual novel background, no humans, no people, empty scenery, no text, no letters, no readable words, no scoreboard numbers, no watermark, no plastic glossy 3D look, no muddy dark shadows
```

### Negative Prompt（反向提示词 — Krea2 流程使用 `ConditioningZeroOut`，SDXL / Flux / Anima 兼容复用）

```text
people, humans, students, players, crowd, silhouettes, characters, text, letters, kanji, numbers, readable scoreboard text, banners with words, watermark, signature, logo, blurry, lowres, worst quality, low quality, jpeg artifacts, muddy dark shadows, gloomy lighting, overcast dark sky, oversaturated neon colors, plastic glossy 3D render, CGI look, photorealistic photo, fisheye distortion, broken perspective, warped court lines, cluttered trash on floor, night time, rain
```

### 视觉品控验收要点（待出图后人工核验）
1. **光影通透度**：高位侧窗斜射进来的晴朗秋日日光光束与木地板自然反光必须干净明亮，避免发灰发暗或过度暖黄浑浊。
2. **构图留白**：画面中下与左右两侧需留足给四女主半身透明立绘（`zoom=0.68`）站位的透视空间，排球网不要切在人物脸部正中央。
3. **无人物无乱码文字**：严禁出现模糊人群剪影、乱码记分牌数字或日文横幅错字。
