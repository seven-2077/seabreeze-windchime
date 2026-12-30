# 神崎 凪纱（Kanzaki Nagisa）— 冻结角色登记档案

> **层级**：`01_frozen/characters/kanzaki_nagisa.md`（冻结层；改动基础设定须登记 `05_changelog/CHANGELOG.md`）
> **状态说明**：本角色于 W02 · EP.01（`w02_ep01`）首次正式登场。当前阶段立绘尚未调用显卡生成（**本次纯 CPU 阶段绝对禁止调用显卡或启动 ComfyUI**）；在 `.vns` 剧本中以 `nagisa:` 作为说话人，并按需预留标准 `@show nagisa default_cool / strict_data / slight_nod / surprised_blink` 挂点（引擎 `episode_player.rpy` 已支持未落盘角色立绘优雅跳过）。待后续允许生图并注册进 `game/definitions.rpy` 后，即可无缝启用 5 套透明底立绘。

---

## 1. 基础档案与生态位
- **角色 ID**：`nagisa`（未来注册于 `game/definitions.rpy` / OTA `who` 字段）
- **正式姓名 / 假名 / 罗马音**：神崎 凪纱（かんざき なぎさ / Kanzaki Nagisa）
- **常用简称与允许别名（aliases）**：`["神崎学姐", "神崎副会长", "神崎前辈", "神崎先輩", "神崎副会長", "凪纱"]`
- **学年 / 班级 / 职务 / 年龄 / 生日 / 身高 / 血型**：私立海风学园 高三 A 班 · 学生会副会长（分管旧校舍资产评估、社团场地与预算核算） ／ 18 岁 ／ 10 月 19 日（天秤座）／ 165 cm ／ A 型
- **日语第一人称（铁律）**：严格固定为 **`私`（わたし）**，任何语境下绝不使用 `あたし`、`僕` 或过于居高临下的 `わたくし`。
- **主题色 & UI 徽章**：深钢青灰 `#5C768D`（常规配角徽章 `gui/textbox/badge_default.png`）
- **叙事定位与零恋爱线红线**：
  - **严格零恋爱线铁律**：神崎凪纱绝不介入任何恋爱线或情感竞争，与男主晴真及四位女主之间保持纯粹的「高三学生会副会长 / 公正评估官 × 守阁学弟妹」关系，后期（W02·EP.04 起）逐步转化为私下投契的「古典推理同好学姐」。
  - **表层人设（W02·EP.01–03 主基调）**：干练、务实、公正、逻辑严密的数据派副会长。既不会因为人情而放水，也绝不会因为个人偏见而刻意刁难——「数据达标就亲手盖章，不达标就按期招标」，让星野凛音也打心底敬服的可靠前辈。
  - **深层反差（★ 严格留待 W02·EP.04 爆发，W02·EP.01 绝不点破！）**：
    1. **古典推理小说狂热粉**：私下痴迷黄金时代古典推理小说与旧版口袋文库本（擅长在脑内复盘密室诡计与时间线，看见书阁里保存完好的老推理文库本会暗自心动）；
    2. **热可可重度爱好者**：忙碌备考与处理学生会报表后，最治愈的事是捧着一杯滚烫浓甜的热可可慢慢吹凉；
    3. **摘镜呆萌属性**：高度近视，一旦摘下细黑半框眼镜擦拭镜片，眼神会瞬间失去锐利焦点，凑近书页眯眼辨认字迹时呈现出与学生会副会长截然相反的迷糊软萌反差。

---

## 2. 防变脸外观与服饰锚点（AI 立绘 / 描写统一锁死）
- **发色 / 发型**：利落顺滑的深墨黑长发，在脑后齐整束成清爽干练的高挑低马尾（或一丝不苟的半扎利落直发，侧颊垂落少量修颜碎发，绝不凌乱）。
- **瞳色 / 神态特征**：沉静锐利的深灰蓝（冷钢蓝）双眸，平视时极具理性洞察力；露出极淡认可笑意时眼尾柔和。
- **★ 不可丢失的标志性剪影配饰**：
  1. **细黑金属半框眼镜**（表层干练态的核心标志；仅在 W02·EP.04 之后的私下场景摘下）；
  2. **高三校服款式**：私立海风学园标准初秋长袖白衬衫 + 剪裁挺括的深藏青学院风西装外套（或深灰针织马甲）+ 高三年级专属深酒红领结（与高二年级区分）；
  3. **黑色金属夹板（A4 评估台账夹）** 与 **银色细杆钢笔**（常怀抱于左臂弯，右手持钢笔）。
