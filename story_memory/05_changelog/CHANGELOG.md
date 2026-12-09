# 冻结层变更台账（Frozen Layer CHANGELOG）

> **管理铁律**：凡对 `story_memory/01_frozen/` 下任意文件（世界观、核心真相、四卷总纲、文风规范、角色登记卡）做出修订，**必须当日在此登记变更编号、日期、原因、影响范围与同步更新的 `02_state` 文件**。无记录禁止私改冻结层！

---

## [v1.0.0] - 2026-12-08 · 建库基线冻结（Initial Baseline）

- **操作人**：长周期视觉小说故事记忆系统架构师
- **变更类型**：初始建库（Baseline Freeze）
- **纳入真值来源**：
  - `docs/STORY_BIBLE.md`（S1 盛夏旧玻璃花房与心响三铁律）
  - `docs/CHARACTERS.md`（四女主 + 男主 + 黄金配角外观与防变脸锚点）
  - `docs/STORY_QA_AND_FORESHADOWING.md`（S1 质检教训 + F01–F10 跨季伏笔 + 12 颗读书恋爱糖配方）
  - `docs/ONE_YEAR_SERIALIZED_ROADMAP.md`（2026.12 → 2027.12 考研陪伴全年节律与终章）
  - `ota/source/s2_ep01.json`（S2 EP.01 实发剧情真值）
- **冻结核心口径**：
  1. 连载规模锁定 **4 卷 × 26 集 = 104 集**，每周 2 更 × 52 周，单集目标 **~5,800 中文字（4,930–6,670 合法区间）**，全年约 **60 万字**；
  2. 双语排版红线锁定 **日 ≤ 42 / 中 ≤ 38 / 选项 ≤ 26**，全局地名汉字统一 **`汐見`**（仅 `潮風坂`、`潮風商店街`、`潮見丘神社` 例外）；
  3. 锁定全员双向称谓矩阵、知情边界 `unaware_of`、三十年前夏川凪/白露澄/宗介/朝雾澄子真相与七枚押花书签总账；
  4. 初始化 `02_state/*.yaml` 至 S2 EP.01（故事内日期 `09.02`）定稿后状态，并产出于下次可直接开写的 `03_skeleton/vol1/E02_beat_sheet.yaml` 12-beat 施工骨架。
- **影响范围**：全库基线建立，无历史脚本破坏。

---

## [v1.1.0] - 2026-12-09 · 汐见世界时间日历与按月归档升级（World Calendar & Monthly Archiving）

- **操作人**：汐见世界时间与按月剧情架构师
- **变更类型**：冻结层新增（Frozen Calendar）+ 状态层/工具链兼容升级
- **变更明细**：
  1. 新增 `story_memory/01_frozen/world_calendar.md`：锁定 `2026-08`（盛夏风铃本体）→ `2027-12`（冬海考研之约）共 17 个自然月的汐见町完整故事内日历、5 位主角生日（对齐 `docs/CHARACTERS.md`）、校园日程/考试/节日、统一季节着装防穿帮规范与每月 ~6–8 集配额；
  2. 同步升级 `story_memory/02_state/timeline.yaml`：新增 `story_year`、`story_month`、`month_label`、`weather`、`season_outfit` 字段，并建立 `03_skeleton/2026-09/` 与 `04_scripts/2026-09/` 按月归档目录（完全保留 `vol1/` 兼容）；
  3. 同步升级 `story_memory/07_tools/check.py`：兼容按月目录扫描，新增 `month` (`YYYY-MM`) 与 `story_date` 格式合法性校验。
- **影响范围**：全库新增按月维度索引，既有 `vol1/` 与已发 `s2_ep01` / `s2_ep02` zip 包体零破坏。
