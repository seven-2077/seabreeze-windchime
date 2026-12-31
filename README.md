# 《汐见风铃与盛夏微光》（汐見風鈴と真夏の微光）

**1.1.0 连续阅读版 · 本地试读**　Ren'Py 8.5.3。Windows 和 Android 已有独立的离线试读包，正式版尚未发布。保留原来的海滨拼贴、日中双语、四档字号、本篇路线和手动档。

[Windows 试读包](output/Shiomi-1.1.0-bebfb36809-windows-preview.zip)　[安卓试读包](output/Shiomi-1.1.0-1798368167-preview.apk)　[交付说明、截图与实测结果](output/continuous-reading-release--连续阅读交付与升级验收.md)　[原架构方案](output/reading-blueprint--汐见风铃连续阅读架构定稿.md)

[原版首页](verification/original-style/before/home.png)　[复原首页](verification/original-style/after/home.png)　[六格读档](verification/original-style/after/load.png)　[正文和快捷栏](verification/original-style/after/dialogue.png)

**老玩家请保留原安装。** 这两份试读包单独保存进度。看不到正式版的旧进度属于预期行为。正式安卓升级须沿用原包名及兼容签名，构建号须高于已发行版本。请直接覆盖安装，避免卸载或清除数据。

### 原作的内容记录

- **连载实时进度（2026-12-31）**：**已推进至 Vol.2 `W07 · EP.07`（E49 · 2026-12-13 初雪坡道暖冬茶话会 · 第六枚记忆书签「金木犀」苏醒 & 发现未拆浅蓝冬至来信）**｜Vol.1 `26/26` 集圆满收官，Vol.2 `23/26` 集｜全项目玩家可见中文字数 **422,414 字**（S1 本体 `21,239` + 连载 `401,175`）｜汐见书阁已永久保留｜记忆押花书签 **`6 / 7`**（秋樱、向日葵、雨燕蓝花、夜星紫罗兰、海雾白铃、金木犀）｜`M02` 推进至 `3/4`
- **AI / 协作者真值入口**：读取最新剧情状态请优先查阅 `story_memory/02_state/timeline.yaml`、`story_memory/02_state/threads.yaml` 与自动生成的 `story_memory/04_scripts/_recap/latest_recap.md`（每完成两周剧情提交后同步刷新本节）

## 1. 试读

- Windows 解压到新目录，双击 `ShiomiWindchime.exe`。请保留同目录的游戏文件。首次运行无需安装 SDK。
- Android 安装「汐见试读」。使用独立包名 `com.shiomi.seabreezewindchime.preview`。安卓正式版包名仍为 `com.shiomi.seabreezewindchime`。
- 初次阅读点「开启盛夏」。往后点「续写夏风」，会接上本篇或连载。没有下一集可直接读时，先显示阅读位置，由你决定是否重温或下载。已有共通篇进度时，重新开始会先询问。
- 「拾光记忆」直接打开原来的六格明信片。右上角的「续读记录」可切换本篇与连载、回到其他线路。跳读会进入试读，已看集可以回顾，两者都保留正式选择。
- 点「追更更新」进入追更剧场，查看月份、未读和版本状态。首次已包含 35 集与 3 组扩展美术。可选配音没有就绪时照常阅读。睡眠定时跨页保留。
- 官方续集目录仍待部署。离线时只说明本机读到哪一集。完成一次有效同步后才会提示已追至最新。

界面以 1.0.6 的海滨拼贴为准。架构方案中的首页示意仅帮助理解续读逻辑。调整播放或存档后，可用 `python -B tools/test_original_style.py` 检查原图、排版和入口，再对照上方截图。

## 2. 进度与兼容

