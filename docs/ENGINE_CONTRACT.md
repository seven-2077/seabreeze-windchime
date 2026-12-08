# 《汐见风铃与盛夏微光》全管线统一工程与资产契约 (ENGINE_CONTRACT)

本文件由总导演锁定，所有并行子智能体（UI/引擎、ComfyUI美术、双语编剧、配乐音效、日语配音、QA总装）**必须严格遵守同一套文件名、标签名、脚本语法与门禁指标**，确保零冲突直接总装。

---

## 1. 双语显示与纯日语配音规范（全编剧 & UI 强制遵守）
- **配音语言**：仅使用**纯日语原创配音**（绝不生成或接入中文配音）。
- **文字模式变量**：`persistent.text_mode` 支持 3 档实时切换（默认 `"bilingual"`）：
  - `"bilingual"`：日文主台词在上 + 中文翻译在正下方（清晰分行、绝不超框）
  - `"zh"`：纯简体中文
  - `"ja"`：纯日文
- **对话书写格式（100% 原生 Ren'Py 兼容）**：
  - 所有对话与旁白统一使用双竖线 `||` 分隔日文与中文：
    ```renpy
    voice "audio/voice/honoka/c01_honoka_01.ogg"
    honoka "晴真くん、見て！この押し花、夏の色が閉じ込められてるみたい。||晴真君你看！这枚押花，好像把夏天的颜色都封存进去了呢。"
    ```
  - 旁白同样遵守：`narrator "潮風が頬を撫でていく。||海风轻轻拂过脸颊。"` 或直接 `"潮風が頬を撫でていく。||海风轻轻拂过脸颊。"`。
  - **严格防超框字数红线**：单句日文 ≤ 42 字、单句中文 ≤ 38 字（确保在 1920×1080 安全区内双语同时显示不超过「2行日文 + 2行中文」，100% 落在边框安全区内部、绝不碰触风铃或左下车票装饰！）。
  - 选项文本同样支持 `"日本語の選択肢||中文选项文本"`（由 `choice` screen 按 `persistent.text_mode` 自动拆分渲染！单条选项每语种 ≤ 26 字）。

---

## 2. 角色定义与发言 ID（`game/definitions.rpy` 统一定义）

| 脚本角色变量 | ID | 日文名 | 中文名 | 主题色 |
|---|---|---|---|---|
| `hina` | `hina` | 日向 陽菜 | 日向 阳菜 | `#FF9F45` |
| `shiori` | `shiori` | 白露 栞 | 白露 栞 | `#5CC8FF` |
| `honoka` | `honoka` | 浅羽 穂花 | 浅羽 穗花 | `#FFB3C6` |
| `rion` | `rion` | 星野 凛音 | 星野 凛音 | `#8E9BFF` |
| `haruma` | `haruma` | 夏川 晴真 | 夏川 晴真 | `#7BA7D9` |
| `takumi` | `takumi` | 藤堂 拓海 | 藤堂 拓海 | `#7CC49E` |
| `kotoha` | `kotoha` | 橘 琴葉 | 橘 琴叶 | `#F5B971` |
| `sosuke` | `sosuke` | 海原 宗介 | 海原 宗介 | `#C8B89E` |
| `ramune` | `ramune` | ラムネ | 波子（白猫） | `#E8F4FF` |

---

## 3. 图像资产统一路径与 Ren'Py Image Tag

