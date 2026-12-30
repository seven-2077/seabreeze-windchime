"""汐见风铃 Android 构建。默认生成独立测试包，正式签名需要显式 --release。"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
import tarfile
import io
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
ROOT_ANDROID_FILES = ["android.json", "android-icon_foreground.png",
                      "android-icon_background.png", "android-presplash.jpg"]
PREVIEW_PACKAGE = "com.shiomi.seabreezewindchime.preview"


def ignore_game(folder, names):
    return {n for n in names if n in {"saves", "cache", "__pycache__", ".git", "_hotpatch", "reading_base"}
            or n.endswith(("~", ".bak", ".rpyc", ".save", ".pyc", ".log"))}


def build_config(config, release):
    cfg = dict(config, update_keystores=release)
    if cfg["package"] != "com.shiomi.seabreezewindchime":
        raise ValueError("应用身份与既有版本不一致")
    if not release:
        cfg.update(package=PREVIEW_PACKAGE, name="汐见风铃 试读", icon_name="汐见试读")
    return cfg


def android_options(source):
    # Android 切到系统文件页时，SDL 可能先暂停音频设备。让 Ren'Py 主循环安排音频入队，
    # 避免音频工作线程在暂停中卡住整个解释器。解码和混音、存档与桌面端设置保持原样。
    if "config.audio_periodic_thread" in source:
        raise ValueError("音频调度已经配置，请先核对安卓构建规则")
    return source + "\n\n# 系统窗口切换时，音频排队与暂停在同一线程执行。\ndefine config.audio_periodic_thread = False\n"


def patch_android_search(source):
    # 只禁用外部脚本搜索，保留安卓存档与应用资源包的路径语义。
    old = "searchpath.insert(0, android_game)"
    if source.count(old) != 1:
        raise ValueError("SDK 搜索顺序变化，请先核对启动模板")
    edited = source.replace(old, "pass  # SHIOMI_APK_ONLY")
    compile(edited, "main.py", "exec")
    return edited


def patch_persistent(source):
    # 只修改本次打包副本。引擎关文件后立即改名，模拟器突然断电时曾留下空的 persistent。
    original = '            with open(fn_tmp, "wb") as f:\n                f.write(data)\n\n            safe_rename(fn_tmp, fn_new)'
    if source.count(original) != 1:
        raise ValueError("请核对安卓版设置落盘流程")
    result = source.replace(original, original.replace("f.write(data)", "f.write(data)\n                f.flush()\n                os.fsync(f.fileno())"))
    compile(result, "savelocation.py", "exec")
    return result


BOOT_FILES = ("main.py", "renpy/bootstrap.pyc", "renpy/__init__.pyc", "lib/python3.12/encodings/__init__.pyc")


def guard_bootstrap(java):
    """首次引擎解包或上次启动中断后，由 RAPT 自己重建程序文件，不碰玩家数据。"""
    if "SHIOMI_ENGINE" in java:
        raise ValueError("已安装运行库保护")
    check = " ||\n                ".join('new File(target, "' + f + '").length() == 0' for f in BOOT_FILES)
    replacements = {
        '    protected void onActivityResult(int requestCode, int resultCode, Intent resultData) {': '''    protected void onActivityResult(int requestCode, int resultCode, Intent resultData) {
        if (ReaderDocuments.complete(this, requestCode, resultCode, resultData)) return;''',
        '    public void preparePython() {': '''    private boolean shiomiInterrupted;

    public void preparePython() {''',
        '        unpackData("private", getFilesDir());': '''        android.content.SharedPreferences boot = getSharedPreferences("shiomi_runtime", 0);
        shiomiInterrupted = boot.getBoolean("pending", false);
        boot.edit().putBoolean("pending", true).commit();
        unpackData("private", getFilesDir());''',
        '            if (! data_version.equals(disk_version)) {': '''            boolean incomplete = (''' + check + ''');
            boolean changed = !data_version.equals(disk_version);
            Log.i("python", "SHIOMI_ENGINE changed=" + changed + " interrupted=" + shiomiInterrupted
                    + " incomplete=" + incomplete);
            if (changed || shiomiInterrupted || incomplete) {''',
        '                toastError("Could not extract " + resource + " data.");': '''                toastError("启动文件未能解压，请留出空间再启动，无需卸载游戏。");
                return;''',
        '    public void hidePresplash() {': '''    public void hidePresplash() {
        getSharedPreferences("shiomi_runtime", 0).edit().putBoolean("pending", false).commit();'''
    }
    for old, new in replacements.items():
        if java.count(old) != 1:
            raise ValueError("RAPT 启动模板已变化，请核对资源解包和首次画面回调")
        java = java.replace(old, new)
    return java


def resolve_tools():
    from test_player_experience_regression import find_renpy_sdk
    source = find_renpy_sdk()
    homes = [Path(os.environ["JAVA_HOME"])] if os.environ.get("JAVA_HOME") else []
    if shutil.which("javac"):
        homes.append(Path(shutil.which("javac")).resolve().parents[1])
    # 兼容本机原有工具链，不绑定具体的工作区和会话编号。
    homes.extend((Path.home() / ".gemini/antigravity/brain").glob("*/scratch/jdk21/jdk-21*"))
    for home in homes:
        if (home / "bin/javac.exe").is_file():
            version = subprocess.check_output([str(home / "bin/javac.exe"), "-version"],
                                              stderr=subprocess.STDOUT, text=True)
            if "javac 21" in version:
                return source, home
    raise RuntimeError("未能找到 JDK 21，可通过 JAVA_HOME 指定")


def stage_sdk(source, dest, release, legacy=False):
    # 不修改原 SDK 或共用 Gradle 工程。只取构建所需文件，不复制凭据与历史产物。
    skip = shutil.ignore_patterns("*.keystore", "*.jks", "*.key", "*.pem", "local.properties",
                                  "bundle.properties", "saves", "cache", "log.txt", ".gradle", ".git")
    dest.mkdir()
    for part in ["lib", "renpy", "launcher", "sdk-fonts", "gui", "rapt/buildlib", "rapt/prototype",
                 "rapt/templates", "rapt/Sdk/platforms/android-36", "rapt/Sdk/build-tools/35.0.0",
                 "rapt/Sdk/licenses", "rapt/Sdk/platform-tools"]:
        if (source / part).exists():
            shutil.copytree(source / part, dest / part, ignore=skip)
    for f in (source / "rapt").iterdir():
        if f.is_file() and f.suffix in (".txt", ".py", ".jar"):
            shutil.copy2(f, dest / "rapt" / f.name)
    for name in ("renpy.exe", "renpy.py", "LICENSE.txt"):
        shutil.copy2(source / name, dest / name)
    (dest / "rapt/bin").mkdir(exist_ok=True)
    if not legacy:
        location = dest / "renpy/savelocation.py"
        location.write_text(patch_persistent(location.read_text("utf8")), "utf8")
        bootstrap = dest / "renpy.py"
        bootstrap.write_text(patch_android_search(bootstrap.read_text("utf8")), "utf8")
        java = dest / "rapt/prototype/renpyandroid/src/main/java/org/renpy/android/PythonSDLActivity.java"
        java.write_text(guard_bootstrap(java.read_text("utf8")), "utf8")
        shutil.copyfile(PROJECT_ROOT / "tools/android/ReaderDocuments.java", java.with_name("ReaderDocuments.java"))
    if not release:
        # 测试构建使用 Gradle 在独立环境生成的调试身份，不依赖、复制或覆盖项目签名。
        template = dest / "rapt/templates/app-build.gradle"
        code = template.read_text("utf8")
        start = code.index("    signingConfigs {")
        end = code.index("    buildTypes {", start)
        code = code[:start] + code[end:]
        if code.count("signingConfig =signingConfigs.release") != 1:
            raise ValueError("签名构建模板需要重新核对")
        code = code.replace("signingConfig =signingConfigs.release", "signingConfig = signingConfigs.debug")
        template.write_text(code, encoding="utf8")
    # 给模拟器和引擎保留内存，避免笔记本同时构建时启动守护进程超时。
    gradle = dest / "rapt/prototype/gradle.properties"
    settings = gradle.read_text("utf8").replace("-Xmx3g", "-Xmx1536m")
    gradle.write_text(settings + "\norg.gradle.workers.max=2\n", encoding="utf8")
    patch_rapt_fullscreen_cutout(dest / "rapt")


def stage_project(stage, release, legacy=None, seed=None):
    shutil.copytree(PROJECT_ROOT / "game", stage / "game", ignore=ignore_game)
    for name in ROOT_ANDROID_FILES:
        shutil.copy2(PROJECT_ROOT / name, stage / name)
    if legacy:
        if release or seed is None:
            raise ValueError("旧版夹具仅用于隔离试验")
        # 旧版源码来自改造前只读快照，支持覆盖安装验收。
        with zipfile.ZipFile(legacy) as archive:
            for path in (stage / "game").glob("*.rpy"):
                if "game/" + path.name not in archive.namelist():
                    path.unlink()
            for name in archive.namelist():
                if re.fullmatch(r"game/[A-Za-z_0-9]+\.rpy|android\.json", name):
                    (stage / name).write_bytes(archive.read(name))
        shutil.copy2(seed, stage / "game/zz_upgrade_fixture.rpy")
        qa = stage / "game/qa"
        qa.mkdir()
        shutil.copy2(PROJECT_ROOT / "ota/source/s2_ep01.json", qa / "first.json")
        if os.environ.get("SHIOMI_FIXTURE_PATCH") != "0":
            shutil.copy2(PROJECT_ROOT / "ota/hotpatches/ui_patch_1.0.6.3.zip", qa / "legacy.zip")
    if not legacy:
        from build_reading_content import stage_base
        options = stage / "game/options.rpy"
        options.write_text(android_options(options.read_text("utf8")), "utf8", newline="\n")
        stage_base(stage / "game/reading_base", package=True, channel="android" if release else "android-preview")
    meta = stage / "android.json"
    cfg = build_config(json.loads(meta.read_text("utf8")), release)
    meta.write_text(json.dumps(cfg, ensure_ascii=False, indent=2), encoding="utf8")
    return cfg


def patch_rapt_fullscreen_cutout(rapt_dir: Path) -> None:
    # 1. Patch app-AndroidManifest.xml template
    manifest_tpl = rapt_dir / "templates" / "app-AndroidManifest.xml"
    m_txt = manifest_tpl.read_text(encoding="utf-8")
    m_txt = m_txt.replace(
        'android:theme="@android:style/Theme.NoTitleBar.Fullscreen"',
        'android:theme="@style/Theme.ShiomiFullscreen"',
    )
    if 'android:resizeableActivity="true"' not in m_txt:
        m_txt = m_txt.replace(
            'android:exported="true"',
            'android:resizeableActivity="true"\n        android:maxAspectRatio="2.6"\n        android:exported="true"',
            1,
        )
    if 'android:name="android.max_aspect"' not in m_txt:
        m_txt = m_txt.replace(
            "  </application>",
            '    <meta-data android:name="android.max_aspect" android:value="2.6" />\n  </application>',
            1,
        )
    manifest_tpl.write_text(m_txt, encoding="utf-8")

    # 2. Write Theme.ShiomiFullscreen styles (base + values-v28 shortEdges) into both prototype and project
    styles_base = """<resources>
    <style name="AppTheme" parent="android:Theme.Holo.Light.DarkActionBar" />
    <style name="Theme.ShiomiFullscreen" parent="@android:style/Theme.NoTitleBar.Fullscreen">
        <item name="android:windowFullscreen">true</item>
        <item name="android:windowNoTitle">true</item>
        <item name="android:windowBackground">@android:color/black</item>
    </style>
