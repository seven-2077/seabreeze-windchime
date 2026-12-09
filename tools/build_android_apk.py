"""One-click pure-ASCII-safe Ren'Py 8.5.3 RAPT Android APK builder & preflight tool
for 《汐见风铃与盛夏微光》 (com.shiomi.seabreezewindchime).

Usage:
  Preflight / dry-run (no APK written to Desktop):
    python tools/build_android_apk.py --dry-run

  Full signed Release APK build -> C:\\Users\\Seven\\Desktop\\汐见风铃与盛夏微光_v1.0.0_release.apk:
    python tools/build_android_apk.py
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

PROJECT_ROOT = Path(r"D:\Work\09-flagship--大型制作项目\seabreeze-windchime--视觉小说")
RENPY_SDK = Path(r"C:\Users\Seven\.gemini\antigravity\brain\ed72ecd7-1bc2-4409-a103-5dad68cb8250\scratch\renpy_clean\renpy-8.5.3-sdk")
JDK_HOME = Path(r"C:\Users\Seven\.gemini\antigravity\brain\43ea6488-e236-484f-9ff8-b4a3121dbd7a\scratch\jdk21\jdk-21.0.13.1+2")
STAGE_BASE = Path(r"C:\Users\Seven\.gemini\antigravity\brain\9d20e7c7-e528-43e2-bbcc-daf10a6caa54\scratch\seabreeze_apk_build")
DEFAULT_DESKTOP_DIR = Path(r"C:\Users\Seven\Desktop")

ROOT_ANDROID_FILES = [
    "android.json",
    "android-icon_foreground.png",
    "android-icon_background.png",
    "android-presplash.jpg",
    "android.keystore",
    "bundle.keystore",
]

GAME_IGNORE_DIRS = {"saves", "cache", "__pycache__", ".git"}


def make_env() -> dict[str, str]:
    env = os.environ.copy()
    env["JAVA_HOME"] = str(JDK_HOME)
    env["ANDROID_HOME"] = str(RENPY_SDK / "rapt" / "Sdk")
    env["ANDROID_SDK_ROOT"] = str(RENPY_SDK / "rapt" / "Sdk")
    env["PATH"] = f"{JDK_HOME / 'bin'};{env.get('PATH', '')}"
    env["SDL_VIDEODRIVER"] = "dummy"
    env["SDL_AUDIODRIVER"] = "dummy"
    env["PYTHONUTF8"] = "1"
    return env


def run_step(cmd: list[str], env: dict[str, str], cwd: Path | None = None, label: str = "") -> subprocess.CompletedProcess:
    print(f"\n==> [{label or cmd[0]}]")
    print("    CMD:", " ".join(f'"{c}"' if " " in str(c) else str(c) for c in cmd))
    proc = subprocess.run(cmd, env=env, cwd=str(cwd) if cwd else None, text=True, encoding="utf-8", errors="replace")
    if proc.returncode != 0:
        raise SystemExit(f"[FAIL] {label} exited with code {proc.returncode}")
    return proc


def verify_prerequisites() -> dict:
    print("==> [1/5] Verifying toolchain & Android assets")
    checks = {
        "Ren'Py 8.5.3 clean SDK": RENPY_SDK / "renpy.exe",
        "Ren'Py python3.12 encodings": RENPY_SDK / "lib" / "python3.12" / "encodings" / "utf_8.pyc",
        "RAPT buildlib": RENPY_SDK / "rapt" / "buildlib" / "rapt" / "build.py",
        "Android SDK platform-36": RENPY_SDK / "rapt" / "Sdk" / "platforms" / "android-36" / "android.jar",
        "Android build-tools 35.0.0": RENPY_SDK / "rapt" / "Sdk" / "build-tools" / "35.0.0" / "aapt2.exe",
        "Temurin JDK 21 javac": JDK_HOME / "bin" / "javac.exe",
        "Temurin JDK 21 jarsigner": JDK_HOME / "bin" / "jarsigner.exe",
    }
    missing = [f"  - {k}: {v}" for k, v in checks.items() if not v.exists()]
    for fn in ROOT_ANDROID_FILES:
        p = PROJECT_ROOT / fn
        if not p.exists():
            missing.append(f"  - Project file {fn}: {p}")

    if missing:
        raise SystemExit("Missing required components:\n" + "\n".join(missing))

    cfg = json.loads((PROJECT_ROOT / "android.json").read_text(encoding="utf-8"))
    print(f"    Package : {cfg['package']} (v{cfg['version']} / code {cfg['numeric_version']})")
    print(f"    App Name: {cfg['name']} (icon: {cfg['icon_name']})")
    print(f"    Orient  : {cfg['orientation']} | Perms: {cfg['permissions']}")
    print("    All prerequisites verified OK.")
    return cfg


def sync_ascii_stage(stage_proj: Path) -> None:
    print(f"\n==> [2/5] Syncing project to pure-ASCII stage: {stage_proj}")
    if stage_proj.exists():
        shutil.rmtree(stage_proj)
    stage_proj.mkdir(parents=True, exist_ok=True)

    # Copy only runtime game/ directory (skipping saves/cache/__pycache__)
    def _ignore(dirpath: str, names: list[str]) -> set[str]:
        ignored = set()
        for n in names:
            if n in GAME_IGNORE_DIRS or n.endswith(("~", ".bak", ".rpyc")):
                ignored.add(n)
        return ignored

    shutil.copytree(PROJECT_ROOT / "game", stage_proj / "game", ignore=_ignore)

    # Copy Android metadata, adaptive icons, presplash, and keystores
    for fn in ROOT_ANDROID_FILES:
        shutil.copy2(PROJECT_ROOT / fn, stage_proj / fn)

    print("    Pure-ASCII staging sync complete.")


def patch_rapt_fullscreen_cutout() -> None:
    """Safely inject Android notch/cutout shortEdges + immersive fullscreen + aspect ratio support into RAPT templates."""
    print("\n==> [2.5/5] Injecting Android fullscreen & display-cutout (shortEdges) config into RAPT")
    rapt_dir = RENPY_SDK / "rapt"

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


def main() -> None:
    ap = argparse.ArgumentParser(description="Build or dry-run Ren'Py 8.5.3 Android APK.")
    ap.add_argument("--dry-run", action="store_true", help="Run full preflight (JDK, compile, lint, icon/config check) without building APK.")
    ap.add_argument("--out", default=None, help="Exact destination APK file path (overrides --out-dir and --apk-name).")
    ap.add_argument("--out-dir", default=str(DEFAULT_DESKTOP_DIR), help="Destination folder for final release APK.")
    ap.add_argument("--apk-name", default=None, help="Override final APK filename.")
    args = ap.parse_args()

    cfg = verify_prerequisites()
    env = make_env()
    stage_proj = STAGE_BASE / "seabreeze_project"
    stage_out = STAGE_BASE / "apk_out"

    sync_ascii_stage(stage_proj)
    patch_rapt_fullscreen_cutout()

    renpy_exe = str(RENPY_SDK / "renpy.exe")
    rapt_dir = RENPY_SDK / "rapt"

    # Step 3: Official Ren'Py compile + lint on staged ASCII project
    run_step([renpy_exe, str(stage_proj), "compile"], env=env, cwd=RENPY_SDK, label="3/5 Ren'Py compile")
    run_step([renpy_exe, str(stage_proj), "lint"], env=env, cwd=RENPY_SDK, label="4/5 Ren'Py lint")

    if args.dry_run:
        # Validate RAPT CheckJDK + Configuration + Icon assets in dry-run without touching Desktop
        run_step(
            [str(JDK_HOME / "bin" / "java.exe"), "-classpath", str(rapt_dir / "buildlib"), "CheckJDK", "21"],
            env=env,
            cwd=rapt_dir,
            label="5/5 Dry-run RAPT CheckJDK 21",
        )
        print("\n[DRY-RUN PASS] Toolchain, JDK 21, Ren'Py 8.5.3 compile & lint, pure-ASCII staging, and Android assets are 100% READY.")
        return

    # Full APK build via official Ren'Py CLI `launcher android_build`
    if stage_out.exists():
        shutil.rmtree(stage_out)
    stage_out.mkdir(parents=True, exist_ok=True)

    run_step(
        [renpy_exe, str(RENPY_SDK / "launcher"), "android_build", str(stage_proj), "--destination", str(stage_out)],
        env=env,
        cwd=RENPY_SDK,
        label="5/5 Ren'Py RAPT android_build (Universal Release APK)",
    )

    apks = sorted(stage_out.glob("*-release.apk")) or sorted(stage_out.glob("*.apk"))
    if not apks:
        raise SystemExit(f"[FAIL] No APK produced in {stage_out}")

    built_apk = apks[0]
    run_step(
        [str(JDK_HOME / "bin" / "jarsigner.exe"), "-verify", str(built_apk)],
        env=env,
        label="Verify APK signature (jarsigner -verify)",
    )

    apksigner_bat = RENPY_SDK / "rapt" / "Sdk" / "build-tools" / "35.0.0" / "apksigner.bat"
    if apksigner_bat.exists():
        run_step(
            ["cmd.exe", "/c", str(apksigner_bat), "verify", "--verbose", str(built_apk)],
            env=env,
            label="Verify APK signature (apksigner verify)",
        )

    if args.out:
        final_apk = Path(args.out)
        final_apk.parent.mkdir(parents=True, exist_ok=True)
    else:
        out_dir = Path(args.out_dir)
        out_dir.mkdir(parents=True, exist_ok=True)
        final_name = args.apk_name or f"{cfg['name']}_v{cfg['version']}_release.apk"
        final_apk = out_dir / final_name
    shutil.copy2(built_apk, final_apk)
    size_mb = final_apk.stat().st_size / (1024 * 1024)
    print(f"\n[SUCCESS] Release APK ready: {final_apk} ({size_mb:.2f} MB)")


if __name__ == "__main__":
    main()
