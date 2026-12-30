"""Scan all game/script_*.rpy and ota/source/*.json for the 10 longest bilingual
dialogue lines and measure their real rendered heights in Ren'Py 8.5.3 at
persistent.font_scale = 1.40 against the `say` screen safe-zone height (256 px).

Usage:
    python tools/test_long_lines.py --renpy-sdk "<RENPY_SDK_DIR>"
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
except Exception:
    pass

PROJECT_ROOT = Path(__file__).resolve().parent.parent
SAFE_BOX_WIDTH = 1320
SAFE_BOX_HEIGHT = 256
TOP_N = 10

# Match double-quoted Ren'Py dialogue strings containing "||"
_RPY_BILINGUAL_RE = re.compile(r'"((?:[^"\\]|\\.)*\|\|(?:[^"\\]|\\.)*)"')


def _unescape_rpy_str(s: str) -> str:
    return (
        s.replace(r"\"", '"')
        .replace(r"\\", "\\")
        .replace(r"\n", "\n")
        .replace(r"\t", "\t")
    )


def collect_bilingual_lines(project_root: Path) -> list[dict]:
    items: list[dict] = []

    # 1. Scan game/script_*.rpy
    game_dir = project_root / "game"
    for rpy in sorted(game_dir.glob("script_*.rpy")):
        text = rpy.read_text(encoding="utf-8", errors="replace")
        for lineno, line in enumerate(text.splitlines(), start=1):
            stripped = line.strip()
            if not stripped or stripped.startswith("#"):
                continue
            for m in _RPY_BILINGUAL_RE.finditer(stripped):
                raw = _unescape_rpy_str(m.group(1))
                ja, zh = raw.split("||", 1)
                ja, zh = ja.strip(), zh.strip()
                if not ja or not zh:
                    continue
                items.append({
                    "source": f"game/{rpy.name}:{lineno}",
                    "text": raw,
                    "ja": ja,
                    "zh": zh,
                    "score": len(ja) * 1.15 + len(zh),
                })

    # 2. Scan ota/source/*.json
    ota_src_dir = project_root / "ota" / "source"
    if ota_src_dir.is_dir():
        def _walk_steps(steps: list, src_name: str):
            for idx, st in enumerate(steps or []):
                if not isinstance(st, dict):
                    continue
                op = str(st.get("op") or "").strip().lower()
                if op == "say":
                    raw = str(st.get("text") or "")
                    if "||" in raw:
                        ja, zh = raw.split("||", 1)
                        ja, zh = ja.strip(), zh.strip()
                        if ja and zh:
                            sid = st.get("id") or f"step#{idx}"
                            items.append({
                                "source": f"ota/source/{src_name}:{sid}",
                                "text": raw,
                                "ja": ja,
                                "zh": zh,
                                "score": len(ja) * 1.15 + len(zh),
                            })
                elif op == "choice":
                    for opt in st.get("options") or []:
                        if isinstance(opt, dict) and opt.get("steps"):
                            _walk_steps(opt["steps"], src_name)

        for jp in sorted(ota_src_dir.glob("*.json")):
            try:
                data = json.loads(jp.read_text(encoding="utf-8"))
                _walk_steps(data.get("script") or [], jp.name)
            except Exception as exc:
                print(f"[WARN] Failed to parse {jp}: {exc}", file=sys.stderr)

    # Deduplicate by exact text, keeping highest score
    seen: set[str] = set()
    unique: list[dict] = []
    for it in sorted(items, key=lambda x: x["score"], reverse=True):
        if it["text"] not in seen:
            seen.add(it["text"])
            unique.append(it)
    return unique


def _is_intact_renpy_sdk(sdk_dir: Path) -> bool:
    exe = sdk_dir / ("renpy.exe" if os.name == "nt" else "renpy.sh")
    if not (exe.is_file() or (sdk_dir / "renpy.py").is_file()):
        return False
    enc_dir = sdk_dir / "lib" / "python3.12" / "encodings"
    if enc_dir.exists() and not ((enc_dir / "utf_8.pyc").is_file() or (enc_dir / "__init__.py").is_file()):
        return False
    return True


def find_renpy_sdk(cli_sdk: str | None) -> Path:
    candidates: list[Path] = []
    if cli_sdk:
        candidates.append(Path(cli_sdk))
    if os.environ.get("RENPY_SDK"):
        candidates.append(Path(os.environ["RENPY_SDK"]))
    candidates.extend([
        Path(r"C:\Users\Seven\.gemini\antigravity\brain\ed72ecd7-1bc2-4409-a103-5dad68cb8250\scratch\renpy_clean\renpy-8.5.3-sdk"),
        Path(r"D:\Project Software\Renpy_SDK\renpy-8.5.3-sdk"),
    ])
    for c in candidates:
        if _is_intact_renpy_sdk(c):
            return c
    raise SystemExit(
        "Intact Ren'Py 8.5.3 SDK not found (checked encodings/utf_8.pyc). Pass --renpy-sdk <path> or set RENPY_SDK."
    )


_PROBE_RPY = r'''
init 999 python:
    def _shiomi_cmd_long_lines():
        import json as _ll_json
        import os as _ll_os
        import renpy.display.text as _ll_text
        import renpy.text.text as _ll_rt
        import renpy.display.screen as _ll_screen

        _in_path = _ll_os.environ.get("SHIOMI_LONG_LINES_IN", "")
        _out_path = _ll_os.environ.get("SHIOMI_LONG_LINES_OUT", "")
        if not (_in_path and _out_path and _ll_os.path.isfile(_in_path)):
            return False

        with open(_in_path, "r", encoding="utf-8") as _f:
            _payload = _ll_json.load(_f)

        _prev_scale = persistent.font_scale
        _prev_mode = persistent.text_mode
        persistent.font_scale = 1.40
        store.show_hud_ribbon = True
        store.current_date_num = "08.15"
        store.current_location = "汐见町 · 临海电车坡道"
        store.current_date = "晴 · 海风微暖"
        store.main_menu = False
        store._in_replay = False
        store.quick_menu = True

        renpy.game.context().init_phase = False
        renpy.game.after_init = True
        _ll_screen.prepare_screens()

        _bi_ja_sz, _bi_zh_sz, _mono_sz, _bi_gap, _bi_ls, _mono_ls = get_say_text_metrics()

        def _measure_text(txt, sz, ls, w=1320):
            t = _ll_text.Text(
                txt,
                font=gui.text_font,
                size=sz,
                xmaximum=w,
                line_spacing=ls,
                outlines=[(2, "#0B162CD8", 0, 2)],
                slow=False,
            )
            t.update()
            lay = _ll_rt.Layout(t, w, 1080, {}, size_only=True, drawable_res=False)
            lw, lh = lay.size
            return int(round(lw)), int(round(lh))

        _results = []
        for _item in _payload["lines"]:
            _raw = _item["text"]
            _ja, _zh = split_bilingual(_raw)

            persistent.text_mode = "bilingual"
            renpy.show_screen("say", who="白露 栞", what=_raw)
            _sd = renpy.get_screen("say")
            if _sd is not None:
                _sd.update()
            renpy.hide_screen("say")

            _ja_w, _ja_h = _measure_text(_ja, _bi_ja_sz, _bi_ls)
            _zh_w, _zh_h = _measure_text(_zh, _bi_zh_sz, max(2, _bi_ls - 1))
            _bi_total_h = _ja_h + _bi_gap + _zh_h

            _, _mono_ja_h = _measure_text(_ja, _mono_sz, _mono_ls)
            _, _mono_zh_h = _measure_text(_zh, _mono_sz, _mono_ls)

            _results.append({
                "source": _item["source"],
                "ja_len": len(_ja),
                "zh_len": len(_zh),
                "bi_ja_sz": _bi_ja_sz,
                "bi_zh_sz": _bi_zh_sz,
                "bi_ja_h": _ja_h,
                "bi_zh_h": _zh_h,
                "bi_gap": _bi_gap,
                "bi_total_h": _bi_total_h,
                "mono_ja_h": _mono_ja_h,
                "mono_zh_h": _mono_zh_h,
                "max_h": max(_bi_total_h, _mono_ja_h, _mono_zh_h),
                "pass": max(_bi_total_h, _mono_ja_h, _mono_zh_h) <= 256,
                "preview": _zh[:36],
            })

        persistent.font_scale = _prev_scale
        persistent.text_mode = _prev_mode

        with open(_out_path, "w", encoding="utf-8") as _f:
            _ll_json.dump({
                "font_scale": 1.40,
                "safe_height": 256,
                "bi_ja_sz": _bi_ja_sz,
                "bi_zh_sz": _bi_zh_sz,
                "mono_sz": _mono_sz,
                "results": _results,
            }, _f, ensure_ascii=False, indent=2)
        return False

    renpy.arguments.register_command("shiomi_long_lines", _shiomi_cmd_long_lines)
'''


def main() -> int:
    parser = argparse.ArgumentParser(description="Scan longest lines at font_scale=1.40 in Ren'Py 8.5.3")
    parser.add_argument("--renpy-sdk", default=None, help="Path to Ren'Py 8.5.3 SDK directory")
    parser.add_argument("--top", type=int, default=TOP_N, help="Number of longest lines to test (default 10)")
    args = parser.parse_args()

    sdk_dir = find_renpy_sdk(args.renpy_sdk)
    py_exe = sdk_dir / "lib" / "py3-windows-x86_64" / "python.exe"
    renpy_py = sdk_dir / "renpy.py"
    renpy_exe = sdk_dir / ("renpy.exe" if os.name == "nt" else "renpy.sh")

    all_lines = collect_bilingual_lines(PROJECT_ROOT)
    if not all_lines:
        print("[FAIL] No bilingual dialogue lines found!", file=sys.stderr)
        return 1

    top_lines = all_lines[: args.top]
    print(f"Scanned {len(all_lines)} unique bilingual lines; testing top {len(top_lines)} at font_scale=1.40...")

    import shutil as _shutil

    with tempfile.TemporaryDirectory(prefix="shiomi_ll_") as tmpdir:
        tmp_path = Path(tmpdir)
        sandbox_proj = tmp_path / "proj"
        sandbox_game = sandbox_proj / "game"
        sandbox_saves = tmp_path / "saves"
        sandbox_game.mkdir(parents=True, exist_ok=True)
        sandbox_saves.mkdir(parents=True, exist_ok=True)

        src_game = PROJECT_ROOT / "game"
        for item in src_game.iterdir():
            if item.name in ("saves", "cache", "_hotpatch"):
                continue
            dst = sandbox_game / item.name
            if item.is_file() and item.suffix == ".rpy":
                _shutil.copy2(item, dst)
            elif item.is_dir():
                if os.name == "nt":
                    subprocess.run(
                        ["cmd", "/c", "mklink", "/J", str(dst), str(item)],
                        check=True,
                        stdout=subprocess.DEVNULL,
                        stderr=subprocess.DEVNULL,
                    )
                else:
                    os.symlink(item, dst, target_is_directory=True)
            elif item.is_file() and item.suffix != ".rpyc":
                _shutil.copy2(item, dst)

        (sandbox_game / "_aaa_override_savedir.rpy").write_text(
            "init -999 python:\n    import os\n    config.savedir = os.environ['RENPY_LL_SAVEDIR']\n",
            encoding="utf-8",
        )
        (sandbox_game / "_tmp_long_lines_probe.rpy").write_text(_PROBE_RPY.strip() + "\n", encoding="utf-8")

        in_json = tmp_path / "in.json"
        out_json = tmp_path / "out.json"
        in_json.write_text(json.dumps({"lines": top_lines}, ensure_ascii=False), encoding="utf-8")

        env = os.environ.copy()
        env["SDL_VIDEODRIVER"] = "dummy"
        env["SDL_AUDIODRIVER"] = "dummy"
        env["PYTHONUTF8"] = "1"
        env["RENPY_VARIANT"] = "phone"
        env["SHIOMI_SKIP_AUTO_OTA"] = "1"
        env["RENPY_PATH_TO_SAVES"] = str(tmp_path / "engine_saves")
        env["RENPY_LL_SAVEDIR"] = str(sandbox_saves)
        env["SHIOMI_LONG_LINES_IN"] = str(in_json)
        env["SHIOMI_LONG_LINES_OUT"] = str(out_json)

        if py_exe.is_file() and renpy_py.is_file():
            cmd = [str(py_exe), str(renpy_py), str(sandbox_proj), "shiomi_long_lines"]
        else:
            cmd = [str(renpy_exe), str(sandbox_proj), "shiomi_long_lines"]

        proc = subprocess.run(
            cmd,
            env=env,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=90,
        )
        if proc.returncode != 0 or not out_json.is_file():
            print(f"[FAIL] Ren'Py probe exited with code {proc.returncode}", file=sys.stderr)
            if proc.stdout:
                print(proc.stdout[-2000:], file=sys.stderr)
            if proc.stderr:
                print(proc.stderr[-2000:], file=sys.stderr)
            return 1

        report = json.loads(out_json.read_text(encoding="utf-8"))

    safe_h = report["safe_height"]
    print(
        f"\nRen'Py 8.5.3 Real Render Report (font_scale={report['font_scale']}, "
        f"bi={report['bi_ja_sz']}/{report['bi_zh_sz']}px, mono={report['mono_sz']}px, safe_h={safe_h}px):"
    )
    print("-" * 108)
    print(f"{'#':>2}  {'Status':<6}  {'Bi_H':>5}  {'JA_H':>5}  {'ZH_H':>5}  {'Source':<36}  Preview")
    print("-" * 108)
    failed = 0
    for idx, r in enumerate(report["results"], start=1):
        ok = r["pass"]
        if not ok:
            failed += 1
        tag = "PASS" if ok else "CLIP!"
        print(
            f"{idx:>2}  {tag:<6}  {r['bi_total_h']:>4}px {r['mono_ja_h']:>4}px {r['mono_zh_h']:>4}px  "
            f"{r['source']:<36}  {r['preview']}"
        )
    print("-" * 108)
    max_observed = max(r["max_h"] for r in report["results"])
    print(f"Max rendered height: {max_observed}px / {safe_h}px | Failed: {failed}/{len(report['results'])}")
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
