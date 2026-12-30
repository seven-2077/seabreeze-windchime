"""用 Ren'Py 官方分发器生成可直接解压运行的 Windows 游戏。默认隔离预览存档。"""
import argparse
import json
from pathlib import Path
import os
import shutil
import subprocess
import tempfile
import zipfile

from build_android_apk import PROJECT_ROOT as ROOT, ignore_game
from build_reading_content import stage_base, verify_payload
from test_player_experience_regression import find_renpy_sdk


def preview_options(source):
    setting = 'config.save_directory = "ShiomiWindchime-1768001"'
    if source.count(setting) != 1:
        raise ValueError("存档目录与既有版本不一致，停止预览构建")
    return source.replace(setting, 'config.save_directory = "ShiomiWindchime-preview"')


def stage_game(project, release=False):
    game = project / "game"
    shutil.copytree(ROOT / "game", game, ignore=ignore_game)
    if not release:
        opts = game / "options.rpy"
        opts.write_text(preview_options(opts.read_text("utf8")), "utf8")
    stage_base(game / "reading_base", package=True, channel="windows" if release else "windows-preview")


def stage_sdk(sdk):
    source = find_renpy_sdk()
    skip = shutil.ignore_patterns("*.keystore", "*.jks", "*.pem", "*.key", ".git", "saves", "cache",
                                  "*.log", "log.txt", "traceback.txt", "*.save")
    sdk.mkdir()
    for part in ("lib", "renpy", "launcher", "sdk-fonts", "gui", "renpy.app"):
        if (source / part).exists():
            shutil.copytree(source / part, sdk / part, ignore=skip)
    for name in ("renpy.exe", "renpy.py", "renpy.sh", "LICENSE.txt"):
        shutil.copy2(source / name, sdk / name)


def inspect_archive(path, base, release):
    with zipfile.ZipFile(path) as game:
        if game.testzip():
            raise ValueError("压缩包校验失败")
        entries = [p.split("/", 1)[-1] for p in game.namelist()]
        required = ("ShiomiWindchime.exe", "game/archive.rpa", "game/reading_base/manifest.json",
                    "game/reading_base/build.json", "game/python-packages/shiomi/runtime.py",
                    "game/01_reading.rpyc", "game/00_hotpatch_guard.rpyc")
        missing = [name for name in required if name not in entries]
        if missing:
            raise ValueError("成品缺少 " + ", ".join(missing))
        for name in entries:
            if ("game/saves/" in name or "_hotpatch/" in name or name.endswith((".save", ".keystore", ".jks"))
                    or name.startswith(("tools/", "ota/", "game/qa/", "game/zz_probe"))):
                raise ValueError("构建混入不应分发的内容")
        verify_payload(game, base, "windows" if release else "windows-preview")
        print("Windows 成品检查通过", len(entries), "个条目")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out-dir", type=Path, default=ROOT / "output")
    parser.add_argument("--release", action="store_true", help="使用正式版存档目录")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(prefix="shiomi_win_") as d:
        work = Path(d)
        sdk = work / "sdk"
        project = work / "ShiomiWindchime"
        stage_sdk(sdk)
        stage_game(project, args.release)
        env = dict(os.environ, RENPY_PATH_TO_SAVES=str(work / "saves"), SHIOMI_SKIP_AUTO_OTA="1",
                   SDL_VIDEODRIVER="dummy", SDL_AUDIODRIVER="dummy", PYTHONUTF8="1")
        def launch(*args):
            subprocess.run([sdk / "lib/py3-windows-x86_64/python.exe", sdk / "renpy.py", *args],
                           cwd=sdk, env=env, check=True)
        launch(project, "compile")
        launch(project, "lint")
        launch(sdk / "launcher", "distribute", "--package", "win", "--no-update",
               "--destination", work / "build", project)
        pack, = (work / "build").glob("*.zip")
        inspect_archive(pack, project / "game/reading_base", args.release)
        version = json.loads((ROOT / "android.json").read_text("utf8"))["version"]
        build_id = json.loads((project / "game/reading_base/build.json").read_text("utf8"))["code_id"]
        channel = "stable" if args.release else "preview"
        dst = args.out_dir / f"Shiomi-{version}-{build_id[:10]}-windows-{channel}.zip"
        dst.parent.mkdir(exist_ok=True, parents=True)
        with dst.open("xb") as stream, pack.open("rb") as src:
            shutil.copyfileobj(src, stream)
        print("可直接解压运行", dst)


if __name__ == "__main__":
    main()
