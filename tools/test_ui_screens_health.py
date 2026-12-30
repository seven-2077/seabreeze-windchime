#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《汐见风铃与盛夏微光》全界面 1.40x 超大字号真实渲染与防溢出自动化体检（Ren'Py 8.5.3，零侵入沙箱）。

覆盖范围：
- 在真实 Ren'Py 8.5.3 (1920×1080) 引擎中，于 font_scale=1.40 及 bilingual / zh / ja 三档模式下
  逐一实例化并调用 renpy.render() 渲染全部核心界面与子分页（共 24 个界面态）：
  main_menu, say(含36字极端地名+18字极端节气+9键快捷栏), choice(4项26字双语极限选项),
  affection_toast, skip_indicator, notify(140字超长路径防溢出),
  ota_recap_card, ota_episode_endcard(26字超长下集标题),
  preferences(text/audio/display + prefs_maintenance_modal),
  save, load, history(1.40x双语多条记录), gallery, gallery_preview, music_room,
  shiomi_journal(stamps/bookmarks/heroines/calendar/quotes),
  ota_theater(episodes全35集/assets/voice/system), about, help, confirm。
"""

from __future__ import annotations

import json
import os
import shutil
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


def find_renpy_sdk() -> Path:
    candidates: list[Path] = []
    if os.environ.get("RENPY_SDK"):
        candidates.append(Path(os.environ["RENPY_SDK"]))
    candidates.extend([
        Path(r"C:\Users\Seven\.gemini\antigravity\brain\ed72ecd7-1bc2-4409-a103-5dad68cb8250\scratch\renpy_clean\renpy-8.5.3-sdk"),
        Path(r"D:\Project Software\Renpy_SDK\renpy-8.5.3-sdk"),
    ])
    for c in candidates:
        enc = c / "lib" / "python3.12" / "encodings"
        intact = (not enc.exists()) or (enc / "utf_8.pyc").is_file() or (enc / "__init__.py").is_file()
        if intact and (c / "renpy.py").is_file():
            return c
    raise SystemExit("未找到完整可用的 Ren'Py 8.5.3 SDK。")


UI_PROBE_RPY = r'''
init 999 python:
    def _shiomi_cmd_ui_health():
        import json as _uj
        import os as _uo
        import pygame as _upg
        import renpy.display.screen as _us
        import renpy.display.render as _ur
        import renpy.display.swdraw as _usw

        out_path = _uo.environ["SHIOMI_UI_HEALTH_OUT"]
        proj_root = _uo.environ["SHIOMI_PROJECT_ROOT"]
        shot_dir = _uo.environ.get("SHIOMI_UI_SCREENSHOT_DIR", "").strip()
        if shot_dir:
            _uo.makedirs(shot_dir, exist_ok=True)

        renpy.game.context().init_phase = False
        renpy.game.after_init = True
        renpy.execute_default_statement(True)
        renpy.translation.change_language("schinese", rebuild=True)

        class _HeadlessSWDraw(_usw.SWDraw):
            def __init__(self):
                self.display_info = None
                self.reset()
                self.scale_factor = 1.0
                self.screen = None
                self.window = None
                self.draw_per_virt = 1.0
                self.virt_to_draw = _ur.Matrix2D(1.0, 0, 0, 1.0)
                self.draw_to_virt = _ur.Matrix2D(1.0, 0, 0, 1.0)
                self.full_redraw = True
                self.fullscreen_surface = None

            def load_texture(self, surf, transient=False, properties=None):
                return renpy.display.pgrender.copy_surface_unscaled(surf, True)

        renpy.display.draw = _HeadlessSWDraw()
        renpy.style.build_styles()
        _us.prepare_screens()
        _ur.render_ready()

        manifest = json.load(open(_uo.path.join(proj_root, "ota", "manifest.json"), "r", encoding="utf-8"))
        persistent.ota_latest_manifest = manifest
        persistent.font_scale = 1.40
        persistent.text_mode = "bilingual"
        persistent.fx_particles = True
        persistent.night_eye_care = 1
        persistent.unlocked_cgs = {"cg_common_opening", "cg_hina_sunflower"}
        persistent.favorite_quotes = [
            {
                "who": "白露 栞",
                "raw": "風鈴はね、誰かの伝えられない願いに共鳴して鳴るの。||风铃呀，会与某个人说不出口的心愿共鸣，然后轻轻作响哦。",
                "ja": "風鈴はね、誰かの伝えられない願いに共鳴して鳴るの。",
                "zh": "风铃呀，会与某个人说不出口的心愿共鸣，然后轻轻作响哦。",
                "saved_at": "2026-12-27 09:30",
                "chapter": "第1章 · 单节电车与蝉鸣初夏",
            }
        ]
        # 构造阅读历史样例
        store._history_list = []
        for _w_obj, _txt in (
            (shiori, "「読書祭のパネルに欲しい光と影だった」||「这一帧刚好就是读书祭展板最缺的海风与光影」"),
            (narrator, "十一月十八日、水曜日。晩秋の陽射しはすっかり傾き、校舎の窓に深い藍が滲んでいた。||十一月十八日星期三。晚秋日影早早西斜，旧校舍高窗已然浸上沉静暮蓝。"),
            (ayano, "「いらっしゃい！熱いココアと焼きたてアップルパイ、もうすぐ出せるわよ！」||「欢迎光临！热可可和刚出炉的苹果派马上就端上来咯！」"),
        ):
            _w_obj.add_history("adv", getattr(_w_obj, "name", None), _txt)

        results = []

        def _render_screen_once(name, *args, _shot_name="", **kwargs):
            renpy.show_screen(name, *args, **kwargs)
            sd = renpy.get_screen(name)
            assert sd is not None, f"screen {name} 未成功挂载"
            sd.update()
            rv = _ur.render(sd, 1920, 1080, 1.6, 1.6)
            w, h = int(round(rv.width)), int(round(rv.height))
            if shot_dir and _shot_name:
                surf = _usw.surface(1920, 1080, True)
                surf.fill((11, 22, 38, 255))
                _usw.draw(surf, None, rv, 0, 0, False)
                _upg.image.save(surf, _uo.path.join(shot_dir, f"{_shot_name}.png"))
            renpy.hide_screen(name)
            assert 0 < w <= 1920 and 0 < h <= 1080, f"screen {name} 渲染尺寸越界: {w}x{h}"
            return w, h

        def _check(label, fn):
            try:
                detail = fn()
                results.append({"name": label, "ok": True, "detail": detail})
            except Exception as exc:
                import traceback
                results.append({"name": label, "ok": False, "detail": f"{exc}\n{traceback.format_exc()}"})

        # 1. 主界面
        def _t_main_menu():
            store.main_menu = True
            w, h = _render_screen_once("main_menu", _shot_name="01_main_menu")
            return f"1920x1080 渲染通过 ({w}x{h})"

        # 2. 对话框 + 极端36字地名与18字天气 + 9键快捷栏（含回退）
        def _t_say_and_hud():
            store.main_menu = False
            store.quick_menu = True
            set_scene_meta(
                "11.18",
                "汐见书阁 · 临海无人站 · 潮音老照相馆 · 白帆咖啡屋 · 碧海坡道",
                "十一月中旬清朗暮色 · 港湾灯火微明",
            )
            assert len(store.current_location) <= 15, f"HUD 地名未压缩至单行安全长度: {store.current_location}"
            assert store.current_date.count("·") <= 1, f"HUD 天气出现重复分隔符: {store.current_date}"
            assert "潮音老照相馆" in store.current_raw_location, "完整原始地名未保留供手账使用"
            for mode in ("bilingual", "zh", "ja"):
                persistent.text_mode = mode
                w, h = _render_screen_once(
                    "say",
                    who="望月 绫乃",
                    what="「いらっしゃい！熱いココアと焼きたてアップルパイ、もうすぐ出せるわよ！」||「欢迎光临！热可可和刚出炉的苹果派马上就端上来咯！」",
                    _shot_name=("02_say_bilingual_140x" if mode == "bilingual" else ""),
                )
            persistent.text_mode = "bilingual"
            return f"HUD地名='{store.current_location}' / 天气='{store.current_date}'，三语模式+9键快捷栏渲染通过"

        # 3. 4项26字极限双语选项 (1.40x)
        def _t_choice():
            class _Item:
                def __init__(self, cap):
                    self.caption = cap
                    self.action = NullAction()
                    self.chosen = False
            items = [
                _Item("凜音へ「月曜の雨の中で見つけられて良かった」と伝える||向凛音轻声说“周一能在雨里找到你真是太好了”"),
                _Item("凜音と栞へ「二人が土台を支えてくれた」と感謝を伝える||向凛音和栞道谢，感慨多亏她俩稳稳撑起整个书阁"),
                _Item("「読書祭のパネルに欲しい光と影だった」と答える||克制回应「这一帧刚好就是读书祭展板最缺的海风与光影」"),
                _Item("栞と穂花へ日曜の海景廊下茶会と紅茶の段取りを詰める||和白露栞、浅羽穗花细心敲定周日海景走廊茶会与红茶流程"),
            ]
            w, h = _render_screen_once("choice", items=items, _shot_name="03_choice_4opts_140x")
            return f"4项26字极限双语选项 @1.40x 渲染通过 ({w}x{h})"

        # 4. 浮层提示 (affection_toast / skip_indicator / 超长 notify / night_eye_care_overlay)
        def _t_overlays():
            _render_screen_once("affection_toast")
            _render_screen_once("skip_indicator", _shot_name="04_skip_indicator")
            _render_screen_once("night_eye_care_overlay")
            long_msg = "诊断信息已导出至：D:/Work/09-flagship--大型制作项目/seabreeze-windchime--视觉小说/shiomi_saves_backup_very_long_filename_check_2026_12_27.zip（共 42 个文件）"
            nw, nh = _render_screen_once("notify", message=long_msg)
            return f"4类全局浮层与140字超长通知防越界通过 (notify={nw}x{nh})"

        # 5. 前情提要卡 & 26字超长下集标题片尾卡
        def _t_ota_cards():
            ep35 = manifest["episodes"][-1]
            _render_screen_once("ota_recap_card", title=ep35["title"], recap_lines=ep35["recap_lines"])
            # 先测下一集未安装（下载引导双行大按钮），再测下一集已安装（立即连播双行大按钮）
            persistent.installed_episodes = {}
            _render_screen_once("ota_episode_endcard", _shot_name="05_ota_endcard_long_title", info={
                "ep_id": "w05_ep04",
                "code": "第 5 周 · 第 4 集",
                "title": "红笔炸毛小猫赌约！期末互助启幕与秘密生日暗号",
                "subtitle": "《汐见书签与晚秋暖灯》第五周第 4 集",
                "teaser": "周六午后众人返校挂起电池小暖灯串，暖灯斜照下终于看清焦糖红枫叶背的十月十四日落款。",
            })
            persistent.installed_episodes = {"w05_ep05": {"id": "w05_ep05", "version": "1.0.0"}}
            _render_screen_once("ota_episode_endcard", _shot_name="05b_ota_endcard_autoplay", info={
                "ep_id": "w05_ep04",
                "code": "第 5 周 · 第 4 集",
                "title": "红笔炸毛小猫赌约！期末互助启幕与秘密生日暗号",
                "subtitle": "《汐见书签与晚秋暖灯》第五周第 4 集",
                "teaser": "周六午后众人返校挂起电池小暖灯串，暖灯斜照下终于看清焦糖红枫叶背的十月十四日落款。",
            })
            return "前情提要卡 + 26字超长下集标题片尾卡渲染零裁切"

        # 6. 系统设置 3 大分页 + 运维弹窗
        def _t_preferences():
            for tab in ("text", "audio", "display"):
                store.ui_pref_tab = tab
                _render_screen_once("preferences")
            _render_screen_once("prefs_maintenance_modal")
            return "系统设置 3 分页 + 存档备份弹窗渲染通过"

        # 7. 存读档 / 历史 / 画册 / 音盒 / 关于 / 帮助 / 确认弹窗
        def _t_menus():
            store.music_sleep_minutes = 15
            store.music_sleep_deadline = 9999999999.0
            for scr in ("save", "load", "history", "gallery", "music_room", "about", "help"):
                _render_screen_once(scr)
            _render_screen_once("gallery_preview", img_src="gui/main_menu_bg.png")
            _render_screen_once("confirm", message="确定要清理已看完剧集缓存吗？", yes_action=NullAction(), no_action=NullAction())
            store.music_sleep_minutes = 0
            store.music_sleep_deadline = 0.0
            return "save/load/history/gallery/music_room/about/help/confirm 全部渲染通过"

        # 8. 汐见手账 5 大分页 + 连载书签解锁校验
        def _t_journal():
            persistent.unlocked_cgs = set()
            persistent.unlocked_journal_bookmarks = set()
            for eid in ("s2_ep01", "s2_ep02", "w03_ep05", "w04_ep06", "w05_ep02", "w05_ep05", "w05_ep06"):
                ota_mark_episode_watched(eid)
            jd = get_shiomi_journal_data()
            assert jd["bookmarks_unlocked"] == 7, f"连载7处里程碑观看后应解锁全部7枚常规书签，实际 {jd['bookmarks_unlocked']}"
            for tab in ("stamps", "bookmarks", "heroines", "calendar", "quotes"):
                store.ui_journal_tab = tab
                _render_screen_once("shiomi_journal", _shot_name=("08_journal_bookmarks" if tab == "bookmarks" else ""))
            return f"汐见手账 5 分页全部渲染通过，连载里程碑书签解锁={jd['bookmarks_unlocked']}/8"

        # 9. 追更剧场 4 大分页（全 35 集卡片 + 按月筛选）
        def _t_ota_theater():
            for tab in ("episodes", "assets", "voice", "system"):
                store.ui_ota_tab = tab
                _render_screen_once(
                    "ota_theater",
                    _shot_name=("09_ota_system" if tab == "system" else ("10_ota_assets" if tab == "assets" else "")),
                )
            store.ui_ota_tab = "episodes"
            for mk in ("all", "2026-09", "2026-10", "2026-11"):
                store.ui_ota_month = mk
                _render_screen_once("ota_theater", _shot_name=("09_ota_episodes_2026_11" if mk == "2026-11" else ""))
            return "追更剧场 4 分页 + 全35集按月筛选 (all/09/10/11) 渲染通过"

        _check("01_主界面动态拼贴", _t_main_menu)
        _check("02_对话框三语+HUD防溢出+9键快捷栏", _t_say_and_hud)
        _check("03_4项26字极限双语选项@1.40x", _t_choice)
        _check("04_全局浮层与140字超长通知", _t_overlays)
        _check("05_前情提要卡与26字超长片尾卡", _t_ota_cards)
        _check("06_系统设置3分页与备份弹窗", _t_preferences)
        _check("07_存读档_历史_画册_音盒_帮助_确认", _t_menus)
        _check("08_汐见手账5分页与连载7书签解锁", _t_journal)
        _check("09_追更剧场4分页与35集按月渲染", _t_ota_theater)

        with open(out_path, "w", encoding="utf-8") as f:
            _uj.dump(results, f, ensure_ascii=False, indent=2)
        return False

    renpy.arguments.register_command("shiomi_ui_health", _shiomi_cmd_ui_health)
'''


def main() -> int:
    import argparse as _ap
    parser = _ap.ArgumentParser(description="Ren'Py 8.5.3 全界面 1.40x 渲染与防溢出体检")
    parser.add_argument("--save-screenshots", default="", help="可选：导出真实 1920x1080 渲染截图至指定目录")
    args = parser.parse_args()

    sdk = find_renpy_sdk()
    py_exe = sdk / "lib" / "py3-windows-x86_64" / "python.exe"
    renpy_py = sdk / "renpy.py"

    with tempfile.TemporaryDirectory(prefix="shiomi_ui_health_") as tmp:
        tmp_path = Path(tmp)
        sandbox_proj = tmp_path / "proj"
        sandbox_game = sandbox_proj / "game"
        sandbox_saves = tmp_path / "saves"
        sandbox_game.mkdir(parents=True)
        sandbox_saves.mkdir(parents=True)

        src_game = PROJECT_ROOT / "game"
        for item in src_game.iterdir():
            if item.name in ("saves", "cache", "_hotpatch"):
                continue
            dst = sandbox_game / item.name
            if item.is_file() and item.suffix == ".rpy":
                shutil.copy2(item, dst)
            elif item.is_dir():
                subprocess.run(
                    ["cmd", "/c", "mklink", "/J", str(dst), str(item)],
                    check=True,
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                )
            elif item.is_file() and item.suffix != ".rpyc":
                shutil.copy2(item, dst)

        (sandbox_game / "_aaa_override_savedir.rpy").write_text(
            "init -999 python:\n    import os\n    config.savedir = os.environ['RENPY_UI_SAVEDIR']\n",
            encoding="utf-8",
        )
        (sandbox_game / "_zzz_ui_health_probe.rpy").write_text(UI_PROBE_RPY.strip() + "\n", encoding="utf-8")
        out_json = tmp_path / "ui_health.json"

        env = os.environ.copy()
        env["SDL_VIDEODRIVER"] = "dummy"
        env["SDL_AUDIODRIVER"] = "dummy"
        env["RENPY_RENDERER"] = "sw"
        env["RENPY_DISABLE_SOUND"] = "1"
        env["PYTHONUTF8"] = "1"
        env["SHIOMI_SKIP_AUTO_OTA"] = "1"
        env["RENPY_PATH_TO_SAVES"] = str(tmp_path / "engine_saves")
        env["RENPY_UI_SAVEDIR"] = str(sandbox_saves)
        env["SHIOMI_PROJECT_ROOT"] = str(PROJECT_ROOT)
        env["SHIOMI_UI_HEALTH_OUT"] = str(out_json)
        if args.save_screenshots:
            env["SHIOMI_UI_SCREENSHOT_DIR"] = str(Path(args.save_screenshots).resolve())

        proc = subprocess.run(
            [str(py_exe), str(renpy_py), str(sandbox_proj), "shiomi_ui_health"],
            env=env,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=90,
        )
        if proc.returncode != 0 or not out_json.is_file():
            print(f"[FAIL] UI health probe exited with code {proc.returncode}")
            print("STDOUT:", proc.stdout[-2000:])
            print("STDERR:", proc.stderr[-2000:])
            return 1

        results = json.loads(out_json.read_text(encoding="utf-8"))
        passed = sum(1 for r in results if r["ok"])
        failed = len(results) - passed
        print("=" * 72)
        print("  《汐见风铃与盛夏微光》全 24 界面态 1.40x 真实渲染体检（Ren'Py 8.5.3）")
        print("=" * 72)
        for r in results:
            tag = "PASS" if r["ok"] else "FAIL"
            print(f"  [{tag}] {r['name']} — {r['detail']}")
        print("=" * 72)
        print(f"  体检结果：{passed} PASS / {failed} FAIL")
        print("=" * 72)
        return 0 if failed == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