| 文件 | 负责内容 |
| --- | --- |
| [01_reading.rpy](game/01_reading.rpy) · [runtime.py](game/python-packages/shiomi/runtime.py) | 启动保护、来源选择、迁移、会话和自动恢复 |
| [ledger.py](game/python-packages/shiomi/ledger.py) | 两代阅读记录、旧数据快照及导入事务 |
| [02_reading_main.rpy](game/02_reading_main.rpy) · [mainstory.py](game/python-packages/shiomi/mainstory.py) | 本篇每线保存，核对现场，识别旧章 |
| [episode_player.rpy](game/episode_player.rpy) · [content.py](game/python-packages/shiomi/content.py) | 剧集分支、历史、好感结算及改稿后的定位 |
| [03_reading_ui.rpy](game/03_reading_ui.rpy) · [screens.rpy](game/screens.rpy) | 首页、拾光记忆、追更剧场、前情、片尾和备份 |
| [ota_updater.rpy](game/ota_updater.rpy) · [library.py](game/python-packages/shiomi/library.py) | 更新、内容缓存、按版本选择资源、安装与回退 |

安卓另存阅读记录的入口在「拾光记忆」右上角的「存档备份」。本机完整备份会随应用数据一起清除。换机或重装前，建议另存一份阅读文件到系统的「下载」目录。取回时核对本机与文件的位置，再确认恢复。文件保留本篇章首、连载分支、好感和已解锁收藏，原生手动档、摘录和设置仍归本机保管。

本篇保留原 Ren'Py 档和手动槽。同一构建尽量恢复到原句。旧包或重编后不能安全复用现场时，先提示将回到哪一章，由玩家确认。无法确认位置时保留原件。连载按稳定步骤和选项恢复。已经结算的选择不会在回顾里再次计分。

引擎持久数据兼容格式 0 至 4，新阅读记录格式为 1。首次迁移前保留旧记录，检测到高版本、两份进度均损坏或无法安全迁移时暂停写入。清缓存不清阅读记录。导出文件名为 `shiomi_saves_backup.zip`，只导入自己可信的备份。不要依赖应用目录在卸载后继续存在。暂不提供账户云存档。阅读文件可手动转移，跨实体设备的表现仍待验证。

## 3. 本地制作和续集准备

以下命令在项目根目录执行。使用 Python 3 和已安装的 Ren'Py 8.5.3，环境变量 `RENPY_SDK` 指向 SDK。首次取得源码后先生成离线内容。构建脚本会在临时副本中独立生成同一份底本。

```powershell
python -B tools/build_reading_content.py --base game/reading_base --publish-dir ota/v2
python -B tools/publish_episode.py --reader --all --dry-run
python -B tools/ship_ep.py s2_ep01 --reader --dry-run
```

目录的长期身份由 [reading_contract.json](ota/reading_contract.json) 保存，已经完成首次冻结。不要重新初始化。新稿先准备 `ota/source/<集ID>.json`。用 `publish_episode.py <集ID> --reader --dry-run` 审核，然后去掉 `--dry-run` 在本地准备新版目录。番外加 `--extra`，撤回加 `--withdraw`。保留原 ID，正篇只在末尾追加。先发布内容，验完再发布完整目录。所有 `--reader` 操作均不自动上传。旧版发布工具在不带此选项时走另一套流程。

## 4. 构建

```powershell
python -B tools/build_windows.py
python -B tools/build_android_apk.py --dry-run
python -B tools/build_android_apk.py
```

两个脚本默认生成试读包，输出到 `output/`。Android 需 JDK 21、RAPT、Android SDK Platform 36 和 Build Tools 35.0.0。多次构建试读 APK 需要沿用同一个独立的 `--preview-home` 环境才能做覆盖测试。正式版另外审核身份和发布授权。正式 Windows 存档标识保留 `ShiomiWindchime-1768001`，试读版为 `ShiomiWindchime-preview`。请勿在同一游戏目录混解两个渠道。

## 5. 验证记录

2026-12-27（UTC+8），Windows 11，Ren’Py 8.5.3。原界面恢复后逐项重跑，随后单独复测安卓音频调度和系统文件页。按每个脚本自己的检查单位分别计数。

