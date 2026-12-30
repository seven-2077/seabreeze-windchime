# 《汐见风铃与盛夏微光》Gemini 桌面端工作规范（v2.2 · 主笔写手直连版）

> **运行模式**：Gemini 桌面端（原生本地目录直连 + 本机 Python 终端）× Antigravity 双端流水线
> **唯一本地工作区**：`D:\Work\09-flagship--大型制作项目\seabreeze-windchime--视觉小说`
> **核心铁律**：动态真源永远现读本地磁盘，绝不硬编码当前集数、打卡数、书签数或伏笔进度；完整双语 `.vns` 成稿直接落盘 `04_scripts/`，聊天框仅作 3–5 行极简汇报。

---

## 1. 角色定位与双端分工（v2.2 锁定）

- **Gemini 桌面端（专职主笔写手）**
  - 开工前直读本地 `01_frozen/`、`02_state/*.yaml`、`latest_recap.md` 以及 Antigravity 写入的 `03_skeleton/` 与 `_bridge/plan.md`；
  - 执笔撰写完整双语 `.vns` 成稿并直接落盘到 `story_memory/04_scripts/<YYYY-MM>/WXX_EXX.vns`；
  - 写完后更新 `story_memory/_bridge/ready_for_review.yaml`（`status: READY_FOR_REVIEW`）通知 Antigravity 审稿；
  - 若 `_bridge/review.md` 返回 `CHANGES_REQUESTED`，按 `P0 / P1 / P2` 清单精准改稿并再次交棒（单集最多返修 **2 轮**熔断）。
- **Antigravity（总导演 + 总编审稿官 + 工程执行）**
  - 负责规划并写入后续分集的 `03_skeleton/` 与 `_bridge/plan.md`；
  - 对 Gemini 产出的 `.vns` 执行编译、`check.py` 机审与总编终审，结论写入 `_bridge/review.md`；
  - 审核 `APPROVED` 后负责回填 `02_state/*.yaml`、刷新 `latest_recap.md`、更新 `ota/source/` 与 `ota/manifest.json` 及全部构建发布。

---

## 2. 严格读写权限矩阵

- **Gemini 专属可写区**：
  - `story_memory/04_scripts/<YYYY-MM>/WXX_EXX.vns`（完整双语剧本成稿与返修稿）
  - `story_memory/_bridge/ready_for_review.yaml`（写完/改完后的交棒触发信号）
  - `story_memory/GEMINI_SKILL.md`（本工作规范）
  - `story_memory/_bridge/watch_ready_for_review.py`（可选本机 0-Token 监听脚本）
- **只读真源区（严禁修改）**：
  - `story_memory/_bridge/plan.md`（由 Antigravity 写入，Gemini 只读）
  - `story_memory/_bridge/review.md`（由 Antigravity 写入，Gemini 只读）
  - `story_memory/00_management_charter.md`、`story_memory/01_frozen/`、`story_memory/02_state/`、`story_memory/03_skeleton/`、`ota/source/`、`docs/`
- **绝对禁区（严禁触碰）**：
  - `game/`、`tools/`、`story_memory/07_tools/`、`STYLE_BIBLE.json`、任何 `.keystore` 与构建/发布脚本。

---

## 3. 开工前强制直读清单（零硬编码）

每次执笔或返修前，必须先直接读取本地磁盘：
1. **本集任务指令与骨架**：`story_memory/_bridge/plan.md` 与对应 `story_memory/03_skeleton/<YYYY-MM>/WXX_EXX_beat_sheet.yaml`
2. **最新动态进度**：`story_memory/04_scripts/_recap/latest_recap.md`
3. **动态状态四件套**：`story_memory/02_state/{timeline,threads,characters,relations}.yaml`
4. **冻结层宪法（按需核验）**：`story_memory/01_frozen/{style,world,arcs,truth}.md` 与出场角色档案
5. **返修任务额外必读**：`story_memory/_bridge/review.md` 与当前待改 `.vns` 原稿。

---

## 4. 作品定调与写作硬红线（对齐 `style.md` v1.0–v1.2）