</resources>
"""
    styles_v28 = """<resources>
    <style name="Theme.ShiomiFullscreen" parent="@android:style/Theme.NoTitleBar.Fullscreen">
        <item name="android:windowFullscreen">true</item>
        <item name="android:windowNoTitle">true</item>
        <item name="android:windowBackground">@android:color/black</item>
        <item name="android:windowLayoutInDisplayCutoutMode">shortEdges</item>
    </style>
</resources>
"""
    for root_name in ("prototype", "project"):
        res_dir = rapt_dir / root_name / "app" / "src" / "main" / "res"
        if (rapt_dir / root_name).exists():
            (res_dir / "values").mkdir(parents=True, exist_ok=True)
            (res_dir / "values-v28").mkdir(parents=True, exist_ok=True)
            (res_dir / "values" / "styles.xml").write_text(styles_base, encoding="utf-8")
            (res_dir / "values-v28" / "styles.xml").write_text(styles_v28, encoding="utf-8")

    # 3. Patch PythonSDLActivity.java (prototype + project) for API 28+ cutout shortEdges & API 30+ WindowInsetsController
    java_helper = """
    private void applyShiomiImmersiveFullscreen() {
        try {
            android.view.Window w = getWindow();
            if (w == null) {
                return;
            }
            if (Build.VERSION.SDK_INT >= 28) {
                android.view.WindowManager.LayoutParams lp = w.getAttributes();
                lp.layoutInDisplayCutoutMode = android.view.WindowManager.LayoutParams.LAYOUT_IN_DISPLAY_CUTOUT_MODE_SHORT_EDGES;
                w.setAttributes(lp);
            }
            if (Build.VERSION.SDK_INT >= 30) {
                w.setDecorFitsSystemWindows(false);
                android.view.WindowInsetsController ctrl = w.getInsetsController();
                if (ctrl != null) {
                    ctrl.hide(android.view.WindowInsets.Type.statusBars() | android.view.WindowInsets.Type.navigationBars());
                    ctrl.setSystemBarsBehavior(android.view.WindowInsetsController.BEHAVIOR_SHOW_TRANSIENT_BARS_BY_SWIPE);
                }
            } else {
                View decor = w.getDecorView();
                if (decor != null) {
                    decor.setSystemUiVisibility(
                        View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY
                        | View.SYSTEM_UI_FLAG_LAYOUT_STABLE
                        | View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION
                        | View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN
                        | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION
                        | View.SYSTEM_UI_FLAG_FULLSCREEN
                    );
                }
            }
        } catch (Throwable t) {
            Log.w("PythonSDLActivity", "applyShiomiImmersiveFullscreen: " + t.toString());
        }
    }

    @Override
    public void onWindowFocusChanged(boolean hasFocus) {
        super.onWindowFocusChanged(hasFocus);
        if (hasFocus) {
            applyShiomiImmersiveFullscreen();
        }
    }
