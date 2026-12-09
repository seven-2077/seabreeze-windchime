# 雾岛 朔（Kirishima Saku）— 冻结角色登记档案

> **层级**：`01_frozen/characters/kirishima_saku.md`（冻结层；改动基础设定须登记 `05_changelog/CHANGELOG.md`）
> **状态说明**：本角色于 S2 · EP.07（`s2_ep07`）首次登场。当前阶段立绘尚未调用显卡生成，**在 `.vns` 剧本中仅以 `saku:` 说话人登场，严禁使用 `@show saku`**；待后续开放显卡生图并注册进 `game/definitions.rpy` 后，再按本文第 7 节资产规格启用立绘。

---

## 1. 基础档案与生态位
- **角色 ID**：`saku`（未来注册于 `definitions.rpy` / OTA `who` 字段）
- **正式姓名 / 假名 / 罗马音**：雾岛 朔（きりしま さく / Kirishima Saku）
- **常用简称与允许别名（aliases）**：`["雾岛先生", "雾岛", "霧島さん", "海猫旧书店店主", "朔"]`
- **职业 / 年龄 / 生日 / 身高 / 血型**：汐见海角老巷「海猫旧书店（うみねこ古書店）」第二代店主兼手工旧书装帧修复师 ／ 26 岁 ／ 11 月 3 日 ／ 178 cm ／ A 型
- **日语第一人称（铁律）**：严格固定为 **`僕`（ぼく）**，任何语境下绝不使用 `俺` 或过度老成的 `わし`。
- **主题色 & UI 徽章**：橄榄墨绿 `#6B8E6E`（常规配角徽章 `gui/textbox/badge_default.png`）
- **叙事定位与核心反差**：
  - **纯温和向导与旧书同好（零恋爱竞争线铁律）**：绝不介入任何女主的情感线，与白露栞之间是纯粹的「爱书人前辈 × 图书委员同好」默契交流，负责承接 EP.06 末掉出的「海猫旧书店」深蓝橡皮章旧回执，自然引出海角老巷旧书店与三十年前朝雾澄子的往事碎片。
  - **核心反差**：外表斯文安静、像随时会窝在旧书堆里打盹的青年，一旦遇到骤雨淋书或海风吹散纸页，反应速度极快；谈起古籍防潮、手工麻线补脊和绝版地方诗集时语速会不自觉轻快起来。

---

## 2. 防变脸外观与服饰锚点（AI 立绘 / 描写统一锁死）
- **发色 / 发型**：自然微卷的深茶灰短发，碎发柔和垂落眉梢，后颈略留自然长度，不刻意造型。
- **瞳色 / 神态特征**：沉静温和的深灰茶眸，眼角带一点容易让人放松警惕的温和笑意。
- **★ 不可丢失的标志性剪影配饰**：
  1. **银丝细圆框眼镜**（思考或回忆旧事时会用食指中指轻推鼻梁镜架）。
  2. **橄榄绿灯芯绒长袖衬衫（袖口利落卷至小臂中段）**，内搭米白纯棉圆领打底衫，下身深炭灰休闲长裤。
  3. **怀抱牛皮油纸包裹的旧书**（封口贴着深蓝色「海猫旧书店」橡皮章纸条），雨天携一把素净的**透明长柄伞**。
- **四季着装基线**：
  - *盛夏*：浅卡其亚麻卷袖衬衫 + 帆布斜挎旧书袋。
  - *初秋/深秋（EP.07 基准）*：橄榄绿灯芯绒衬衫（卷袖）+ 米白打底衫 + 深炭灰长裤；雨天配透明长柄伞。
  - *凛冬*：同款灯芯绒衬衫外加驼色粗针织开衫与深蓝羊毛围巾。
  - *春日新学年*：灰青色棉质工作围裙（店内修书态）或浅橄榄色薄风衣。

---

## 3. 性格内核与生活化微动作
- **表面性格**：温润、礼貌、不疾不徐，对高中生既不居高临下也不过度套近乎，自带旧书店里淡淡的纸墨与焙茶气息。
- **真实性格与内心软肋**：大学毕业后接手祖父留下的海角老巷旧书店，深知纸本在海风潮气里的脆弱，因此对愿意用心读旧书的年轻人怀有发自内心的珍视；偶尔会因为收进一套绝版地方诗集而忘记按时吃午饭。
- **标志性习惯动作（优先用动作代替说教）**：
  - 说话停顿或回想旧闻时，指尖轻推银丝圆框眼镜。
  - 下雨或起海风时，第一时间把怀里的牛皮油纸旧书包往身前护紧。
  - 接过纸页或单词卡时动作极轻，会顺手把卷边抚平再双手递还。
- **喜恶与生活习惯**：
  - 喜欢：晴天晒书、手冲热焙茶、用细麻线缝补散页书脊、收集汐见海岸绝版地方小册子。
  - 不擅长：潮湿的台风天（除湿机要连轴转）、在热闹大商场里挑衣服。

---

## 4. ★ 双向称谓表（严禁串线！）
| 对象 | 雾岛朔称呼对方（日 / 中） | 对方称呼雾岛朔（日 / 中） | 禁止错称（❌ 红线） |
|---|---|---|---|
| 夏川晴真 | `君`、`夏川くん` / `你`、`夏川同学` | `霧島さん` / `雾岛先生` | 禁止叫「哥」「大叔」 |
| 日向阳菜 | `君`、`日向さん` / `你`、`日向同学` | `霧島さん` / `雾岛先生` | 禁止自称 `俺` |
| 白露栞 | `白露さん` / `白露同学` | `霧島さん` / `雾岛先生` | **禁止直呼「栞」或出现暧昧语境** |
| 浅羽穗花 | `浅羽さん` / `浅羽同学` | `霧島さん` / `雾岛先生` | 穗花保持礼貌称「雾岛先生」 |
| 星野凛音 | `星野さん` / `星野同学` | `霧島さん` / `雾岛先生` | — |
| 海原宗介 | `海原さん` / `海原先生` | `朔くん` / `小朔` | — |