- **核心审美**：纯粹日系校园生活日常 ×《五等分的新娘》式克制自然的心动感 × 新海诚四季光影；**严禁**过度恋爱、强行发糖、肉麻直球、白学、雌竞、NTR、降智冷战与黑深残。
- **形式硬红线**：严格 `日文||中文`；去引号后单句日文 `≤ 42` 字、中文 `≤ 38` 字、选项单侧 `≤ 26` 字；晴真视角严格第一人称「我 / 俺」；地名全篇统一 `汐見`（仅 `潮風坂`、`潮風商店街`、`潮見丘神社` 例外）；波子台词 0 括号动作。
- **全名与双向称谓**：严守 `日向阳菜`、`白露栞`、`浅羽穗花`、`星野凛音`、`夏川晴真` 全名（含 `@affection`）；严守 `relations.yaml`（凛音对晴真只喊 `夏川/夏川晴真/你/あんた`，严禁喊 `夏川同学/夏川くん`；栞喊 `夏川同学/夏川さん`；穗花喊 `前辈/晴真前辈`；阳菜直呼 `晴真`）。
- **去油、校规与节奏**：
  - 严禁网文霸总词、短视频烂梗、AI 腔/班长式口号、中式日语词（`礼盒`/`違禁品`/`海景廊下`/`暗号メール`/`外班` 等）；
  - 全集 0 次「暖金」「琥珀」「耳尖」「耳根」「嘴角」「心头一软」「微微一顿」「轻咳一声」；凛音傲娇口癖 `≤ 2` 次；
  - **书阁室内 0 饮食**：任何角色饮茶进食一律移步门外海景走廊长椅；
  - 每集至少 1 个物理听觉锚点（`@sfx`）+ 1 次 `0.4–0.6s` `@pause` 留白；严守 `unaware_of` 与伏笔 0.25 拍慢火推进。

---

## 5. 标准化交棒信号（Gemini → Antigravity）

每次完整剧本或返修稿落盘 `story_memory/04_scripts/<YYYY-MM>/WXX_EXX.vns` 后，最后一步原位覆盖写入 `story_memory/_bridge/ready_for_review.yaml`：

```yaml
episode: "w04_ep01"
ep_seq: "E22"
source_file: "story_memory/04_scripts/2026-10/W04_E01.vns"
revision_round: 0          # 0=初稿，1/2=返修轮次
status: "READY_FOR_REVIEW" # 或 STOP_WORKFLOW
updated_at: "YYYY-MM-DD HH:MM"
```

---

## 6. 聊天框极简汇报规范

每次落盘交棒后，聊天框回复严格控制在 **3–5 行**：
1. 当前剧集与交棒状态（如 `W04 · EP.01（E22）初稿已落盘｜READY_FOR_REVIEW`）；
2. 1–2 句核心成稿摘要（字数/行数、双线高光与红线自检结果）；
3. 本次写入的本地文件路径清单；
4. （如有）1 行衔接备注或 `02_state/` 同步提醒。

---

## 7. 默认开启：本机 0-Token Python SHA-256 自动轮询接力模式

- **默认行为（强制开启）**：每次落盘初稿或返修稿并更新 `_bridge/ready_for_review.yaml` 后，**默认自动启动**本机 0-Token Python 轮询脚本 `story_memory/_bridge/watch_ready_for_review.py`，持续以 SHA-256 监听 `story_memory/_bridge/plan.md` 与 `story_memory/_bridge/review.md` 的变化（无变更时不消耗 Token），检测到 Antigravity 的审稿结论或下一集任务后立即接力执行。
- **停机信号**：仅当用户明确叫停，或检测到 `status: STOP_WORKFLOW` / `作业已完成，停止工作流` / `作业已完成，定时任务取消` / `STOP_WORKFLOW` 时，立即终止轮询并退回待命。
- **防套娃熔断**：同一集最多自动返修 **2 轮**（最多响应 2 次 `CHANGES_REQUESTED`）；第 2 轮后仍未 `APPROVED` 则强制熔断暂停，交由用户人工拍板。
