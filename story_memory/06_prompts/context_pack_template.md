# 单集写作标准上下文包模板（Context Pack Template）

> **设计目标**：坚决杜绝“把 60 万字历史全塞进上下文导致贵且忘设定”。每次开写新集，只需按本模板拼装约 **8K–12K Token** 的高纯度真值包，即可实现零 OOC、零剧透、零时间线断层！

---

## 一、五步流水线按需装包对照表

| 流水线阶段 | 必装文件清单（只装最小必要集！） | 严禁装入 |
|---|---|---|
| **01 编剧（Plotter）** | ① `06_prompts/01_plotter.md`<br>② `01_frozen/arcs.md`（仅当前卷切片）<br>③ `01_frozen/world.md`<br>④ `02_state/timeline.yaml` + `threads.yaml` + `characters.yaml`<br>⑤ `04_scripts/_recap/latest_recap.md` | 不装 `01_frozen/truth.md` 之外的旧正文；不需要整部 S1 剧本 |
| **02 连续性审查（Checker）** | ① `06_prompts/02_continuity_checker.md`<br>② 待审 `03_skeleton/volX/EXX_beat_sheet.yaml`<br>③ `01_frozen/world.md` + `truth.md` + `arcs.md`<br>④ `02_state/{timeline,characters,threads,relations}.yaml` | 不装无关历史剧集正文 |
| **03 写手（Writer）** | ① `06_prompts/03_writer.md`<br>② 已过审的 `03_skeleton/volX/EXX_beat_sheet.yaml`<br>③ `01_frozen/style.md`<br>④ **仅本集出场角色**的 `01_frozen/characters/*.md`<br>⑤ `02_state/relations.yaml` + `04_scripts/_recap/latest_recap.md`<br>⑥ 上一集最后 30 行（确保情绪与语感无缝咬合） | ❌ **绝不把 `01_frozen/truth.md` 塞给写手**（防写手手滑剧透！） |
| **04 二审（OOC Reviewer）** | ① `06_prompts/04_ooc_reviewer.md`<br>② 待审 `ota/source/s2_epXX.json`<br>③ `01_frozen/style.md` + 本集出场角色卡<br>④ `02_state/relations.yaml` + `characters.yaml`（`unaware_of` 核验）<br>⑤ `check.py` & `wordcount.py` 实跑输出日志 | — |
| **05 状态员（State Clerk）** | ① `06_prompts/05_state_clerk.md`<br>② 定稿 `ota/source/s2_epXX.json`<br>③ 当前全部 `02_state/{timeline,characters,threads,relations}.yaml` | 不需要角色卡与文风指南 |

---

## 二、标准开写任务单填写模板（复制即用）

```markdown
### 本集生产任务单
- **目标集号**：Vol.<X> · S2 EP.<XX>（ID: `s2_epXX`）
- **当前阶段**：[01 编剧 / 02 连续性审查 / 03 写手 / 04 OOC二审 / 05 状态员]
- **本集标题**：《...》
- **故事内日期与季节**：<MM.DD>｜<季节着装>
- **主打角色（Spotlight）**：<char_ids>
- **字数与红线**：玩家可见中文 `4,930–6,670` 字（目标 ~5,800 字）；日 ≤ 42 / 中 ≤ 38 / 选项 ≤ 26；地名统一 `汐見`
- **本集唯一核心小物**：<1 个具体生活/读书小物>
- **本集伏笔配额（严格 0.25 格）**：<thread_id>（<当前进度> → <目标进度>）
- **绝对禁止触碰的剧透红线**：<从 characters.yaml unaware_of 摘出 3 条最高危项>
```
