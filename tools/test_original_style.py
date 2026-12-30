"""对照作者的改造前源码快照，在独立存档中渲染九个真实界面。"""
from pathlib import Path
import argparse
import shutil
import tempfile
import unittest

from test_reader_scenes import ROOT, run_cases, find_renpy_sdk
from build_android_apk import stage_project
from build_windows import stage_game, preview_options


def capture(out, original):
    sdk = find_renpy_sdk()
    with tempfile.TemporaryDirectory(prefix="shiomi_style_") as temp:
        stage = Path(temp) / "project"
        probe = ROOT / "tools/fixtures/style_reference.rpy"
        if original:
            stage_project(stage, False, original, probe)
            options = stage / "game/options.rpy"
            options.write_text(preview_options(options.read_text("utf8")), "utf8")
        else:
            stage_game(stage)
            (stage / "game/qa").mkdir(exist_ok=True)
            shutil.copyfile(probe, stage / "game/zz_style_reference.rpy")
        shutil.copyfile(ROOT / "ota/manifest.json", stage / "game/qa/manifest.json")
        run_cases(stage, [sdk / "lib/py3-windows-x86_64/python.exe", sdk / "renpy.py", stage],
                  ["legacy_seed"], out.resolve())


class OriginalStyle(unittest.TestCase):
    def test_collage(self):
        text = (ROOT / "game/screens.rpy").read_text("utf8")
        left = text[text.index("screen main_menu()"):text.index("style footer_star_btn is button:")]
        for item, x, y in [("continue",232,435),("start",291,560),("load",282,700),
                           ("gallery",159,848),("music",346,886)]:
            self.assertIn(f'xpos {x}\n        ypos {y}\n        idle "gui/menu_collage/btn_{item}_idle.png"',left)
            self.assertIn(f'hover "gui/menu_collage/btn_{item}_hover.png"',left)
        self.assertEqual(left.count("xsize 420"), 3)
        self.assertIn('action ShowMenu("load")', left)
        self.assertIn('text _("追更更新")',left)
        for offset in (-320, -208, -102):
            self.assertIn(f'yoffset {offset}',left)
        self.assertNotIn('Show("reading_records")',left)
        self.assertIn('action _cont_action', left)
        self.assertIn('at collage_start_anim',left)

    def test_new_actions_stay_inside_postcards(self):
        text = (ROOT / "game/screens.rpy").read_text("utf8")
        postcards = text.split("screen load():",1)[1].split("screen file_slots(",1)[0]
        self.assertIn('use file_slots(_("读取进度"), is_save=False)', postcards)
        for panel in ("reading_records","prefs_maintenance_modal"):
            self.assertIn('action Show("' + panel + '")',postcards)
        for source in ("screens","03_reading_ui","episode_player","ota_updater"):
            code = (ROOT / f"game/{source}.rpy").read_text("utf8")
            self.assertNotIn('连载书架',code)
            self.assertNotIn('进度备份',code)

    def test_original_frames(self):
        text = (ROOT / "game/screens.rpy").read_text("utf8")
        for start, key in (("prefs_maintenance_modal","xsize 860"), ("ota_recap_card","xsize 1180"),
                           ("quick_menu","xpos 664"), ("ota_theater",'追更剧场 · 在线更新')):
            self.assertIn(key,text.split("screen "+start+"(",1)[1].split("\nscreen ",1)[0])
        player = (ROOT / "game/episode_player.rpy").read_text("utf8").split("screen ota_episode_endcard(info):")[1]
        self.assertIn("xsize 1160",player)
        self.assertIn('add "shinkai_bokeh_field"',player)
        self.assertIn('Frame("gui/frame.png", 46, 46, 46, 46)', player)
        quick = text.split("screen quick_menu():",1)[1].split("default quick_menu",1)[0]
        for key in ('ypos -68','ysize 78','xsize (700 if _readonly else 1012)','gui/quick_mist_band.png'):
            self.assertIn(key,quick)
        self.assertEqual(quick.count('style "quick_icon_button"'),9)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--original", type=Path, help="使用改造前源码快照")
    cli.add_argument("--out", type=Path)
    args = cli.parse_args()
    if args.out:
        capture(args.out, args.original)
    else:
        unittest.main(argv=["original_style"],verbosity=2)