### 3.1 背景图（`game/images/bg/*.png`，1920×1080，RGB）
| Ren'Py 场景名 | 文件路径 | 画面描述 |
|---|---|---|
| `bg title_seabreeze` | `game/images/bg/bg_title_seabreeze.png` | 主界面专属：新海诚海角旧玻璃花房、临海电车、漫天晴云与折射风铃光斑 |
| `bg slope_day` | `game/images/bg/bg_slope_day.png` | 碧海坡道与薄荷白单节临海电车（盛夏晴昼） |
| `bg slope_dusk` | `game/images/bg/bg_slope_dusk.png` | 碧海坡道（橘粉霞光黄昏） |
| `bg conservatory_day` | `game/images/bg/bg_conservatory_day.png` | 旧玻璃花房·星汐风铃工坊（晴昼阳光折射百枚风铃） |
| `bg conservatory_dusk` | `game/images/bg/bg_conservatory_dusk.png` | 旧玻璃花房·星汐风铃工坊（黄昏金蓝丁达尔光） |
| `bg conservatory_night` | `game/images/bg/bg_conservatory_night.png` | 旧玻璃花房·盛夏琉璃风铃展星夜（温暖灯火与蓝金微光） |
| `bg classroom_day` | `game/images/bg/bg_classroom_day.png` | 私立海风学园教室（白纱窗帘随海风飘动、窗外晴空） |
| `bg rooftop_day` | `game/images/bg/bg_rooftop_day.png` | 海风学园天台（铁丝网外一望无际的晴海与积雨云） |
| `bg shopping_street_day` | `game/images/bg/bg_shopping_street_day.png` | 潮风商店街（复古遮阳篷、玻璃弹珠汽水与刨冰店） |
| `bg flower_terrace_day` | `game/images/bg/bg_flower_terrace_day.png` | 阶梯海滨花圃（穗花主场：粉白野花、木阶与湛蓝海湾） |
| `bg station_rain` | `game/images/bg/bg_station_rain.png` | 临海木质避雨小站（骤雨转晴、云隙彩虹与湿润铁轨） |
| `bg festival_night` | `game/images/bg/bg_festival_night.png` | 汐见海堤花火夏祭（暖橙灯笼摊位与盛大夜空花火） |
| `bg lighthouse_dusk` | `game/images/bg/bg_lighthouse_dusk.png` | 海湾白灯塔与防波堤（紫粉晚霞与初升星辰） |
| `bg tram_interior` | `game/images/bg/bg_tram_interior.png` | 汐见线单节电车车厢内（木质扶手与大片海景斜阳） |

### 3.2 4 位女主透明立绘（`game/images/sprites/{char}_{expr}.png`，1024×1536 RGBA，零假白边）
每个女主（`hina`, `shiori`, `honoka`, `rion`）统一具备 5 套表情：
- `neutral`（自然温柔站姿）
- `smile`（浅笑 / 温柔笑）
- `happy`（灿烂大笑 / 开心亮眼）
- `blush`（脸红害羞 / 扭捏心动）
- `surprised`（惊讶 / 慌张可爱）

Ren'Py 中统一用法：`show hina smile at pos_center with dissolve`（支持 `pos_left`, `pos_center`, `pos_right`, `pos_midleft`, `pos_midright`）。

### 3.3 核心事件 CG（`game/images/cg/*.png`，1920×1080，RGB）
| Ren'Py 图像名 | 文件路径 | 剧情节点 & 鉴赏室 Key |
|---|---|---|
| `cg common_opening` | `game/images/cg/cg_common_opening.png` | 共通线 Ch.2：旧玻璃花房第一枚古风铃无风自鸣 |
| `cg common_festival` | `game/images/cg/cg_common_festival.png` | 共通线 Ch.9：汐见花火夏祭海堤烟花夜 |
| `cg hina_confession` | `game/images/cg/cg_hina_confession.png` | 阳菜线高潮：夕阳碧海坡道奔跑牵手与向日葵告白 |
| `cg shiori_resonance` | `game/images/cg/cg_shiori_resonance.png` | 栞线高潮：星夜玻璃花房百枚琉璃风铃齐鸣奇迹 |
| `cg honoka_flowers` | `game/images/cg/cg_honoka_flowers.png` | 穗花线高潮：阶梯海滨花圃白桃樱瓣与押花书签告白 |
| `cg rion_starlight` | `game/images/cg/cg_rion_starlight.png` | 凛音线高潮：海湾白灯塔星空下的傲转娇相拥 |
| `cg true_epilogue` | `game/images/cg/cg_true_epilogue.png` | True Epilogue：重生的玻璃花房与来年盛夏微光 |

---

## 4. 音频资产统一路径（48kHz OGG）

### 4.1 BGM（`game/audio/bgm/*.ogg`，`-14 LUFS`，`TP <= -1.0 dBTP`）
- `audio/bgm/bgm_title.ogg` — 主界面主题曲《汐见风铃与盛夏微光》（清澈钢琴 + 玻璃风铃泛音 + 轻柔弦乐）
- `audio/bgm/bgm_summer_daily.ogg` — 晴海日常《碧海坡道与弹珠汽水》（木吉他 + 轻快钢琴 + 铃鼓）
- `audio/bgm/bgm_conservatory.ogg` — 花房主题《玻璃花房的日光折射》（温暖八音盒 + 竖琴 + 舒缓钢琴）
- `audio/bgm/bgm_comedy.ogg` — 轻松搞笑《复兴委员会的吵闹午后》（拨弦 + 俏皮木琴 + 轻快爵士鼓刷）
- `audio/bgm/bgm_dusk_tender.ogg` — 黄昏心动《橘色电车与未寄出的信》（抒情独奏钢琴 + 大提琴温润铺底）
- `audio/bgm/bgm_rain_hope.ogg` — 骤雨与温柔《雨声、檐下与彩虹》（透明电钢琴 + 柔和弦乐）
- `audio/bgm/bgm_festival.ogg` — 夏祭烟火《汐见花火夜》（清雅和风笛韵 + 现代治愈钢琴）
- `audio/bgm/bgm_miracle_epilogue.ogg` — 终章与奇迹《盛夏微光的约定》（宏大温暖剧场版钢琴弦乐合奏）

