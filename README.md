# 《汐见风铃与盛夏微光》（汐見風鈴と真夏の微光）

基于 **Ren'Py 8.5.3** 构建的视觉小说（支持 Windows 桌面端与 Android 手机端），提供「日文+中译 / 纯简体中文 / 纯日文」三档实时切换、四档护眼字号缩放、严格 16:9 等比沉浸显示（全面屏零拉伸变形），以及内置 GitHub OTA 连续剧追更剧场与轻量界面热补丁。

- **当前版本**：`v1.0.5`（桌面与 Android 端）
- **连载实时进度（2026-12-21）**：**已推进至 Vol.2 `W05 · EP.07`（E35 · 2026-11-18 白露栞 17 岁生日夜）**｜Vol.1 `26/26` 集圆满收官，Vol.2 `9/26` 集｜全项目玩家可见中文字数 **352,823 字**（S1 本体 `21,239` + 连载 `331,584`）｜汐见书阁已永久保留｜记忆押花书签 **`4 / 7`**（秋樱、向日葵、雨燕蓝花、夜星紫罗兰）｜`F04` 推进至 `3/4`
- **AI / 协作者真值入口**：读取最新剧情状态请优先查阅 `story_memory/02_state/timeline.yaml`、`story_memory/02_state/threads.yaml` 与自动生成的 `story_memory/04_scripts/_recap/latest_recap.md`（每完成两周剧情提交后同步刷新本节）
- **存档 Schema**：`CURRENT_SAVE_SCHEMA = 4`（自动幂等迁移历史存档，零丢档）
- **应用包名**：`com.shiomi.seabreezewindchime`

---

## 1. 目录结构

```text
.
├── game/                   # Ren'Py 主脚本、UI、OTA 引擎与媒体资源
│   ├── options.rpy         # 项目元信息、16:9 严格等比视口、自动检查点
│   ├── definitions.rpy     # 角色/资源注册、字体缩放、persistent Schema 迁移
│   ├── screens.rpy         # 全套 UI 界面（主菜单/对话框/设置/追更剧场/画册/音乐盒）
│   ├── ota_updater.rpy     # OTA 剧集断点续传、运行时校验回滚、第 2 层热补丁、诊断与备份
│   ├── episode_player.rpy  # 追更剧场播放器（断点续播、好感快照、历史记录）
│   └── script_*.rpy        # 共通线、四位女主个人线与终章剧本
├── ota/                    # 云端剧集源文件与 manifest.json 清单
├── story_memory/           # ★ 长线连载四层记忆真值库（01_frozen / 02_state / 03_skeleton / 04_scripts / _recap）
├── tools/                  # 转换、门禁校验、打包与 Android 构建脚本
│   ├── publish_episode.py  # 打包新剧集 zip、计算 SHA-256、更新 manifest.json
│   ├── build_android_apk.py# 构建 Android 签名 Release APK
│   └── test_long_lines.py  # 1.40x 超大字号全剧本最长句防裁切实测工具
└── android.json            # RAPT Android 打包配置
```

---

## 2. 本地运行与自动化校验

### 桌面启动
使用 **Ren'Py 8.5.3 SDK** 打开本项目根目录，或通过命令行启动：

```bash
"<RENPY_SDK_DIR>/renpy.exe" "<PROJECT_ROOT>"
```

### 脚本 Lint 静态检查

```bash
SDL_VIDEODRIVER=dummy SDL_AUDIODRIVER=dummy "<RENPY_SDK_DIR>/renpy.exe" "<PROJECT_ROOT>" lint
```

### 全剧本最长句 `1.40x` 防裁切扫描
扫描全部 `game/script_*.rpy` 与 `ota/source/*.json`，提取最长的 10 句双语台词，并在纯净 Ren'Py 8.5.3 + `persistent.font_scale = 1.40` 下真实渲染测量高度（确保 ≤ 对话框安全区高度 256px）：

```bash
python tools/test_long_lines.py --renpy-sdk "<RENPY_SDK_DIR>"
```

也可通过环境变量 `RENPY_SDK` 指定 Ren'Py 8.5.3 SDK 目录。

---

## 3. 编写新剧集并发布 OTA 追更

1. **编写剧集脚本**：在 `ota/source/` 下创建或编辑 `<ep_id>.json`（遵循 `episode.json` 指令格式：`meta` / `bg` / `cg` / `show` / `hide` / `bgm` / `sfx` / `voice` / `say` / `affection` / `choice` / `label` / `goto` / `ending`，建议为每条 `say`、`affection`、`choice` 分配稳定 `id` 以支持精准断点续播）。
2. **打包并更新清单**：运行发布脚本生成剧集 `.zip`、自动计算 SHA-256 并写入 `ota/manifest.json`：

```bash
python tools/publish_episode.py ota/source/<ep_id>.json
```

3. **上传并推送**：将生成的剧集 `.zip` 上传至 GitHub Releases，并提交更新后的 `ota/manifest.json` 到仓库 `main` 分支。客户端即可在「追更更新」中免重装一键下载（支持 HTTP Range 206 弱网断点续传与下载后自动运行时校验回滚）。
4. **紧急撤回剧集**：若需下架某集，只需在 `ota/manifest.json` 对应剧集条目中添加 `"revoked": true`，客户端同步清单后会自动隐藏该集。

---

## 4. 构建 Android Release APK

前置环境要求：
- **Ren'Py 8.5.3 SDK**（已配置 RAPT 与 Android SDK Platform 36 / Build-Tools 35.0.0）
- **JDK 21**（Temurin OpenJDK 21）
- 项目根目录下的签名与图标文件：`android.json`、`android-icon_foreground.png`、`android-icon_background.png`、`android-presplash.jpg`、`android.keystore`、`bundle.keystore`

预检（不输出 APK）：

```bash
python tools/build_android_apk.py --dry-run
```

正式构建签名 Release APK：

```bash
python tools/build_android_apk.py
```

---

## 5. 运维与防丢档工具

在游戏内 **「系统设置 → 画面与更新」** 中提供三项内置运维工具：

- **导出诊断信息**：将应用版本、Ren'Py 版本、运行平台、`persistent` 键名列表（不含私密值）、已装剧集与 SHA-256、最后一次 OTA 状态写入 `shiomi_diag.txt`（Android 写入 `ANDROID_PUBLIC/`，桌面写入项目根）。
- **导出存档备份**：将 `config.savedir` 中的 `*.save` 与 `persistent` 打包为 `shiomi_saves_backup.zip`，换机时拷贝即可迁移。
- **导入存档恢复**：校验并从 `shiomi_saves_backup.zip` 安全恢复全部存档与持久化进度。
- **第 2 层 UI 热补丁防变砖保护**：下载应用 `ui_hotpatch` 后会写入 `hotpatch_pending_verify` 标记；若下次启动未能顺利抵达 `main_menu`，引擎将在二次启动时自动清空热补丁覆盖目录并安全回滚至内置原版 UI。