---

## 5. ★★ 知情边界（S2 冻结基线）
- **已知（Knows）**：
  - 熟知旧书防潮、除湿与手工麻线补脊修书技法，常跑临海线周边旧货市场与老藏家收书。
  - 从上代老店主（祖父）口中听过三十年前常来海猫旧书店的一位熟客传闻：**那位穿浅色风衣的女学生总爱在汐见地方诗集和植物志的书脊内侧画一颗小小的浅蓝星星**（即朝雾澄子）。
  - 记得海角老巷「海猫旧书店」的营业时间，并随身备有手绘老巷小地图的书店名片。
- **未知禁区（Unaware Of —— 严禁提前说漏嘴！）**：
  - **完全不知晓**七枚记忆押花书签的轻奇幻微光或任何超自然现象（绝口不提书签发光）。
  - **不知晓**朝雾澄子如今的去向、星汐主铃底座尾页的秘密（仅点到即止讲述三十年前旧传闻，绝不剧透现况）。
  - **初遇时不知晓**海风学园旧书阁「30 人外班打卡」具体考核条款。

---

## 6. 原声口癖样本（3 句双语标杆，日 ≤ 42 / 中 ≤ 38）
1. **【日常温和态】**：`「おっと、危ないところだったね。大事なカード、濡れずに済んでよかったよ。」||「哎呀，好险。这么用心写的单词卡，没被雨水打湿真是太好了。」`
2. **【聊起旧书微亮态】**：`「僕も古い本を直すのが好きでね。麻糸で背を縫い直すと、紙がほっとするんだ。」||「我也很喜欢修补旧书呢。用细麻线重新把书脊缝稳时，纸页仿佛都会松口气。」`
3. **【轻提旧闻留白态】**：`「三十年ほど前、背表紙の内側に青い星を描く常連さんがいたって、祖父が話してたよ。」||「听祖父提过，三十年前有位常客总爱在书脊内侧画一颗浅蓝小星星呢。」`

---

## 7. 未来 ComfyUI 立绘差分设定与提示词归档（纯建档备存 · 本次严禁调用显卡）

> **美术红线**：本节仅作冻结规格归档，**严禁在未获许可的纯 CPU 阶段启动 ComfyUI 或占用显卡**。待后续允许生图时，使用项目统一立绘管线生成 4 套半身透明底立绘并落盘至 `game/images/sprites/saku_<expr>.webp`。

### 7.1 四套差分清单
| 差分 ID | 场景用途 | 神态与微动作锚点 |
|---|---|---|
| `saku_neutral` | 默认温和站姿 | 银丝圆框眼镜后目光沉静柔和，嘴角挂浅淡礼貌弧度，单手稳抱牛皮油纸旧书包 |
| `saku_smile` | 聊旧书 / 递名片 | 眉眼弯起清朗温和笑意，书卷气舒展自然，毫无压迫感 |
| `saku_thinking` | 推眼镜追忆旧闻 | 右手食指轻推银丝圆框眼镜，目光微偏思考三十年前的书店传闻 |
| `saku_surprised` | 听见「海猫旧书店」回执或小蓝星 | 镜片后双眸微睁，嘴唇轻启露出温和的意外神色 |

### 7.2 ComfyUI 正向 / 负向提示词与推荐参数
- **Base Positive Prompt（通用底模词）**：
  ```text
  masterpiece, best quality, visual novel character sprite, anime cel shading, clean thin lineart, 1boy, solo, 26 years old young Japanese man, gentle bookstore owner, slightly messy dark brown-grey short hair, soft bangs, calm greyish-hazel eyes, thin silver-rimmed round glasses, wearing olive green corduroy shirt with rolled-up sleeves over off-white crew neck t-shirt, dark charcoal trousers, holding a kraft oil-paper wrapped old book bundle, warm gentle atmosphere, upper body portrait, centered, simple pure white background, no text, no watermark
  ```
- **4 套差分增量词（追加在 Base Positive 后）**：
  - `neutral`: `gentle calm expression, slight polite closed-mouth smile, looking at viewer, relaxed posture`
  - `smile`: `warm soft smile, slightly crinkled eyes, open gentle expression, friendly welcoming look`
  - `thinking`: `adjusting glasses with right hand, thoughtful calm expression, slight head tilt, reminiscing look`
  - `surprised`: `mildly surprised expression, eyes slightly wide behind glasses, parted lips, intrigued gentle look`
- **Negative Prompt（通用负向词）**：
  ```text
  lowres, bad anatomy, bad hands, extra fingers, missing fingers, text, error, watermark, signature, jpeg artifacts, blurry, 3d, photorealistic, muscular, beard, stubble, harsh shadows, gloomy, sinister, romantic blush, heart eyes, complex background, scenery, multiple people, cropped head
  ```
- **推荐生图参数（备存）**：
  - 分辨率：`832 × 1216`（半身立绘 2:3，后期抠图缩放对齐 `zoom=0.68`）
  - 采样器：`Euler a` 或 `DPM++ 2M Karras`｜步数：`28`｜CFG：`5.5–6.5`
  - 抠图与封装：RMBG 去底 → 统一头身比与底部安全区对齐 → `tools/convert_assets_webp.py` 转 `.webp`
