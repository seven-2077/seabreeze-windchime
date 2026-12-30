"""只使用临时生成的阅读记录。外部文件不包含引擎存档。"""
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "game/python-packages"))
from shiomi import ledger, portable


class ReadingFiles(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.db = ledger.Ledger(self.root)
        self.db.commit(focus="main", routes={"main":{"anchor":"common_ch01", "slot":"1-1",
                      "chapter":"第1章", "source":{"slot":"manual"}, "build":"x", "revision":2,
                      "variables":{"affection":{"shiori":2}}}}, unlocks={"clear_hina":True})
        self.db.record({"id":"s2_ep01", "step_id":"c003", "idx":12,"total":320, "title":"演示",
                        "preview":"不随便携记录导出的台词", "choice_history":{"c003":1},
                        "affection_applied":{"shiori":1}, "option_ids":{"c003":"c003_o2"},
                        "branch_path":[{"choice_key":"c003","sub_step_id":"c003_o2_s02","sub_pc":2,
                                        "option_idx":1}]})
        self.raw = portable.dump(self.db.data, {"clear_hina":True, "unlocked_cgs":["cg_common_opening"]})

    def test_roundtrip(self):
        value = portable.load(self.raw)
        self.assertEqual(value["serial"], "s2_ep01")
        self.assertTrue(value["unlocks"]["clear_hina"])
        self.assertEqual(value["episodes"]["s2_ep01"]["branch_path"][0]["sub_step_id"], "c003_o2_s02")
        self.assertEqual(value["episodes"]["s2_ep01"]["affection_applied"], {"shiori":1})
        self.assertEqual(value["routes"]["main"]["variables"]["affection"]["shiori"], 2)
        self.assertEqual(value["routes"]["main"]["revision"], -1)
        self.assertNotIn("slot", value["routes"]["main"])
        self.assertNotIn("source", value["routes"]["main"])
        self.assertNotIn("preview", value["episodes"]["s2_ep01"])
        self.assertIn("slot", self.db.data["routes"]["main"])

    def test_bad_file_does_not_write(self):
        original = self.db.data
        for raw in ("", "not json", "[]", '{"version":3}', self.raw[:-2],
                    self.raw.replace("s2_ep01","s2_ep02"), "0"*(portable.LIMIT + 1)):
            with self.assertRaises(ValueError):
                portable.load(raw)
        self.assertEqual(ledger.Ledger(self.root).data, original)

    def test_unsupported_data(self):
        for group, name, key, value in [("routes","main","anchor","invalid"),
              ("episodes","s2_ep01","choice_history",{"c003":-1}),
              ("episodes","s2_ep01","branch_path",["bad"]),
              ("episodes","s2_ep01","content_revision","../file"),
              ("episodes","s2_ep01","affection_applied",{"hina":"1"})]:
            source = json.loads(json.dumps(self.db.data))
            source[group][name][key] = value
            with self.assertRaises(ValueError):
                portable.dump(source, {})
        with self.assertRaises(ledger.Newer):
            portable.dump(dict(self.db.data, schema=2), {})

    def test_restore_merges_keeps_manual_and_recovers_both_generations(self):
        old = self.db.data
        self.db.commit(focus="main", serial="", episodes={}, unlocks={"clear_rion":True})
        manual = self.root / "slot_1.save"
        manual.write_bytes(b"example")
        with self.assertRaises(ledger.Conflict):
            portable.apply(self.root, self.db, portable.load(self.raw), {}, old["revision"])
        before = self.db.data
        after = portable.apply(self.root, self.db, portable.load(self.raw), {"clear_rion":True}, before["revision"])
        self.assertTrue(after.data["unlocks"]["clear_hina"] and after.data["unlocks"]["clear_rion"])
        self.assertEqual(after.data["serial"], "s2_ep01")
        self.assertGreater(after.data["revision"], before["revision"])
        self.assertEqual(manual.read_bytes(), b"example")
        for name in ledger.FILES:
            self.assertEqual(ledger.parse((self.root/name).read_bytes())["episodes"], after.data["episodes"])
        self.assertTrue(list((self.root/"reading-backups").glob("before-import-*/slot_1.save")))

    def test_disk_failure_and_changed_directory(self):
        original = self.db.data
        with mock.patch.object(ledger,"snapshot",side_effect=OSError("已满")), self.assertRaises(OSError):
            portable.apply(self.root, self.db, portable.load(self.raw), {}, original["revision"])
        self.assertEqual(ledger.Ledger(self.root).data, original)
        ledger.Ledger(self.root).commit(focus="main")
        with self.assertRaises(ledger.Conflict):
            portable.apply(self.root, self.db, portable.load(self.raw), {}, original["revision"])

    def test_android_empty_settings_preserves_book(self):
        from shiomi import runtime
        from types import SimpleNamespace
        import os
        saves = self.root / "app/saves"
        saves.mkdir(parents=True)
        env = {k:str(self.root/name) for k,name in [("ANDROID_OLD_PUBLIC","old"),
               ("ANDROID_PRIVATE","internal"),("ANDROID_PUBLIC","app")]}
        engine = SimpleNamespace(android=True, mobile=True,
            config=SimpleNamespace(savedir=str(saves)),
            persistent=SimpleNamespace(load=lambda path: SimpleNamespace(save_schema=4)
                if Path(path).read_bytes() == b"valid" else None))
        current = saves / "persistent"
        current.write_bytes(b"")
        with mock.patch.dict(os.environ, env), mock.patch.object(runtime, "notice", ""):
            with self.assertRaises(ledger.Damaged):
                runtime.before_persistent(engine)
            reading = ledger.Ledger(saves)
            reading.commit(**self.db.data)
            current.write_bytes(b"unknown")
            with self.assertRaises(ledger.Damaged):
                runtime.before_persistent(engine)
            self.assertEqual(current.read_bytes(), b"unknown")
            current.write_bytes(b"")
            runtime.before_persistent(engine)
            self.assertEqual(ledger.Ledger(saves).data, reading.data)
            self.assertTrue(runtime.notice)
            self.assertTrue(list((saves/"reading-backups").glob("empty-settings-*/persistent")))
            current.write_bytes(b"valid")
            ledger.snapshot(saves)
            current.write_bytes(b"")
            runtime.before_persistent(engine)
            self.assertEqual(current.read_bytes(), b"valid")
            self.assertEqual(ledger.Ledger(saves).data, reading.data)

    def test_android_flush_before_replace(self):
        import build_android_apk as builder
        from test_player_experience_regression import find_renpy_sdk
        source = (find_renpy_sdk() / "renpy/savelocation.py").read_text("utf8")
        patched = builder.patch_persistent(source)
        start = patched.index("def save_persistent(self, data):")
        self.assertLess(patched.index("os.fsync(f.fileno())", start), patched.index("safe_rename(fn_tmp, fn_new)", start))
        with self.assertRaises(ValueError):
            builder.patch_persistent(patched)

    def test_branch_sentence_counts_only_dialogue(self):
        from shiomi import content
        source = ROOT/"game/reading_base/episodes/s2_ep01.json"
        if source.exists():
            ep = json.loads(source.read_bytes())
        else:
            import build_reading_content as make
            ep = json.loads(make.materialize()[1]["s2_ep01"][0])
        for seq in (1, 2, 3):
            path = [{"choice_key":"c003","option_idx":1,"sub_step_id":"c003_o2_s0%d"%seq}]
            self.assertEqual(content.branch_sentence(ep, path), ("2", seq))
        self.assertIsNone(content.branch_sentence(ep, [{"sub_step_id":"unknown"}]))

    def test_android_document_bridge(self):
        import build_android_apk as builder
        from test_player_experience_regression import find_renpy_sdk
        source = (find_renpy_sdk() / "rapt/prototype/renpyandroid/src/main/java/org/renpy/android/PythonSDLActivity.java").read_text("utf8")
        text = builder.guard_bootstrap(source)
        self.assertLess(text.index("ReaderDocuments.complete("), text.index("resultData.toString()"))
        documents = (ROOT / "tools/android/ReaderDocuments.java").read_text("utf8")
        self.assertIn("ACTION_CREATE_DOCUMENT", documents)
        self.assertIn("getFD().sync()", documents)


if __name__ == "__main__":
    unittest.main(verbosity=2)
