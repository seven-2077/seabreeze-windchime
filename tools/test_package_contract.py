"""新包启动和构建隔离测试。仅用内存模板和虚构目录。"""
from pathlib import Path
import json
import unittest
import tempfile

import build_android_apk as builder


class PackageTests(unittest.TestCase):
    def test_no_external_scripts(self):
        fixture = """def predefined_searchpath(commondir):
    searchpath = ["base"]
    if True:
        if "ANDROID_PUBLIC" in os.environ:
            android_game = os.path.join(os.environ["ANDROID_PUBLIC"], "game")
            if os.path.isdir(android_game):
                searchpath.insert(0, android_game)
        for p in ("pack1", "pack2"):
            searchpath.append(p)
    return searchpath
"""
        import os
        from unittest.mock import patch
        with tempfile.TemporaryDirectory() as d, patch.dict(os.environ, ANDROID_PUBLIC=d):
            (Path(d) / "game").mkdir()
            code = builder.patch_android_search(fixture)
            ns = {"os": os}
            exec(code, ns)
            self.assertEqual(ns["predefined_searchpath"]("common"), ["base", "pack1", "pack2"])
            with self.assertRaises(ValueError):
                builder.patch_android_search("unknown SDK")

    def test_android_audio_lifecycle(self):
        # 横竖屏切换时不能让背景线程给已经暂停的 SDL 音频设备排队。
        from test_player_experience_regression import find_renpy_sdk
        sdk = find_renpy_sdk()
        engine = (sdk / "renpy/audio/audio.py").read_text("utf8")
        self.assertIn("if not renpy.config.audio_periodic_thread:\n        periodic_pass()\n        return", engine)
        source = (builder.PROJECT_ROOT / "game/options.rpy").read_text("utf8")
        mobile = builder.android_options(source)
        self.assertEqual(mobile.count("define config.audio_periodic_thread = False"), 1)
        self.assertTrue(mobile.startswith(source))
        self.assertNotIn("audio_periodic_thread", source)
        with self.assertRaises(ValueError):
            builder.android_options(mobile)

    def test_android_half_started_runtime_only_reinstalls_engine(self):
        from test_player_experience_regression import find_renpy_sdk
        java = (find_renpy_sdk() / "rapt/prototype/renpyandroid/src/main/java/org/renpy/android/PythonSDLActivity.java").read_text("utf8")
        patched = builder.guard_bootstrap(java)
        self.assertIn("SHIOMI_ENGINE", patched)
        self.assertIn("incomplete", patched)
        self.assertIn("renpy/bootstrap.pyc", patched)
        start = patched.index("void preparePython")
        hide = patched.index("void hidePresplash")
        self.assertLess(patched.index('putBoolean("pending", true)', start), patched.index('unpackData("private"', start))
        self.assertGreater(patched.index('putBoolean("pending", false)'), hide)
        self.assertEqual(patched.count("recursiveDelete("), java.count("recursiveDelete("))
        self.assertEqual(patched.count("saves"), java.count("saves"))
        with self.assertRaises(ValueError):
            builder.guard_bootstrap(patched)
        with self.assertRaises(ValueError):
            builder.guard_bootstrap("unknown SDK")

    def test_only_isolated_paths(self):
        self.assertTrue(builder.ignore_game("", ["saves", "_hotpatch", "foo.rpyc", "cache", "main.rpy"]) ==
                        {"saves", "_hotpatch", "foo.rpyc", "cache"})
        self.assertNotIn("android.keystore", builder.ROOT_ANDROID_FILES)
        self.assertNotIn("bundle.keystore", builder.ROOT_ANDROID_FILES)
        self.assertEqual(builder.PROJECT_ROOT, Path(__file__).resolve().parents[1])

    def test_desktop_isolation(self):
        import build_windows as windows
        original = (builder.PROJECT_ROOT / "game/options.rpy").read_text("utf8")
        self.assertIn('config.save_directory = "ShiomiWindchime-preview"', windows.preview_options(original))
        self.assertNotIn('config.save_directory = "ShiomiWindchime-1768001"', windows.preview_options(original))
        with self.assertRaises(ValueError):
            windows.preview_options("no identity")
        self.assertIn("reading_base", builder.ignore_game("", ["reading_base"]))

    def test_build_fingerprint(self):
        from build_reading_content import code_identity
        with tempfile.TemporaryDirectory() as d:
            base = Path(d)
            source = base / "script.rpy"
            source.write_bytes(b"label start:\r\n    return\r\n")
            old = code_identity(base)
            source.write_bytes(b"label start:\n    return\n")
            self.assertEqual(code_identity(base), old)
            source.write_bytes(b"label start:\n    pass\n")
            self.assertNotEqual(code_identity(base), old)

    def test_core_scripts_prove_which_copy_was_loaded(self):
        import sys
        from build_reading_content import stamp_core, ROOT
        sys.path.insert(0, str(ROOT / "game/python-packages"))
        from shiomi import runtime
        with tempfile.TemporaryDirectory() as tmp:
            game = Path(tmp)
            for name in ("options", "screens", "ota_updater", "definitions", "episode_player"):
                (game / (name + ".rpy")).write_text("init python:\n    pass\n", encoding="utf8")
            core = stamp_core(game)
            self.assertEqual(len(core), 5)
            for key, version in core.items():
                source = (game / (key + ".rpy")).read_text("utf8")
                self.assertIn(version, source)
            runtime.verify_scripts(core, core)
            for invalid in (dict(core, screens="old"), {"options":core["options"]}, {}):
                with self.assertRaises(ValueError):
                    runtime.verify_scripts(core, invalid)
            with self.assertRaises(ValueError):
                stamp_core(ROOT / "game")

    def test_missing_base_in_packaged_game_does_not_open_old_updater(self):
        import sys
        import types
        from unittest.mock import patch
        sys.path.insert(0, str(builder.PROJECT_ROOT / "game/python-packages"))
        from shiomi import runtime
        empty = types.SimpleNamespace(loadable=lambda name: False)
        with patch.dict(runtime.loaded_scripts, {"screens":"marker"}, clear=True):
            with self.assertRaises(ValueError):
                runtime.load_base(empty)

    def test_final_archive_matches_staged_base(self):
        from build_reading_content import verify_payload
        import io
        import zipfile
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            base = root / "reading_base"
            (base / "episodes").mkdir(parents=True)
            files = {"reading_base/build.json":json.dumps({"channel":"android-preview",
                     "core":dict.fromkeys(["options", "definitions", "episode_player", "ota_updater", "screens"], "a"*24)}).encode(),
                     "reading_base/manifest.json":b'{"episodes":[{"id":"one"}]}',
                     "reading_base/episodes/one.json":b'{"id":"one"}'}
            for name, data in files.items():
                (root / name).write_bytes(data)
            for name in ("options", "definitions", "episode_player", "ota_updater", "screens"):
                files[name + ".rpyc"] = b"game"
            def check(items, channel="android-preview"):
                payload = io.BytesIO()
                with zipfile.ZipFile(payload, "w") as archive:
                    for n, data in items.items():
                        archive.writestr("assets/x-game/x-" + n.replace("/", "/x-"), data)
                with zipfile.ZipFile(payload) as archive:
                    verify_payload(archive, base, channel)
            check(files)
            with self.assertRaises(ValueError):
                check(files, "android")
            for name in ("options.rpyc", "reading_base/episodes/one.json"):
                with self.assertRaises(ValueError):
                    check({n:data for n, data in files.items() if n != name})
            with self.assertRaises(ValueError):
                check({**files, "reading_base/episodes/one.json":b"corrupted"})
            with self.assertRaises(ValueError):
                check({**files, "reading_base/episodes/other.json":b"orphan"})

    def test_upgrade_requires_matching_identity_and_growing_code(self):
        from check_android_upgrade import check_upgrade, program_fields
        name = "com.shiomi.seabreezewindchime"
        old = {"package":name, "version":"1.0.6", "code":1801, "certs":{"old"}, "min_sdk":21,
               "abis":{"armeabi-v7a","arm64-v8a","x86_64"}}
        new = dict(old, version="1.1.0", code=1802)
        check_upgrade(old, new)
        for invalid in (dict(new, package=name+".preview"), dict(new, certs={"other"}),
                        dict(new, code=1801), dict(new, code=1800), dict(new, version="1.0.5"),
                        dict(new, min_sdk=26), dict(new, abis={"arm64-v8a"})):
            with self.assertRaises(ValueError):
                check_upgrade(old, invalid)
        with self.assertRaises(ValueError):
            check_upgrade(old, new, published_max=1803)
        with tempfile.TemporaryDirectory() as d:
            file = Path(d) / "Shiomi-1.1.0.apk"
            file.write_bytes(b"sample")
            fields = program_fields(file, new)
            self.assertEqual(fields["latest_apk_size_bytes"], 6)
            self.assertIn("/v1.1.0/", fields["latest_apk_url"])
            self.assertEqual(len(fields["latest_apk_sha256"]), 64)
            with self.assertRaises(ValueError):
                program_fields(file, dict(new, package=name+".preview"))
            with self.assertRaises(ValueError):
                program_fields(file.with_name("invalid name.apk"), new)

    def test_preview_identity(self):
        cfg = json.loads((builder.PROJECT_ROOT / "android.json").read_text("utf8"))
        preview = builder.build_config(cfg, release=False)
        self.assertEqual(preview["package"], "com.shiomi.seabreezewindchime.preview")
        self.assertFalse(preview["update_keystores"])
        self.assertTrue(builder.build_config(cfg, release=True)["update_keystores"])
        self.assertNotEqual(cfg["package"], preview["package"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