- **四季着装基线**：
  - *初秋 / 深秋（W02·EP.01 基准）*：私立海风学园高三标准初秋长袖校服 + 深藏青西装外套 / 针织马甲 + 高三酒红领结，随身怀抱黑色金属夹板与银色细钢笔。
  - *凛冬*：同款高三校服外加深灰毛呢长风衣与藏青围巾（私下在咖啡馆捧热可可时会解开围巾）。
  - *休假日（W02·EP.04 之后若需便服）*：米灰高领针织衫 + 深驼色风衣，手提帆布书袋。

---

## 3. 性格内核与生活化微动作
- **表面性格**：冷静、克制、守时、条理极强。进门前轻敲木门两下，脚步声均匀利落，说话不绕弯子，习惯直接用日期、人数、斜率等实证数据说话。
- **真实性格与内心温度**：并非冷血官僚，反而发自内心珍惜真正被学生认真使用的老建筑与纸本书籍；她坚持严格考核，是因为深知「只有经得起数据检验的社团，才不会在下学期预算会上被轻易砍掉」。
- **标志性习惯动作（优先用动作代替说教）**：
  - 思考、核算或切入核心问题时，习惯用**银色细钢笔的笔尾轻轻敲击黑色金属夹板两下**（咔哒、咔哒）。
  - 巡视书架时步伐极轻，目光扫过书脊分类标签和防潮记录表时会微微颔首。
  - 遇到意外合乎心意的细节（如旧书保养得极好、看见冷门旧推理文库本）时，镜片后的目光会短暂停留半秒，随后迅速恢复公事公办的冷静。
- **喜恶与生活习惯**：
  - 喜欢：条理清晰的台账、保存完好的旧版古典推理文库本、滚烫微甜的热可可、准时结束的会议。
  - 不擅长：毫无数据支撑的空头支票、把书脊折出死折痕的人、摘掉眼镜后找放在桌上的东西。

---

## 4. ★ 双向称谓表（严禁串线！）
| 对象 | 神崎凪纱称呼对方（日 / 中） | 对方称呼神崎凪纱（日 / 中） | 禁止错称（❌ 红线） |
|---|---|---|---|
| 夏川晴真 | `夏川くん` / `夏川同学` | `神崎先輩`、`神崎副会長` / `神崎学姐`、`神崎副会长` | 禁止神崎直呼「晴真」；禁止出现暧昧语境 |
| 星野凛音 | `星野さん` / `星野同学` | `神崎先輩`、`神崎副会長` / `神崎学姐`、`神崎副会长` | 凛音保持敬重前辈口吻 |
| 日向阳菜 | `日向さん` / `日向同学` | `神崎先輩`、`神崎副会長` / `神崎学姐`、`神崎副会长` | — |
| 白露栞 | `白露さん` / `白露同学` | `神崎先輩`、`神崎副会長` / `神崎学姐`、`神崎副会长` | 禁止提前暴露推理同好身份（留待 W02·EP.04） |
| 浅羽穗花 | `浅羽さん` / `浅羽同学` | `神崎先輩`、`神崎副会長` / `神崎前辈`、`神崎副会长` | 穗花严格带「前辈」或「副会长」 |
| 藤堂拓海 | `藤堂くん` / `藤堂同学` | `神崎先輩`、`副会長` / `神崎学姐`、`副会长` | — |

---

## 5. ★★ 知情边界（W02 · EP.01 冻结基线）
- **已知（Knows）**：
  - 掌握旧校舍东翼二楼的改建招标日程（若十月底未达标，十一月一日即启动改建招标流程）与教导处/学生会联合核发的《汐见书阁读书会临时活动备案受理回执》细则。
  - 清楚「十月三十一日读书祭闭馆前实打实累计 30 人次外班同学打卡」为硬性保留红线，且知晓截至 9 月 16 日书阁已达成 `6 / 30`。
  - 对星野凛音在风纪委员会的严谨口碑早有耳闻，也注意到白露栞在图书分类与防潮维护上的专业度。
- **未知禁区（Unaware Of —— 严禁提前说漏嘴！）**：
  - **完全不知晓**七枚记忆押花书签的轻奇幻微光、星汐主铃底座夹层，以及三十年前朝雾澄子的往事。
  - **W02·EP.01–03 阶段叙事保密红线**：主角团在此期间**绝对不知道**神崎凪纱是古典推理小说狂热粉、爱喝热可可、摘眼镜后会变呆萌！在 W02·EP.01 第三幕中，神崎目光仅极轻扫过《汐见海滨野花志》与架上几本旧推理小说并流露一丝几乎不可察的柔和，**绝不开口点破、绝不摘眼镜**，完整留给 `W02·EP.04` 爆发！

---