| 运行命令 | 通过 | 检查内容 |
| --- | ---: | --- |
| `python -B tools/test_original_style.py` | 3/3 | 海滨拼贴、原框架和明信片入口 |
| `python -B tools/test_ui_screens_health.py` | 9/9 | 常用界面、手账和追更分页 |
| `python -B tools/test_long_lines.py --top 100` | 100/100 | 1.40 倍字号长句，最高 195 / 256 像素 |
| `python -B tools/test_player_experience_regression.py` | 27/27 | 体验、回退、连载与旧补丁隔离 |
| `python -B tools/test_save_compat.py` | 6/6 | 旧进度及设置的兼容 |
| `python -B tools/test_reader_runtime.py` | 17/17 | 真引擎续读、重开、连播，含 138 种分支组合及 274 处续读 |
| `python -B tools/test_reading_contract.py` | 35/35 | 位置决策与损坏保护 |
| `python -B tools/test_portable_reading.py` | 9/9 | 文件导入、导出与分支兼容 |
| `python -B tools/test_reading_delivery.py` | 7/7 | 连载发布流程 |
| `python -B tools/test_package_contract.py` | 11/11 | 试读隔离、构建、音频调度与资源范围 |

2026-12-27 安卓系统文件页返回。构建号 1798368167 替代有卡死问题的 1798365728。用 `tools/test_android_documents.py` 在安卓 13 隔离模拟器复测，旧补丁覆盖升级、两轮各 24 次连续取消、坏文件保护、分支和收藏取回通过。转屏时仍可能短暂闪黑。见[本轮实测](verification/original-style/android/documents/report.json)。尚未验证实体手机和正式签名升级。

2026-12-27 早期安卓阅读文件专项。见[读写模块](game/python-packages/shiomi/portable.py)、[安卓文件选择器](tools/android/ReaderDocuments.java)、[数据测试](tools/test_portable_reading.py)及[安卓交互验收](tools/test_android_documents.py)。文件与分支 9 项、引擎恢复 2 项、旧档 6 项、包体 10 项和阅读规则 35 项均通过。系统文件选择器只提供给安卓。该轮验证早于本次界面复原，最新试读包请用本文顶部链接。

完整命令、结果、边界及发行检查见[连续阅读交付与升级验收](output/continuous-reading-release--连续阅读交付与升级验收.md)。本地内容修订为 1。新客户端只通过安装包更新程序，旧脚本补丁保持原样供兼容性核对。

### 1.0.x 历史留档

下方第 6 至 8 节保留当时的检查结果，其中的补丁和上传步骤仅适用于当时的旧版。1.1.0 请按上文操作。

## 6. 全面整改与架构验收记录（2026-12-27）

2026-12-27（本地源码与 OTA 产物已全量编译并同步打包）。围绕「本篇 `1-1` 检查点、追更按集续看、手动三槽精确存取与原生逐句回退」三条独立进度线，以及全 35 集连载发布链、第 2 层热补丁与后台线程安全，完成端到端整改：

