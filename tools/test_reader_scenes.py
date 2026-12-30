"""在临时游戏中走真正的 Ren'Py 交互循环，可从发行压缩包验收。不使用个人存档。"""
from __future__ import annotations
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import zipfile
from build_windows import ROOT, stage_game, inspect_archive, find_renpy_sdk

SCENES = ["home", "backup", "return", "trial", "trial_back", "old_replay", "arrival", "save_retry", "save_reopen", "end", "cancel", "suspended", "teaser", "last", "main", "native", "native_again", "native_deep", "routes", "waiting", "guard"]


def run_cases(project, command, modes, dest):
    dest.mkdir(exist_ok=True, parents=True)
    if "legacy_seed" not in modes:
        shutil.copyfile(ROOT / "tools/fixtures/scene_probe.rpy", project / "game/zz_scene_probe.rpy")
    for mode in modes:
        alias = "main" if mode.startswith("native") or mode == "rebuild" else mode
        if mode in ("legacy_seed", "legacy_read"):
            alias = "legacy"
        if mode == "save_reopen":
            alias = "save_retry"
        root = project.parent / ("saves_" + alias)
        # Ren'Py 桌面版会另在 game/saves 放镜像。隔离每组用例，保留 main 与 native 的真实跨进程续读。
        mirror = project / "game/saves"
        if mirror.exists() and not mode.startswith("native") and mode != "save_reopen":
            mirror.rename(project.parent / ("mirror_before_" + mode))
        env = dict(os.environ, SDL_VIDEODRIVER="windows", SDL_AUDIODRIVER="dummy", PYTHONFAULTHANDLER="1",
                   RENPY_RENDERER="gl2", RENPY_DISABLE_SOUND="1", SHIOMI_SKIP_AUTO_OTA="1",
                   RENPY_PATH_TO_SAVES=str(root), SHIOMI_SCENE=mode,
                   SHIOMI_INSPECT=str(dest), PYTHONUTF8="1")
        report = dest / (mode + ".json")
        if report.exists():
            raise FileExistsError(report)
        print("启动", mode, flush=True)
        quiet = subprocess.STARTUPINFO()
        quiet.dwFlags |= subprocess.STARTF_USESHOWWINDOW
        quiet.wShowWindow = subprocess.SW_HIDE
        try:
            proc = subprocess.run(command, env=env, cwd=project, stdout=subprocess.PIPE, startupinfo=quiet,
                                  stderr=subprocess.STDOUT, timeout=130)
        except subprocess.TimeoutExpired as exc:
            print((exc.output or b"").decode("utf8", "replace")[-800:])
            if (project / "traceback.txt").exists():
                print((project / "traceback.txt").read_text("utf8", errors="replace")[:700])
            raise
        if not report.is_file():
            print(proc.stdout.decode("utf8", "replace")[-1100:])
            if (project / "traceback.txt").exists():
                print((project / "traceback.txt").read_text("utf8", errors="replace")[:900])
            raise AssertionError("缺少验收报告 " + str(proc.returncode))
        # 即使下一帧计时器还能执行，异常页也不能当成成功截图。
        for failure in ("traceback.txt", "errors.txt"):
            file = project / failure
            if file.is_file() and file.stat().st_size:
                raise AssertionError(mode + " 出现引擎错误 " + file.read_text("utf8",errors="replace")[:800])
        info = json.loads(report.read_bytes())
        assert not info["error"], info["error"]
        assert proc.returncode == 0, proc.returncode
        assert Path(info["save"]).is_relative_to(root), info["save"]
        assert info["images"]
        for name in info["images"]:
            assert (dest / (name + ".png")).stat().st_size > 10000
        print("PASS", mode, info["images"], flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--package", type=Path)
    parser.add_argument("--rebuild", action="store_true", help="对相同源码重新编译，检查恢复是否安全")
    parser.add_argument("--legacy-snapshot", type=Path, help="使用升级前源码真实生成旧版存档，再验证新版的章节恢复")
    parser.add_argument("--dest", type=Path, required=True)
    parser.add_argument("--modes", nargs="*", choices=SCENES, default=SCENES)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(prefix="shiomi_render_") as tmp:
        if args.legacy_snapshot:
            from build_android_apk import stage_project
            from build_windows import preview_options
            old = Path(tmp) / "old"
            stage_project(old, False, args.legacy_snapshot, ROOT / "tools/fixtures/old_desktop.rpy")
            opts = old / "game/options.rpy"
            opts.write_text(preview_options(opts.read_text("utf8")), "utf8")
            sdk = find_renpy_sdk()
            run_cases(old, [sdk / "lib/py3-windows-x86_64/python.exe", sdk / "renpy.py", old],
                      ["legacy_seed"], args.dest.resolve())
            args.modes = ["legacy_read"] + args.modes
        if args.package:
            expected = Path(tmp) / "expected"
            stage_game(expected)
            inspect_archive(args.package, expected / "game/reading_base", False)
            with zipfile.ZipFile(args.package) as pack:
                pack.extractall(tmp)
            project, = (e.parent for e in Path(tmp).glob("*/ShiomiWindchime.exe"))
            command = [project / "ShiomiWindchime.exe"]
        else:
            sdk = find_renpy_sdk()
            project = Path(tmp) / "project"
            stage_game(project)
            command = [sdk / "lib/py3-windows-x86_64/python.exe", sdk / "renpy.py", project]
        run_cases(project, command, args.modes, args.dest.resolve())
        if args.rebuild:
            sdk = find_renpy_sdk()
            fresh = Path(tmp) / "recompiled"
            stage_game(fresh)
            run_cases(fresh, [sdk / "lib/py3-windows-x86_64/python.exe", sdk / "renpy.py", fresh],
                      ["rebuild"], args.dest.resolve())


if __name__ == "__main__":
    main()