"""
    for root_name in ("prototype", "project"):
        java_path = rapt_dir / root_name / "renpyandroid" / "src" / "main" / "java" / "org" / "renpy" / "android" / "PythonSDLActivity.java"
        if java_path.exists():
            j_txt = java_path.read_text(encoding="utf-8")
            if "applyShiomiImmersiveFullscreen" not in j_txt:
                j_txt = j_txt.replace(
                    "super.onCreate(savedInstanceState);",
                    "super.onCreate(savedInstanceState);\n        applyShiomiImmersiveFullscreen();",
                    1,
                )
                j_txt = j_txt.replace(
                    "    @Override\n    protected void onCreate(Bundle savedInstanceState)",
                    java_helper + "\n    @Override\n    protected void onCreate(Bundle savedInstanceState)",
                    1,
                )
                java_path.write_text(j_txt, encoding="utf-8")
    print("    RAPT fullscreen & display-cutout shortEdges patch applied OK.")


def inspect_apk(apk, sdk, env, cfg, legacy, base):
    tools = sdk / "rapt/Sdk/build-tools/35.0.0"
    subprocess.run([tools / "apksigner.bat", "verify", "--verbose", apk], env=env, check=True)
    info = subprocess.check_output([tools / "aapt2.exe", "dump", "badging", apk], env=env).decode("utf8", "replace")
    identity = info.splitlines()[0]
    print(identity)
    if ("name='" + cfg["package"] + "'") not in identity or ("versionName='" + cfg["version"] + "'") not in identity:
        raise ValueError("包体身份或版本名不匹配")
    code = int(re.search(r"versionCode='(\d+)'", identity).group(1))
    if code < int(cfg["numeric_version"]):
        raise ValueError("构建号低于设定值")
    with zipfile.ZipFile(apk) as z:
        paths = z.namelist()
        raw = z.read("assets/private.mp3")
        with tarfile.open(fileobj=io.BytesIO(raw)) as tar:
            if not legacy and any(tar.getmember(n).size <= 0 for n in BOOT_FILES):
                raise ValueError("缺少引擎启动文件")
            main = tar.extractfile("main.py").read().decode("utf8")
            if not legacy and ("SHIOMI_APK_ONLY" not in main or "searchpath.insert(0, android_game)" in main):
                raise ValueError("实际 APK 未关闭外部脚本覆盖")
        if any("keystore" in path or path.endswith(".save") or "_hotpatch/" in path for path in paths):
            raise ValueError("分发包包含不应分发的文件")
        if not legacy:
            from build_reading_content import verify_payload
            verify_payload(z, base, "android-preview" if cfg["package"] == PREVIEW_PACKAGE else "android")
            for name in ("ledger.py", "content.py", "reading_base", "01_reading.rpyc"):
                if not any(name in path for path in paths):
                    raise ValueError("缺少运行文件 " + name)
    return code


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--dry-run", action="store_true")
    cli.add_argument("--release", action="store_true", help="仅在签名授权后使用，默认只打独立的试读包")
    cli.add_argument("--out", type=Path)
    cli.add_argument("--out-dir", type=Path, default=PROJECT_ROOT / "output")
    cli.add_argument("--apk-name")
    cli.add_argument("--legacy-fixture", type=Path, help="覆盖升级测试专用，旧版源码快照")
    cli.add_argument("--seed", type=Path, help="与旧版源码配套的测试场景")
    cli.add_argument("--preview-home", type=Path, help="同一轮试读 APK 共用的独立 Android 工具环境")
    args = cli.parse_args()
    if args.release and (args.preview_home or args.legacy_fixture or args.seed):
        cli.error("试读参数不能用于正式包")
    source, jdk = resolve_tools()
    with tempfile.TemporaryDirectory(prefix="shiomi_", ignore_cleanup_errors=True) as folder:
        work = Path(folder)
        project, sdk, output = work / "gameproject", work / "sdk", work / "apk"
        output.mkdir()
        cfg = stage_project(project, args.release, args.legacy_fixture, args.seed)
        print("正在隔离构建", cfg["package"], cfg["version"], flush=True)
        stage_sdk(source, sdk, args.release, bool(args.legacy_fixture))
        env = dict(os.environ, JAVA_HOME=str(jdk), PATH=str(jdk / "bin") + os.pathsep + os.environ["PATH"],
                   ANDROID_HOME=str(sdk / "rapt/Sdk"), ANDROID_SDK_ROOT=str(sdk / "rapt/Sdk"),
                   RENPY_PATH_TO_SAVES=str(work / "saves"), SHIOMI_SKIP_AUTO_OTA="1",
                   SDL_VIDEODRIVER="dummy", SDL_AUDIODRIVER="dummy", PYTHONUTF8="1")
        # 仅限本次构建进程，避免在低内存的 Windows 上反复启动额外 JVM。
        if os.name == "nt":
            env.setdefault("JAVA_TOOL_OPTIONS", "-XX:MaxRAM=8192m -XX:ActiveProcessorCount=4")
            env.setdefault("JAVA_OPTS", "-Xmx1536m")
            env.setdefault("GRADLE_OPTS", "-Dorg.gradle.jvmargs= -Dorg.gradle.internal.instrumentation.agent=false")
        if not args.release:
            ah = args.preview_home or work / "android-preview"
            ah.mkdir(exist_ok=True, parents=True)
            env["ANDROID_USER_HOME"] = str(ah.resolve())
        launcher = [sdk / "lib/py3-windows-x86_64/python.exe", sdk / "renpy.py"]
        def run(*args):
            subprocess.run([*launcher, *args], cwd=sdk, env=env, check=True)
        run(project, "compile")
        run(project, "lint")
        if args.dry_run:
            subprocess.run([jdk / "bin/java.exe", "-classpath", sdk / "rapt/buildlib", "CheckJDK", "21"],
                           cwd=sdk / "rapt", env=env, check=True)
            print("预检通过")
            return
        if args.release:
            # 由 RAPT 在隔离构建中使用既有签名路径。禁止新建替代身份。
            for item in ("android.keystore", "bundle.keystore"):
                source_key = PROJECT_ROOT / item
                if not source_key.is_file():
                    raise FileNotFoundError(item)
                shutil.copy2(source_key, project / item)
        run(sdk / "launcher", "android_build", project, "--destination", output)
        apks = list(output.glob("*.apk"))
        if len(apks) != 1:
            raise ValueError("期望只生成一个完整 Android 包")
        code = inspect_apk(apks[0], sdk, env, cfg, bool(args.legacy_fixture), project / "game/reading_base")
        channel = "release" if args.release else "fixture" if args.legacy_fixture else "preview"
        dst = args.out or args.out_dir / (args.apk_name or f"Shiomi-{cfg['version']}-{code}-{channel}.apk")
        dst.parent.mkdir(exist_ok=True, parents=True)
        with dst.open("xb") as stream, apks[0].open("rb") as src:
            shutil.copyfileobj(src, stream)
        print("APK 校验通过", dst)


if __name__ == "__main__":
    main()