### 4.2 SFX（`game/audio/sfx/*.ogg`，`-18 LUFS`，`TP <= -1.0 dBTP`）
- `audio/sfx/sfx_windchime_soft.ogg` — 清脆轻柔单声玻璃风铃
- `audio/sfx/sfx_windchime_magic.ogg` — 心响琉璃风铃共鸣泛音和弦
- `audio/sfx/sfx_ui_hover.ogg` — 极轻玻璃珠微碰声（按钮悬停）
- `audio/sfx/sfx_ui_click.ogg` — 温润清脆水滴风铃点击声
- `audio/sfx/sfx_ui_confirm.ogg` — 梦幻二音确认轻响
- `audio/sfx/sfx_page_turn.ogg` — 温柔手账信笺翻页声
- `audio/sfx/sfx_tram_pass.ogg` — 远方海滨单节电车轻快驶过与叮当道口铃
- `audio/sfx/sfx_ocean_breeze.ogg` — 轻柔盛夏海浪与微风环境音
- `audio/sfx/sfx_rain_glass.ogg` — 温柔夏雨敲打玻璃花房穹顶
- `audio/sfx/sfx_fireworks.ogg` — 远空夏祭花火盛放声

### 4.3 纯日语角色配音（`game/audio/voice/{char}/{line_id}.ogg`，`-16 LUFS`，`48kHz`）
- 剧本编剧将所有关键语音行的 `{ "char", "line_id", "ja", "emotion", "ruby_note" }` 分别写入：
  - `pipeline/voice_manifest_common.json`
  - `pipeline/voice_manifest_routes.json`
- 并在 `.rpy` 中用标准 `voice "audio/voice/{char}/{line_id}.ogg"` 挂载（缺失文件在引擎层可安全静音不报错）。

---

## 5. 脚本文件与跳转标签契约
- `game/script.rpy`：入口 `label start:` → 跳转 `jump common_ch01`
- `game/script_common_act1.rpy`：`common_ch01`, `common_ch02`, `common_ch03` → `jump common_ch04`
- `game/script_common_act2.rpy`：`common_ch04`, `common_ch05`, `common_ch06`, `common_ch07` → `jump common_ch08`
- `game/script_common_act3.rpy`：`common_ch08`, `common_ch09`, `common_ch10` → 在 Ch.10 结尾按好感度与最终心意选项跳转：`route_hina_start` / `route_shiori_start` / `route_honoka_start` / `route_rion_start`
- `game/script_route_hina.rpy`：`route_hina_start`（Ch.1–3 + Epilogue → `persistent.clear_hina = True` → 检查全通解锁提示 → `return`）
- `game/script_route_shiori.rpy`：`route_shiori_start`（同上，`persistent.clear_shiori = True`）
- `game/script_route_honoka.rpy`：`route_honoka_start`（同上，`persistent.clear_honoka = True`）
- `game/script_route_rion.rpy`：`route_rion_start`（同上，`persistent.clear_rion = True`）
- `game/script_true_epilogue.rpy`：`true_epilogue_start`（主界面与结局均支持全通后进入，或测试快捷入口可赏析）

---

## 6. 引擎内置全局辅助函数与转场（`game/definitions.rpy` & `game/effects.rpy`）
- 场景水签更新：`$ set_scene_meta("08.15", "汐见町 · 临海电车坡道", "晴")`（同步支持双语显示）
- 好感与风铃轻响提示：`$ add_affection("honoka", 1, "风铃轻响 · 心意微光 +1", "「好像听见了盛夏里，只属于两个人的清音。」")`
- 解锁 CG：`$ unlock_cg("cg_common_opening")`
- 转场：`sunlight_fade`, `ocean_dissolve`, `glass_flash`, `tram_wipe`, `petal_dissolve`, `dream_fade`
- 站位与立绘动画：`pos_left`, `pos_center`, `pos_right`, `pos_midleft`, `pos_midright`, `sprite_breathe`, `sprite_hop`, `sprite_shy`, `sprite_shock`