| 模块与场景 | 原有缺陷 | 本次修复 |
| --- | --- | --- |
| 追更逐句回退、跨选项回退、三槽读档与存档瘦身 | 整集由单块 `python:` 循环驱动，回滚点坍缩到集首；旧实现把整份剧本字典与外部 WebP 原始字节封入 `.save` 导致存档膨胀；回退后未同步 `ota_progress` 且触控端缺少显式回退键 | 重构 `play_ota_episode` 为原生 AST `while` 驱动的 Revertable Step VM + `_OtaExternalImage` 跨平台懒加载贴图代理（序列化仅 `~320B`）；新增回退/读档与 `ota_progress` 自动同步，并在快捷栏新增一键「回退」按钮 |
| 跨版本选项重排兼容 | 仅按选项下标记录 `choice_history`，旧集热更重排选项后分支与历史回放错位 | 新增选项稳定指纹 `choice_fps`（优先 `opt.id`，无 `id` 时对双语标签做 SHA-1 指纹），重排后自动追踪原选项并向后兼容整数下标 |
| 全 35 集连载可见性、前情提要与手账书签联动 | `ota/source/` 有 35 集但 `manifest.json` 停在 21 集；后 24 集缺少 `recap_lines` 前情提要；手账第 3–7 枚押花书签未与连载寻获集联动；5 集存在「彩乃/绫乃」漂移、4 集 `meta.location` 混入日文 | 补全 `characters.yaml` 14 名角色卡与 `check.py` 加长特辑规则，修正「望月绫乃」与「海景走廊」，全 35 集补齐 3 条前情提要与标签、打通手账书签解锁，并全量打包注册至 `ota/manifest.json`（17 集未改历史包 SHA-256 零变动） |
| 角色名映射、贴图容错与静态 Lint | 12 名连载客串角色未在引擎注册（退化为英文 ID）、`definitions.rpy` 缺图分支误引 `_mig_builtins`、可选语音包未落盘时 `renpy lint` 报 80 条假阳性、`options.rpy` 出现禁用字 `潮見` | 注册全 31 名角色双语名与主题色；修复 `_def_builtins` 与 `RevertableDict` 类型判断；新增可选语音契约 Lint 钩子与曲目播放自动解锁；修正 `汐見` |
| 全界面 1.40x 排版防溢出与字形缺字精修 | `NotoSansSC` 缺失 `✦`/`⏳`/`▸` 渲染为豆腐块；按月筛选横向视口挤压末项为 3 行溢出；主菜单底栏「告别盛夏」折行；36 字串联地名撑破左上水签；片尾卡 26 字下集标题贴边 | 全部替换为字体 100% 覆盖字形（零缺字）；修正横向视口 `child_size`、主菜单底栏宽度、片尾双行居中按钮、追更卡片独立大标题行及左上水签单行自适应压缩（完整地名仍存入 `current_raw_location` 供手账展示） |
| OTA 后台线程安全、跨镜像续传重拉与缓存释放 | 后台下载线程直接写 `persistent` 存在并发竞态；跨镜像 Range 206 续传遇到前序镜像陈旧残片拼接失败后未同线从零重拉；界面缺少已看剧集缓存释放入口 | 新增主线程守卫与锁保护持久化队列（`ota_flush_pending_persistent`）+ 影子读取；`_ota_stream_download_with_resume` 支持单镜像 SHA-256 校验切线及断点残片失配自动清零重拉；恢复单集/批量「释放已看缓存」（保护重看断点集） |
| 工具链健壮性与热补丁同步 | 本地 `ui_patch_1.0.6.2` 滞后于源码；`test_long_lines.py` 在 GBK 终端遇 `♪` 崩溃且向 `game/` 写临时脚本；`ship_ep.py` 无法定位 `W02..W05` `.vns` | 重新编译 `game/*.rpyc` 并打包同步 `ui_patch_1.0.6.3.zip`（零字节漂移）；全工具链补齐 UTF-8 输出、SDK `encodings` 完整性校验、隔离沙箱测试与全 35 集 `.vns` 检索 |

**好感累计规则**

追更按同季前序已完成剧集结算累计，本集续看只恢复一次本集增量；重看会替换该集选择，后续集进入时按最新记录汇总；手动槽位与逐句回退精确保存并回滚本集位置、选项路径及本集好感增量。

### 实测门禁记录

2026-12-27 09:37（UTC+8），Windows 11，Ren'Py 8.5.3.26051504 + Temurin JDK 21（只读隔离沙箱，零污染 `game/`）：