## 6. 原声口癖样本（3 句双语标杆，日 ≤ 42 / 中 ≤ 38）
1. **【数据核查态】**：`「九月半ばで六名。今の傾きだと十月末は十八名で、基準に十二名足りません。」||「九月过半才六人次。按这斜率十月底最多十八人，离底线还差十二人。」`
2. **【公正表态】**：`「十月三十一日の閉館までに三十名を満たせば、私の手で保留の赤印を押します。」||「十月三十一日闭馆前实打实满三十人次，我就亲手盖下保留通过红章。」`
3. **【利落退场态】**：`「書架の手入れは立派でした。あとは数字だけです。健闘を祈ります。」||「书架打理得很扎实，剩下的就看实绩数字了。祝各位好运。」`

---

## 7. 未来 ComfyUI 立绘差分设定与提示词归档（纯建档备存 · 本次严禁调用显卡）

> **美术红线**：本节仅作冻结规格归档，**本次纯 CPU 阶段绝对禁止调用显卡或启动 ComfyUI**。待后续开放显卡生图时，使用项目统一立绘管线生成 5 套半身透明底立绘并落盘至 `game/images/sprites/nagisa_<expr>.webp`，并同步注册进 `game/definitions.rpy`。

### 7.1 五套立绘差分清单
| 差分 ID | 场景用途 | 神态与微动作锚点 | 首次启用集数 |
|---|---|---|---|
| `nagisa_default_cool` | 默认干练站姿 | 细黑半框眼镜后冷钢蓝眸沉静从容，脊背笔挺，左臂稳抱黑色金属夹板，右手持银色细钢笔 | `w02_ep01` |
| `nagisa_strict_data` | 数据核算 / 点夹板 | 眉梢微凝，右手银色细钢笔尾轻点黑色金属夹板，理性审视台账数字，不怒自威但无恶意 | `w02_ep01` |
| `nagisa_slight_nod` | 公正认可 / 微笑颔首 | 唇角勾起极淡而真诚的柔和弧度，微微颔首肯定书架防潮与同学们的努力 | `w02_ep01` |
| `nagisa_surprised_blink` | 意外微怔 | 镜片后双眸轻眨微睁，流露转瞬即逝的惊讶与兴趣（如看见保存极好的老书或意外数据） | `w02_ep01` |
| `nagisa_off_glasses_cute` | 摘镜呆萌反差态 | 摘下黑框半框眼镜捏在指尖，双眼微微眯起略显迷糊，脸颊带一点措手不及的淡红（**W02·EP.04 专属解锁**） | `w02_ep04` |

### 7.2 ComfyUI 正向 / 负向提示词与推荐参数（备存）
- **Base Positive Prompt（通用底模词）**：
  ```text
  masterpiece, best quality, visual novel character sprite, anime cel shading, clean delicate lineart, 1girl, solo, 18 years old Japanese high school senior girl, student council vice president, sleek jet-black long hair tied in a neat low ponytail, tidy bangs with subtle side strands, calm steel-blue eyes, thin black half-rim glasses, wearing Japanese autumn high school uniform, crisp white long-sleeve shirt, dark navy tailored blazer, deep burgundy ribbon tie, holding a sleek black metal clipboard in left arm and a thin silver fountain pen in right hand, composed intelligent aura, upper body portrait, centered, pure white background, no text, no watermark
  ```
- **5 套差分增量词（追加在 Base Positive 后）**：
  - `default_cool`: `composed calm expression, poised posture, neutral slight confident look, looking at viewer`
  - `strict_data`: `serious analytical expression, lightly tapping clipboard with silver fountain pen, sharp focused gaze, slightly furrowed brows`
  - `slight_nod`: `subtle approving gentle smile, slight respectful nod, softened eyes behind glasses, fair and warm senior vibe`
  - `surprised_blink`: `mildly surprised expression, blinking wide steel-blue eyes behind glasses, slightly parted lips, brief flicker of curiosity`
  - `off_glasses_cute`（替换掉 Base 中的 `thin black half-rim glasses` 与夹板描写）: `holding taken-off black half-rim glasses in hand, slightly squinting unfocused cute eyes, flustered innocent expression, faint shy blush, holding a warm mug of hot cocoa, adorable gap moe`
- **Negative Prompt（通用负向词）**：
  ```text
  lowres, bad anatomy, bad hands, extra fingers, missing fingers, text, error, watermark, signature, jpeg artifacts, blurry, 3d, photorealistic, harsh shadows, evil smirk, villainous, overly revealing, casual clothes, summer short sleeves, complex background, scenery, multiple people, cropped head, messy hair
  ```
- **推荐生图参数（备存）**：
  - 分辨率：`832 × 1216`（半身立绘 2:3，后期抠图缩放对齐 `zoom=0.68`）
  - 采样器：`Euler a` 或 `DPM++ 2M Karras`｜步数：`28`｜CFG：`5.5–6.5`
  - 抠图与封装：RMBG 去底 → 统一头身比与底部安全区对齐 → `tools/convert_assets_webp.py` 转 `.webp`

