# 《汐见风铃与盛夏微光》玩家体验巡检

2026-12-21 16:46 至 16:54（北京时间）｜本地工作树 98a4939 含已有未提交修改｜游戏 1.0.5｜Ren’Py 8.5.3.26051504

最先处理桌面补丁、两集安装失败和备份恢复。前两项已经在隔离副本中稳定复现。备份的问题发生在导入后，界面说成功，运行中的数据却没有变。没有证据表明所有玩家都已丢档。

## 1　阻断启动与安装

### 01　桌面安装 1.0.5.2 后，脚本加载失败　已复现

从未打补丁的副本执行 lint 能生成报告。调用项目自己的 ota_apply_hotpatch_zip 安装 [清单](../ota/manifest.json#L713) 对应的 ui_patch_1.0.5.2.zip 后，连续两次重新加载都出现 8 处重复对白 ID，第二次退出码为 1。第一处为 enter_true_epilogue_78aa99a9，位于 game/script.rpy:168 与 game/_hotpatch/script.rpyc:168。

[桌面补丁目录](../game/ota_updater.rpy#L1136) 在游戏脚本扫描树内，补丁里又有同名脚本。引擎在 main.py:412 加载脚本，:488 才执行初始化节点。[回滚守卫](../game/ota_updater.rpy#L2563) 无法可靠处理初始化之前的错误。这里验证的是 Windows 项目结构，不能直接推断 Android 同样失败。

**建议先暂停桌面端这个补丁入口。** 将脚本切换和失败恢复提前到引擎加载前，避免两份脚本同时被扫描。验收应覆盖干净安装、升级、二次冷启动和坏包恢复，每次只能加载一份同名脚本。

### 02　第二周第 5、6 集安装必回滚　已复现

按本地清单逐个核对 ZIP 摘要，21 个均匹配，包内 episode.json 与对应源 JSON 内容一致。同一批 ZIP 调用 [本地安装入口](../game/ota_updater.rpy#L539)，无共享包和装齐三个可用共享包时均为 **19 成功、2 失败**。下载链在 [第 875 行](../game/ota_updater.rpy#L875) 调用相同解包校验逻辑。

| 剧集 | 实测首次报错 | 同集还缺什么 |
|---|---|---|
| [w02_ep05](../ota/source/w02_ep05.json#L314) | sfx_cat_meow | 第 651、2269 行的 sfx_window_creak、sfx_switch_click |
| [w02_ep06](../ota/source/w02_ep06.json#L1036) | sfx_town_ambience | 未发现其他根层音效缺失 |

[安装校验](../game/episode_player.rpy#L419) 遇到一个缺失音效即抛错，而[播放环节](../game/episode_player.rpy#L753)允许无声跳过。重试下载解决不了缺资源。优先补齐四项或更正引用，发布前对干净本体运行全清单安装，目标两种环境均为 21/21。若把环境音设为可选，也要保留缺失告警。

## 2　存档和续播

### 03　备份导入提示成功，当前收藏仍是导入前的值　已复现

在隔离目录按引擎压缩格式构造 persistent，收藏标记写为 before，使用项目导出，再将内存改为 after 并导入。提示“已恢复 1 个存档文件”，磁盘解压值为 before，内存仍为 after。直接执行原读取方式得到 invalid load key, 'x'。

[导入代码](../game/ota_updater.rpy#L1563) 将压缩文件直接交给反序列化函数，异常被忽略。SDK persistent.py:218–249 先解压并检查签名，再反序列化。旧内存若重新保存，可能覆盖刚恢复的内容。未测试跨设备签名和真实玩家存档。

建议用引擎正式读取路径预检整个备份，验证成功后再替换，保留原档，失败时逐项提示。验收需在导入当下、退出重进后各检查收藏、通关、追更断点和普通存档。

### 04　分支中途退出，续播退回选择题　已复现

用第一集 [c003](../ota/source/s2_ep01.json#L1081) 的首选项执行真实播放器逻辑，以测试替身选第一项、记录台词并跳过动画。6 句分支对白期间，断点一直是 c003，好感快照一直为空，执行后阳菜好感已加 1。恢复函数按此 ID 匹配到选项本身。影响窗口持续到下一条主层断点。

[子分支关闭进度跟踪](../game/episode_player.rpy#L851)，[定位函数](../game/episode_player.rpy#L493) 只查顶层。21 包内共有 41 个选择节点，所有可选路径合计含 560 句嵌套对白，并非一次游玩全部经过。建议存选项路径、子步骤 ID 与已结算好感，逐句退出重进验证不重选、不重复加分。

### 05　分支结束后续播，历史和画面可能与退出前不同　代码确认

[历史恢复](../game/episode_player.rpy#L621) 只回填顶层 say，且已有历史时整体跳过。[画面恢复](../game/episode_player.rpy#L512) 也只遍历顶层。嵌套路径中另有 202 次显示、27 次隐藏和一次背景切换。后续没有重新布景时可能沿用旧表情。与 04 共用已选路径，比较续播前后的最近对白、背景、站位和表情。

### 06　追更操作可能覆盖本篇专用检查点　高风险，未做真实读档

[存档函数](../game/options.rpy#L165) 固定写 1-1，没有区分本篇与追更。[历史、快存、设置](../game/screens.rpy#L376)、[选项](../game/screens.rpy#L492) 和[加好感](../game/definitions.rpy#L301) 都会调用它。[主菜单](../game/definitions.rpy#L363) 又以时间比较决定读哪个进度。追更中打开设置，可能让 1-1 晚于专用断点，改变“继续”的去向。不能据此认定普通手动存档损坏。

建议隔离本篇槽位。验收从本篇进入追更、选分支、打开设置、回主菜单，再分别恢复两条进度，确认各自停在预期行。

## 3　追更列表与收藏

### 07　前两周交错排列，出现两个“第 1 集”　已复现

[清单](../ota/manifest.json#L15) 前四条在真实目录函数中显示为第 1、1、2、2 集，对应 9 月 2、16、3、22 日。前两周各用 1 至 7，第三周从 8 开始。[卡片](../game/screens.rpy#L2308) 直接使用季集号，[目录](../game/ota_updater.rpy#L970) 保留输入顺序。建议保持旧 ID 以兼容存档，按明确的周次和周内集号排序并显示，筛选月份后仍应按时间递增。

### 08　清理已看缓存后，手账倒退、已看集重新报新　已复现

隔离账号只标记第一周前 6 集已看，未通关个人线。调用[清理已看缓存](../game/ota_updater.rpy#L403) 前后结果如下。

| 指标 | 清理前 | 清理后 |
|---|---:|---:|
| 底层已看标记 | 6 | 6 |
| 目录显示已看 | 6 | 0 |
| 主菜单新内容 | 15 | 21 |
| 手账印章 | 3 | 2 |
| 手账月份 | 9 月 | 8 月 |

[目录](../game/ota_updater.rpy#L1002) 把已看状态绑定到本地文件，[角标](../game/ota_updater.rpy#L1011) 把所有未安装项都算入更新，[手账](../game/ota_updater.rpy#L2334) 再读取目录。建议将已看、已安装、有新版本分开计算，清理后只改变占用和重下按钮。

### 09　收藏提前解锁，条件与提示不一致　已复现

未看第一集，仅写入 watched=False 的安装记录，第一枚书签即显示已解锁。[判断](../game/ota_updater.rpy#L2337) 只要有安装记录便成立，第二枚同理。另一个例子是只看 6 集 9 月内容，就满足[冬季印章](../game/ota_updater.rpy#L2368)的数量门槛。建议按明确的完成事件或季节标识判断，保留已取得的收藏。

## 4　更新、演出与设置

### 10　未重启就能把热补丁标为验证成功　已复现状态转换

安装后调用主线程轮询，再执行[主菜单和追更页的显示回调](../game/screens.rpy#L2103)。启动次数仍为 0，pending_verify 已由真变假，ready_restart 仍为真，界面却提示“已验证生效”。[验证函数](../game/ota_updater.rpy#L1259) 没区分安装所在进程和新启动进程。建议下一次冷启动确认实际加载版本且首页成功显示后才解除保护。

### 11　安装补丁中断可能留下混合版本　代码确认

[替换过程](../game/ota_updater.rpy#L1329) 先移除旧文件，再逐个移动新文件，失败后清理暂存区。没有整包旧版本可供恢复。建议按版本独立存放，完整校验后一次切换，下一次启动成功再淘汰旧版。未对真实设备模拟断电。

### 12　部分配角有内置图片却不显示　解析器实测

对 21 集根层 show 指令调用[立绘解析器](../game/episode_player.rpy#L315)。不装共享包时返回空 57 次，涉及神崎、雾岛、美咲和琴叶。内置目录有多张对应图片，但[显式注册](../game/definitions.rpy#L585)主要覆盖四位女主，加载器要求匹配角色与表情的双段图像名。装齐共享包后还剩 [off_glasses_reading](../ota/source/w02_ep04.json#L1136) 和 [happy_scoop](../ota/source/w02_ep06.json#L647) 两处。后一集还受 02 阻断。

返回空时 show 被跳过，可能不出人或保留旧表情。建议先使用本体已有图片，再回退同角色基础立绘。以上是指令计数，非独立缺图数，未逐画面目检。

### 13　睡眠定时依赖音乐盒页面　代码确认

[计时器](../game/screens.rpy#L1567) 只在音乐盒界面存在，[状态](../game/definitions.rpy#L403) 只存分钟数。切到别页后计时器消失，重新打开会从头计时。建议保存截止时刻并由常驻逻辑执行，或明确限定只在音乐盒内有效。未实等 30 分钟。

### 14　无更新信息也会显示“已是最新”　代码确认

[更新判断](../game/ota_updater.rpy#L264) 在没有可比较版本时返回假，[界面](../game/screens.rpy#L2696) 直接显示已是最新。首次离线、检查失败和确认最新版应分别提示，缓存结果应标明时间。

## 检查记录和边界

- 使用本地 SDK 安装包解出的隔离副本。现有 SDK 启动时报 encodings 和 __future__ 缺失，未改动原安装。关闭自动联网，将存档指向测试目录。项目原有 game/ota_updater.rpy 工作树修改已保留。
- tools/test_save_compat.py 通过 6/6，覆盖旧格式迁移等，不代表备份导入通过。tools/test_long_lines.py --top 100 在手机布局、1.40 倍字号下 100/100 通过，最高 195/256 像素。没有以此推断所有手机都不遮挡。
- 执行默认变量初始化后，对主菜单、存读档、历史、画册、音盒、帮助、关于、设置三页、手账五页及追更四页做界面构建检查，20 种状态均未抛错。未做真实触摸与帧率测试。
- 无补丁 lint 有 80 条不可播放的语音路径和两条内置变量重名警告。当前配音包仍标为 coming_soon，且有缺音跳过逻辑，因此没有将配音缺口拆成 80 个故障。旧 errors.txt 里的第 109 行语法错误未在干净副本重现。
- 未连接线上发布源，未测试真实弱网、Android 安装与后台恢复、跨机签名、本篇全流程或所有分支组合。上述结论针对本地清单与工作树，不能推断线上 APK 一定相同。

**修复顺序**　先处理 01、02、03、10，再修 04 至 09，最后处理剩余体验项。修复后建议将桌面补丁二次启动、全清单安装、备份往返、分支续播和清缓存前后对照作为每次发布的回归检查。

---

## 复检与修复闭环（2026-12-21 17:12）

已对上述 **全部 14 项缺陷** 及 **2 项额外复查发现的遗漏项** 完成代码修复与真机引擎（Ren'Py 8.5.3）隔离沙箱回归验证，并沉淀永久回归脚本 [test_player_experience_regression.py](../tools/test_player_experience_regression.py)：

| 编号 | 修复摘要 | 改动位置 | 实测结果 |
|---|---|---|---|
| **01** | 新增 [00_hotpatch_guard.rpy](../game/00_hotpatch_guard.rpy)（`priority=2` + `python early`）在 `Script.load_script()` 扫描 `priority=3` 的 `_hotpatch/*` 之前拦截 `script_filter` 并清空遗留 `game/_hotpatch/`；桌面端同时停用新增热补丁入口 | `game/00_hotpatch_guard.rpy`、`game/ota_updater.rpy`、`game/screens.rpy` | PASS（预置原版 1.0.5.2 至 `game/_hotpatch/` 后连续两次真实冷启动 `lint` 均 `exit=0`、0 重复 ID、首次即清空目录） |
| **02** | `_ota_load_audio_source()` 新增优雅降级别名表（覆盖 `w02_ep05`/`w02_ep06` 的 4 项 SFX 及 `w04–w05` 新增音频别名），真实音频落盘后自动优先使用 | `game/episode_player.rpy` | PASS（无共享包环境下 **21/21** 全部安装并校验通过） |
| **03** | `ota_import_saves_backup()` 改用引擎官方 `renpy.persistent.load()` 与 `.save` zip 预检，验证通过后再原子替换并全量同步内存 `persistent` + 坏包零破坏原档 | `game/ota_updater.rpy` | PASS（导入后内存与磁盘即时一致，坏包预检拒绝且原档完好） |
| **04 & 05** | 持久化 `choice_history` 与嵌套 `branch_path`，分支内逐句落盘；新增统一展开器 `_ota_collect_executed_prefix()` 供画面/历史/好感回放共用 | `game/episode_player.rpy` | PASS（`s2_ep01` `c003` 分支中途退出续播不重选、不重复加分、历史与画面完整还原） |
| **06** | 新增 `ota_in_episode` 运行态标记，`save_latest_checkpoint()` 在追更游玩期间严格跳过写 `1-1` 与刷新 `main_checkpoint_time` | `game/options.rpy`、`game/episode_player.rpy` | PASS（追更内操作不覆盖本篇检查点） |
| **07** | 客户端 `ota_get_catalog()` 按周次/集号排序，徽章改为 `第 X 周 · 第 Y 集`，并同步整理 `ota/manifest.json` 顺序（保留旧 ID 兼容存档） | `game/ota_updater.rpy`、`ota/manifest.json` | PASS（21 集与按月筛选均严格按时间递增，无重复第 1 集） |
| **08** | 新增 `ota_is_episode_watched()` 将已看状态与本地缓存文件解耦；清缓存后目录已看、角标计数与手账进度均不倒退，卡片显示“已释放空间 / 重新下载” | `game/ota_updater.rpy`、`game/screens.rpy` | PASS（清缓存前后已看=6/6、角标不变、手账月份/印章不倒退） |
| **09** | 书签 1/2 严格按已观看（或 CG 解锁）判断，冬季印章按通关 2 线或观看冬季月份（12/01/02 月）判断，并持久化已取得收藏防止丢失 | `game/ota_updater.rpy`、`game/definitions.rpy` | PASS（仅安装未看不再提前解锁，6 集 9 月内容不再误解锁冬季印章） |
| **10 & 11** | `ota_hotpatch_mark_verified()` 强制要求下一次冷启动（`boot_attempts >= 1` 且非本会话安装）；`ota_apply_hotpatch_zip()` 先备份旧版至 `ui_hotpatch.backup` 再 `os.replace`，中断自动还原旧版 | `game/ota_updater.rpy` | PASS（同进程不误验，冷重启后才解除保护，模拟 IO 中断完整还原旧版） |
| **12** | 自动注册本体 `saku`/`nagisa`/`misaki` 内置立绘及 `nagisa off_glasses_reading -> off_glasses_fluster` 别名；`_ota_resolve_sprite()` 支持直接加载本体实图并按角色默认立绘回退 | `game/definitions.rpy`、`game/episode_player.rpy` | PASS（21 集非 `kotoha` 空返回 **57 → 0**，仅剩尚未作图的 `kotoha` 1 处） |
| **13** | 睡眠定时改为保存截止时间戳 `music_sleep_deadline`，由全局常驻叠层 `night_eye_care_overlay` 轮询触发淡出 | `game/definitions.rpy`、`game/screens.rpy` | PASS（切页不失效，到期自动淡出并清零） |
| **14** | `ota_get_apk_info()` / `ota_get_hotpatch_info()` 返回明确 `check_state`（`unchecked`/`error`/`up_to_date`/`has_update`/`unsupported`），区分缓存结果时间 | `game/ota_updater.rpy`、`game/screens.rpy` | PASS（三态清晰区分，无信息不再误报“已是最新”） |
| **额外遗漏 A** | Ren'Py lint 检出 `default _last_say_who` / `_last_say_what` 覆盖引擎内置变量，重命名为 `shiomi_last_say_who` / `shiomi_last_say_what` | `game/definitions.rpy`、`game/screens.rpy` | PASS（Ren'Py 8.5.3 `lint` 0 错误、0 内置变量冲突警告） |
| **额外遗漏 B** | 同步补齐 `W04–W05` 音频/背景别名（`school_gate_day -> school_gate_morning` 等）及 `10.19` 点分日期排序正则 | `game/episode_player.rpy`、`game/ota_updater.rpy` | PASS（已纳入回归检查） |

**回归测试汇总**：
- `python tools/test_player_experience_regression.py`：**12 PASS / 0 FAIL**（含 `01b_遗留1.0.5.2桌面热补丁真实双次冷启动`）
- `python tools/test_save_compat.py`：**6 PASS / 0 FAIL**
- `python tools/test_long_lines.py --top 100`：**100 PASS / 0 FAIL**（最高 195px / 256px）
- Ren'Py 8.5.3 `lint`：**0 错误 / 0 内置变量冲突警告**（仅余预期 `coming_soon` 配音路径提示）