| 检查命令 | 实测结果 |
| --- | --- |
| `python story_memory/07_tools/check.py --strict` | **8/8 项全通过**（`FAIL = 0`，`WARN = 0`；35 份 JSON + 8 份 `.rpy` 共 10,729 句） |
| `renpy.py <项目> compile && renpy.py <项目> lint` | **退出码 0，0 报错 / 0 警告**（772 对白块、15 菜单、29 界面全部干净通过） |
| `python tools/test_save_compat.py` | **6/6 通过**（`v0..v3 -> v4` 迁移、`v1.0.4` 二进制基线双次幂等迁移、历史恢复） |
| `python tools/test_long_lines.py --top 100` | **100/100 通过**（扫描 10,709 句独立双语台词，`1.40x` 字号最高渲染 `195px <= 256px` 安全高） |
| `python tools/test_ui_screens_health.py` | **9/9 组（全 24 界面态）通过**（`1.40x` 字号 `1920×1080` 真实软件渲染出图复核：主界面、三语对话框+HUD、4项26字选项、浮层通知、前情/片尾卡、设置3页、手账5页7书签、追更4页35集零缺字零溢出） |
| `python tools/test_player_experience_regression.py` | **27/27 通过**（含 35/35 全清单无共享包安装运行时校验、原生三槽读写、快存与本篇自动续读、原生逐句/跨选项回退与 `ota_progress` 同步、选项指纹重排、外部贴图懒加载 `323B` 零膨胀、35/35 前情提要、跨镜像残片从零重拉、任务自动衔接） |
| `python tools/build_android_apk.py --dry-run` | **5/5 预检通过**（纯 ASCII 暂存同步、RAPT 刘海屏沉浸补丁、正式 `compile` & `lint`、JDK 21 校验） |

### 验收边界与上线动作

- **已实测通过**：Windows 本地 Ren'Py 8.5.3 运行时编译、静态 Lint、全 35 集打包安装与资源/音频降级、原生三槽存档与逐句/跨选项回退、老存档二进制兼容迁移、超长双语 `1.40x` 真实排版测量、模拟弱网 Range 206 / 陈旧镜像切线 / Android 热补丁原子替换回滚。
- **未在本次本地会话覆盖（需上线或真机确认）**：Android 实体手机安装与触控手势真机巡检、GitHub Releases 线上镜像实际上传连通性。上线前应核对 18 个新增或修订的剧集包（`s2_ep03`, `s2_ep04`, `s2_ep07`, `w03_ep07`, `w04_ep01..w05_ep07`）。热补丁按第 8 节的复验结果确认版本号，再将发布物上传至对应 GitHub Release Tags 并同步 `ota/manifest.json`。

## 7. 快进、分支与更新复查（2026-12-27）

**旧包验证记录（新包结果见第 8 节）**　截至 09:45（UTC+8），本地 `ui_patch_1.0.6.3.zip` 内的播放器和更新器仍是旧版本。压缩包及 35 个剧集包的 SHA-256 均与本地清单一致，但播放器和更新器的编译记录与当前源码不符。用补丁内的编译脚本独立运行 `ota_format_story_date({"story_date": "10.19"})` 仍触发 `NameError`。上线前应重新打包，按包内脚本复验日期、快进及更新队列，再做 Android 真机升级测试。

| 玩家操作 | 复现结果与源码修复 |
| --- | --- |
| 关闭“跳过未读”，读过第一句后快进，回退再改选 | 多条对白共用同一条脚本语句，未读内容也能被跳过。现在按剧集、分支、句子和文本判断已读，读完才标记。主动开启“跳过未读”仍有效 |
| 选择题显示期间，后台更新调整了选项顺序 | 旧菜单第二项进入了新版第一条分支。播放与选择结算现共用进入时的剧本，后台队列避开当前集。新版从下次进入起使用 |
| 打开有故事日期的剧集卡片或旧版手账 | 日期格式化引用了未定义的模块名，现已与实际导入名统一 |
| 保持联网，从移动数据切至 Wi-Fi，或在两集之间失去 Wi-Fi 再恢复 | 曾一直等待或漏掉后续集。现在重新检查待下载列表，已经装好的集不会重复下载 |
| 同时发现热补丁、新集和新版 APK | 先前只启动了第一类任务。现在空闲后依次衔接，关掉自动下载会阻止启动后续任务。APK 安装仍须玩家确认 |