### 7.3 W02 · EP.04 摘镜反差扩充差分备存（`nagisa_off_glasses_reading` & `nagisa_off_glasses_fluster`）

> **美术与纯 CPU 红线**：以下两套差分对应 W02 · EP.04（`w02_ep04`）第三幕白帆咖啡屋角落卡座「高冷学姐破功名场面」，**仅作规格与提示词文档备存，当前纯 CPU 阶段绝对禁止调用显卡或启动 ComfyUI**。剧本中已可安全预留 `@show nagisa off_glasses_reading` 与 `@show nagisa off_glasses_fluster` 挂点（引擎无图时静默跳过）；待后续开放显卡生图落盘至 `game/images/sprites/nagisa_off_glasses_reading.webp` 与 `game/images/sprites/nagisa_off_glasses_fluster.webp` 并注册进 `game/definitions.rpy` 后即自动生效。

| 差分 ID | 场景用途 | 造型与反差锚点 | 首次启用集数 |
|---|---|---|---|
| `nagisa_off_glasses_reading` | 角落卡座摘镜静读偷闲态 | 平日束起的墨蓝长发解开松弛垂肩，摘下细黑半框眼镜，穿高三初秋长袖校服（白衬衫 + 深藏青西装外套 + 深酒红领结），怀抱翻黄古典推理口袋文库本与堆满融化棉花糖的热可可马克杯，神情安静惬意、唇角带极浅满足笑意 | `w02_ep04` |
| `nagisa_off_glasses_fluster` | 被撞破慌乱倒戴眼镜破功态 | 墨蓝长发垂肩、高三初秋长袖校服不变；四目相对瞬间石化慌神，手忙脚乱把细黑半框眼镜**上下颠倒戴反**在鼻梁上，上唇边还沾着一小点雪白奶泡，双眸微睁窘迫、双颊染上明显淡红，反差萌拉满 | `w02_ep04` |

- **`nagisa_off_glasses_reading` 完整 Positive Prompt（备存）**：
  ```text
  masterpiece, best quality, visual novel character sprite, anime cel shading, clean delicate lineart, 1girl, solo, 18 years old Japanese high school senior girl, sleek dark ink-blue long straight hair worn loose flowing over shoulders, tidy bangs with subtle side strands, calm steel-blue eyes, no glasses, relaxed gentle squinting eyes, soft content peaceful smile, wearing Japanese autumn high school uniform, crisp white long-sleeve shirt, dark navy tailored blazer, deep burgundy ribbon tie, holding a vintage yellowed classic mystery paperback novel in one hand and a warm ceramic mug of hot cocoa topped with melted white marshmallows in the other hand, cozy relaxed off-duty aura, upper body portrait, centered, pure white background, no text, no watermark
  ```
- **`nagisa_off_glasses_fluster` 完整 Positive Prompt（备存）**：
  ```text
  masterpiece, best quality, visual novel character sprite, anime cel shading, clean delicate lineart, 1girl, solo, 18 years old Japanese high school senior girl, sleek dark ink-blue long straight hair worn loose flowing over shoulders, tidy bangs with subtle side strands, wide flustered steel-blue eyes, wearing thin black half-rim glasses upside down crookedly on nose bridge in panic, tiny dot of white milk foam on edge of upper lip, embarrassed blush on cheeks, flustered stiff posture, holding a closed yellowed classic mystery paperback book nervously against chest, wearing Japanese autumn high school uniform, crisp white long-sleeve shirt, dark navy tailored blazer, deep burgundy ribbon tie, adorable comedic gap moe, upper body portrait, centered, pure white background, no text, no watermark
  ```
- **两套摘镜反差版通用 Negative Prompt（备存）**：
  ```text
  lowres, bad anatomy, bad hands, extra fingers, missing fingers, deformed glasses, text, error, watermark, signature, jpeg artifacts, blurry, 3d, photorealistic, harsh shadows, evil smirk, villainous, overly revealing, casual clothes, sweater only, summer short sleeves, ponytail, tied hair, metal clipboard, complex background, cafe background, scenery, multiple people, cropped head, messy frizzy hair
  ```
- **生图对齐备注（备存）**：
  - 与常规 5 套共用底模、色调、头身比及 `832 × 1216` 分辨率（`Euler a` / `DPM++ 2M Karras`，28 步，CFG `5.8`）；
  - 生成 `off_glasses_fluster` 时重点复核“半框眼镜上下颠倒弧度”与“唇边一小点白色奶泡”两个喜剧锚点，避免 AI 自动把眼镜修成正戴或抹掉奶泡。