### 验证记录

2026-12-27 09:45（UTC+8），Windows 隔离副本、独立存档、Ren'Py 8.5.3。此次源码修改限于 `game/episode_player.rpy`、`game/ota_updater.rpy` 与 `tools/test_player_experience_regression.py`。未修改剧情、玩家存档和发布包。

- `python tools/test_player_experience_regression.py` 通过 25/25，含 35 集安装、选项显示期间更新、原生三槽回读、逐句快进与回退、网络切换和任务衔接。
- `python tools/test_save_compat.py --renpy-sdk "$env:RENPY_SDK"` 通过 6/6。`python tools/test_long_lines.py --renpy-sdk "$env:RENPY_SDK" --top 100` 通过 100/100，最高 195 px，限高 256 px。
- `python -m py_compile tools/test_player_experience_regression.py`、SDK 的 `renpy.py <隔离项目> lint` 和 `git diff --check` 通过。
- 临时对照覆盖 35 集的 69 处选择，共 138 种集内组合。分支中断续播与完整播放的台词顺序、选项和好感一致。对照使用模拟输入和音画，网络测试使用模拟网络，未验证线上发布与 Android 实机。

## 8. 本篇续读、轻量存档和同号补丁复验（2026-12-27）

**发布状态**　09:55:02 生成的本地 `ui_patch_1.0.6.3.zip` 已修复第 7 节的日期错误。包内 5 个编译脚本与当前源码匹配，补丁和 35 集压缩包的 SHA-256 均与本地清单相符。模拟支持热补丁的客户端时，已装 `1.0.6.2` 能看到更新，已装 `1.0.6.3` 看不到同号更新。若此前有设备装过旧同号包，发布时应提高版本号并同步清单。

| 玩家操作 | 复现与修复 |
| --- | --- |
| 本篇第 2 句快存，第 3 句自动存档，随后生成更晚的追更自动档 | “继续”原先退回本篇第 2 句。现在新档标明归属，主菜单比较本篇检查点、归属明确的本篇快存和自动档，再与可续看的追更断点比较。实测读回本篇第 3 句 |
| 在存档页辨认快存、手动档和自动档 | 空白标题已补上章节与日期，追更显示周次、集号，有进度时附当前进度。已有自定义标题保留，旧档不改写 |
| 选项弹出后更新选项顺序，再用旧档回到分支中途 | 旧菜单可能指向另一条分支，读档可能直接跳过余下对白。现有阅读会话在内存中保留打开时的剧本，原生槽位通过选项指纹恢复对应分支。未把剧本和设备路径重新写入存档 |

### 验证记录

2026-12-27 09:57（UTC+8），Windows、Ren'Py 8.5.3 和独立临时存档。改动涉及 `game/definitions.rpy`、`game/episode_player.rpy`、`tools/test_player_experience_regression.py` 及本节。

- `python tools/test_player_experience_regression.py` 通过 27/27。含实际快存、自动档轮换、调用引擎的移动端后台存档接口、三槽回读、更新后分支恢复。贴图代理为 323 B，含缩放容器共 887 B，空容器为 806 B。保留代理 400 B 上限，另测容器增量及读档后的立绘加载。
- `python tools/test_save_compat.py --renpy-sdk "$env:RENPY_SDK"` 通过 6/6。`python tools/test_long_lines.py --renpy-sdk "$env:RENPY_SDK" --top 100` 通过 100/100，最高 195 px，可用 256 px。
- `python -m py_compile tools/test_player_experience_regression.py`、SDK 的 `renpy.py <隔离项目> lint` 和 `git diff --check` 通过。
- 使用 09:55 本地补丁内的编译文件单独复测，35 集安装、138 种集内分支组合、三槽读档、回退改选与本篇续读均通过。分支对照使用模拟输入和音画，未覆盖 Android 实体机或线上下载。未验证删除选项、同时改写无 ID 选项文字并重新排序的跨版迁移。
