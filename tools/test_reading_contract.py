"""离线测试阅读契约。所有文件均是新建的隔离样本。"""
from __future__ import annotations

import copy
import json
import os
from pathlib import Path
import shutil
import sys
import tempfile
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "game" / "python-packages"))
from shiomi import ledger as book
from shiomi import content


def episode(name, **more):
    return {"id": name, "title": name, "season": 2, "is_installed": True, **more}


def sample():
    return {
        "id": "ep1", "version": "1.0", "script": [
            {"op": "say", "id": "first", "text": "第 1 句"},
            {"op": "choice", "id": "c", "options": [
                {"id": "yes", "label": "左", "steps": []},
                {"id": "no", "label": "右", "affection": ["hina", 1], "steps": [
                    {"op": "say", "id": "mid", "text": "分支内"},
                ]},
            ]},
            {"op": "say", "id": "last", "text": "最后一句"},
        ],
    }


class ReadingTests(unittest.TestCase):
    def setUp(self):
        self.sandbox = tempfile.TemporaryDirectory()
        self.addCleanup(self.sandbox.cleanup)
        self.root = Path(self.sandbox.name)
        self.shelf = [episode("a"), episode("side", kind="extra"), episode("b"), episode("c")]

    def decision(self, state, **more):
        return book.decide(state, self.shelf, **more)

    def test_01_legacy_sources_preserved(self):
        old, new = self.root / "old", self.root / "new"
        for d in (old, new):
            d.mkdir()
        (old / "persistent").write_bytes(b"original")
        (old / "1-1-LT1.save").write_bytes(b"slot")
        (old / "unrelated").write_bytes(b"not a save")
        self.assertEqual(book.choose_root([new, old]), old)
        snap = book.snapshot(old)
        self.assertEqual(book.snapshot(old), snap)
        self.assertEqual((snap / "persistent").read_bytes(), b"original")
        self.assertFalse((snap / "unrelated").exists())
        (new / "persistent").write_bytes(b"another")
        with self.assertRaises(book.Conflict):
            book.choose_root([new, old])
        self.assertEqual(book.choose_root([new, old], choice=1), old)

    def test_02_interrupted_snapshot(self):
        slot = self.root / "quick-1-LT1.save"
        slot.write_bytes(b"original")
        with mock.patch.object(book.os, "replace", side_effect=OSError("full")):
            with self.assertRaises(OSError):
                book.snapshot(self.root)
        self.assertEqual(slot.read_bytes(), b"original")
        self.assertEqual((book.snapshot(self.root) / slot.name).read_bytes(), b"original")

    def test_03_high_version_freezes_both(self):
        db = book.Ledger(self.root)
        db.commit(focus="main")
        db.commit(focus="serial")
        first = db.paths[0]
        first.write_text(json.dumps({"schema": 99, "revision": 0}), "utf8")
        before = [p.read_bytes() for p in db.paths]
        with self.assertRaises(book.Newer):
            book.Ledger(self.root)
        self.assertEqual(before, [p.read_bytes() for p in db.paths])
        with self.assertRaises(book.Newer):
            book.from_legacy({}, {}, schema=5)

    def test_04_drop_and_corrupt_generation(self):
        db = book.Ledger(self.root)
        db.commit(focus="main")
        with mock.patch.object(book.os, "replace", side_effect=OSError("full")):
            with self.assertRaises(OSError):
                db.commit(focus="serial")
        self.assertEqual(db.data["focus"], "main")
        self.assertEqual(book.Ledger(self.root).data, db.data)
        db.commit(focus="serial")
        db.paths[db.index].write_bytes(b'{"broken":0}')
        recovered = book.Ledger(self.root)
        self.assertTrue(recovered.degraded)
        self.assertEqual(recovered.data["focus"], "main")
        recovered.commit(focus="choose")
        self.assertEqual(book.Ledger(self.root).data, recovered.data)
        for p in db.paths:
            p.write_bytes(b"broken")
        with self.assertRaises(book.Damaged):
            book.Ledger(self.root)

    def test_05_fresh_and_ambiguous(self):
        legacy = book.from_legacy({}, {})
        self.assertEqual(self.decision(legacy)["action"], "start")
        legacy = book.from_legacy({"a": {"id": "a", "completed": True}}, {"slot": "1-1"})
        self.assertEqual(self.decision(legacy)["action"], "choose")
        self.assertIn("a", legacy["episodes"])
        self.assertEqual(legacy["routes"]["main"]["slot"], "1-1")
        self.assertEqual(self.decision(dict(legacy, focus="ending"))["action"], "ending")

    def test_06_frontier_and_first_gap(self):
        data = book.from_legacy({"a": {"completed": True}, "c": {"completed": True}}, {})
        self.assertEqual(self.decision(data)["id"], "b")
        data["episodes"]["b"] = {"completed": True}
        self.assertEqual(self.decision(data, synced=True)["action"], "caught")
        self.assertEqual(self.decision(data, synced=False)["action"], "waiting")
        self.shelf.append(episode("d"))
        self.assertEqual(self.decision(data)["id"], "d")
        self.assertEqual(self.decision(data)["action"], "play")

    def test_34_legacy_replay_is_never_a_new_completion(self):
        old = {"id":"a", "idx":9, "step_id":"f", "completed":False,
               "affection_applied":{"shiori":2}, "branch_path":[]}
        data = book.from_legacy({"a":old}, {}, watched=["a"])
        self.assertEqual(self.decision(data)["id"], "b")
        settled = data["episodes"]["a"]
        self.assertTrue(settled["completed"])
        self.assertNotIn("affection_applied", settled)
        self.assertEqual(settled["legacy_replay"], old)
        self.assertFalse(old["completed"])
        self.assertEqual(book.from_legacy(data["episodes"], {}, watched=["a"])["episodes"],data["episodes"])

    def test_07_no_focus_hijack(self):
        data = book.from_legacy({"b": {"step_id": "p2", "completed": False}}, {})
        self.assertEqual(self.decision(data)["id"], "b")
        self.shelf[2].update(is_installed=False)
        self.assertEqual(self.decision(data, online=False)["action"], "offline")
        self.assertEqual(self.decision(data)["action"], "download")
        self.shelf[2].update(requires_upgrade=True)
        self.assertEqual(self.decision(data)["action"], "upgrade")
        self.shelf[2].update(revoked=True, is_installed=True)
        self.assertEqual(self.decision(data)["action"], "revoked")
        self.shelf.pop(2)
        self.assertEqual(self.decision(data)["action"], "missing")

    def test_08_settlement_and_replay(self):
        db = book.Ledger(self.root)
        rec = dict(id="a", step_id="c", completed=False, affection_applied={"hina": 2})
        db.record(rec)
        rec["affection_applied"]["hina"] = 7
        self.assertEqual(db.data["episodes"]["a"]["affection_applied"]["hina"], 2)
        db.record(dict(rec, completed=True))
        post = copy.deepcopy(db.data)
        self.assertFalse(db.record(rec))
        self.assertFalse(db.record(dict(rec, completed=True)))
        self.assertEqual(post, db.data)
        self.assertEqual(book.Ledger(self.root).data, post)

    def test_09_legacy_ambiguous_choice(self):
        ep = sample()
        saved = {"id": "ep1", "step_id": "c", "choice_history": {"c": 1}, "choice_fps": {},
                 "branch_path": [{"choice_key": "c", "option_idx": 1, "sub_step_id": "mid"}],
                 "applied_affection_ids": ["choice_aff@c:1"], "affection_applied": {"hina": 1}}
        rec, warning = content.rebind(saved, ep)
        self.assertTrue(warning)
        self.assertFalse(rec["choice_history"])
        self.assertFalse(rec["branch_path"])
        self.assertEqual(rec["step_id"], "c")
        self.assertEqual(saved["choice_history"], {"c": 1})
        opts = ep["script"][1]["options"]
        saved["choice_fps"]["c"] = content.label_key(opts[1])
        opts[0]["label"] = opts[1]["label"]
        self.assertTrue(content.rebind(saved, ep)[1])

    def test_10_renamed_option_reorder_and_deletion(self):
        ep = sample()
        opts = ep["script"][1]["options"]
        old = {"id": "ep1", "step_id": "last", "choice_history": {"c": 1},
               "choice_fps": {"c": content.label_key(opts[1])},
               "applied_affection_ids": ["choice_aff@c:1"]}
        rec, warning = content.rebind(old, ep)
        self.assertFalse(warning)
        self.assertEqual(rec["option_ids"], {"c": "no"})
        self.assertEqual(rec["applied_affection_ids"], ["choice_aff@c:no"])
        opts.reverse()
        opts[0]["label"] = "润色"
        remapped, warning = content.rebind(rec, ep)
        self.assertFalse(warning)
        self.assertEqual(remapped["choice_history"], {"c": 0})
        self.assertTrue(content.rebind(old, ep)[1])
        opts.pop(0)
        stopped, warning = content.rebind(rec, ep)
        self.assertTrue(warning)
        self.assertEqual(stopped["step_id"], "c")
        self.assertEqual(stopped["applied_affection_ids"], [])


class ContentTests(unittest.TestCase):
    def catalog(self):
        ids = ["a", "b"]
        return dict(schema_version=2, revision=10, story_order=ids,
                    episodes=[episode(k, kind="story", size_bytes=60, version="2", sha256="8" * 64, script_sha256="9" * 64,
                                      url="https://raw.githubusercontent.com/seven-2077/seabreeze-windchime/main/ota/v2/" + k + ".zip")
                              for k in ids])

    def test_11_reject_broken_order(self):
        for order in (["a"], ["a", "a"], ["a", "b", "x"], ["b", "a"]):
            with self.subTest(order=order), self.assertRaises(ValueError):
                content.validate_manifest(dict(self.catalog(), revision=11, story_order=order), self.catalog())

    def test_12_old_and_conflicting_manifest(self):
        for rev in [9, 10]:
            changed = self.catalog()
            changed["revision"] = rev
            changed["episodes"][1]["title"] = "变更"
            with self.assertRaises(ValueError):
                content.validate_manifest(changed, self.catalog())
        self.assertEqual(content.validate_manifest(self.catalog(), self.catalog()), self.catalog())

    def test_13_revoke_stays_revoked(self):
        old = self.catalog()
        old["episodes"][0]["revoked"] = True
        changed = dict(self.catalog(), revision=11)
        with self.assertRaises(ValueError):
            content.validate_manifest(changed, old)
        changed["episodes"][0]["revoked"] = True
        content.validate_manifest(changed, old)

    def test_14_validate_source(self):
        for invalid in ("bad/name", "..", "A B", ""):
            with self.assertRaises(ValueError):
                content.validate_episode(dict(sample(), id=invalid))
        ep = sample()
        ep["script"][1]["options"][1]["id"] = "yes"
        with self.assertRaises(ValueError):
            content.validate_episode(ep)
        ep = sample()
        ep["script"][2]["op"] = "python"
        with self.assertRaises(ValueError):
            content.validate_episode(ep)

    def test_25_app_and_story_are_separate(self):
        base = self.catalog()
        release = dict(latest_apk_version="1.1.1", latest_apk_sha256="f" * 64, latest_apk_size_bytes=55555,
                       latest_apk_url="https://github.com/seven-2077/seabreeze-windchime/releases/download/v1.1.1/shiomi.apk")
        content.validate_manifest(dict(base, **release))
        for invalid in (dict(latest_apk_version="1.1.1"), dict(release, latest_apk_sha256=""),
                        dict(release, latest_apk_version="1.1.2"), dict(release, latest_apk_url="http://example.invalid/"),
                        dict(release, latest_apk_size_bytes=-1), dict(release, latest_apk_size_mb="xxx"),
                        dict(release, latest_apk_mirrors=["http://example.invalid/"])):
            with self.subTest(problem=tuple(invalid)), self.assertRaises(ValueError):
                content.validate_manifest(dict(base, **invalid))

    def test_26_reject_unplayable_commands(self):
        for extra in ([dict(op="say", id="s")], [dict(op="pause", sec=-2)],
                      [dict(op="label", name="loop"), dict(op="goto", target="loop")],
                      [dict(op="goto", target="unknown")], [dict(op="affection", id="a", delta="one")],
                      [dict(op="sfx", name=None)], [dict(op="meta", location=34)]):
            with self.subTest(ops=extra), self.assertRaises(ValueError):
                content.validate_episode(dict(sample(), script=sample()["script"] + extra))
        content.validate_episode(dict(sample(), script=[dict(op="goto", target="last"),
                                 dict(op="label", name="last")] + sample()["script"]))

    def test_15_base_and_immutable_packages(self):
        import build_reading_content as release
        import zipfile
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            base = release.stage_base(root / "base")
            web = release.publish(root / "web")
            self.assertEqual(base, web)
            self.assertEqual(len(base["story_order"]), 42)
            count = 0
            for entry in web["episodes"]:
                path = root / "web" / "episodes" / entry["url"].split("/")[-1]
                self.assertEqual(book.digest(path.read_bytes()), entry["sha256"])
                with zipfile.ZipFile(path) as z:
                    raw = z.read("episode.json")
                self.assertEqual((root / "base" / "episodes" / (entry["id"] + ".json")).read_bytes(), raw)
                data = json.loads(raw)
                content.validate_episode(data)
                for step, _ in content.walk(data["script"]):
                    count += len(step.get("options", []))
                    for opt in step.get("options", []):
                        self.assertTrue(opt["id"])
            self.assertEqual(count, 166)
            self.assertEqual(len(list((root / "base" / "art").rglob("*.webp"))), 82)
            self.assertEqual(release.publish(root / "web"), web)


class MainStoryTests(unittest.TestCase):
    def setUp(self):
        from shiomi import mainstory
        self.main = mainstory

    def test_27_program_identity(self):
        class FakeNode:
            def __init__(self, value):
                self.name = value
        nodes = [FakeNode(("game/script.rpy", 152, 31)), FakeNode("chapter"), FakeNode(("game/script.rpy", 152, 29))]
        a = self.main.identity("base", nodes)
        self.assertEqual(self.main.identity("base", list(reversed(nodes))), a)
        nodes[0].name = ("game/script.rpy", 153, 31)
        self.assertNotEqual(self.main.identity("base", nodes), a)
        self.assertNotEqual(self.main.identity("b", nodes), self.main.identity("a", nodes))

    def test_28_legacy_chapter_scores(self):
        data = dict(current_chapter="第2章 · 记录", affection={"hina":0,"shiori":0,"honoka":0,"rion":0})
        route, row = self.main.legacy_chapter(data)
        self.assertEqual((route, row["anchor"]), ("main", "common_ch02"))
        self.assertFalse(row["variables"]["credited"])
        data["affection"]["honoka"] += 1
        self.assertTrue(self.main.legacy_chapter(data)[1]["variables"]["credited"])
        self.assertEqual(row["variables"]["affection"]["honoka"], 0)
        data.update(current_chapter="阳菜线 Ch.2 · 记录", active_route="hina")
        data["affection"]["hina"] = 6
        route, row = self.main.legacy_chapter(data)
        self.assertEqual((route, row["anchor"]), ("hina", "reader_hina_2"))
        self.assertFalse(row["variables"]["credited"])
        data["affection"]["hina"] += 1
        self.assertTrue(self.main.legacy_chapter(data)[1]["variables"]["credited"])
        for wrong in (dict(current_chapter="第 20 章"), dict(active_route="rion"), dict(ota_in_episode=True),
                      dict(affection={"hina":-1}), dict(affection={}), dict(affection=dict(data["affection"], rion=4))):
            with self.assertRaises(ValueError):
                self.main.legacy_chapter(dict(data, **wrong))

    def test_29_different_build_only_offers_safe_chapter(self):
        action = self.main.native_allowed
        info = dict(reader_build="one", shiomi_kind="main", reader_route="main", reader_anchor="common_ch02")
        self.assertTrue(action(info, "one"))
        self.assertFalse(action(info, "two"))
        self.assertFalse(action(dict(info, reader_preview=True), "one"))
        self.assertFalse(action(dict(info, reader_build=""), "one"))
        self.assertFalse(action(dict(info, shiomi_kind="episode"), "one"))
        self.assertFalse(action(dict(info, reader_route="hina"), "one"))


class RecoveryTests(unittest.TestCase):
    def test_16_interrupted_multi_file_import(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            files = {"1-1.save": b"current", "persistent": b"current"}
            for name, original in files.items():
                (root / name).write_bytes(original)
            stage = root / "ready"
            stage.mkdir()
            for name in (*files, "new.save"):
                (stage / name).write_bytes(b"replacement")
            replace = os.replace

            def interrupt(src, dest):
                if Path(dest) == root / "persistent":
                    raise SystemExit("power off")
                replace(src, dest)

            with mock.patch.object(os, "replace", interrupt):
                with self.assertRaises(SystemExit):
                    book.install_backup(root, stage)
            self.assertTrue(book.recover_import(root))
            for name in files:
                self.assertEqual((root / name).read_bytes(), files[name])
            self.assertFalse((root / "new.save").exists())
            self.assertFalse(book.recover_import(root))

    def test_17_newer_backup_never_supersedes_good_data(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            current = book.Ledger(root)
            current.commit(focus="main")
            staged = root / "staged"
            staged.mkdir()
            (staged / book.FILES[1]).write_text('{"schema":99}')
            with self.assertRaises(book.Newer):
                book.install_backup(root, staged)
            self.assertEqual(book.Ledger(root).data, current.data)

    def test_18_lower_backup_revision_replaces_both(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            current = book.Ledger(root)
            current.commit(focus="main")
            current.commit(focus="ending")
            staged = book.Ledger(root / "staged")
            staged.commit(focus="serial")
            book.install_backup(root, root / "staged")
            self.assertEqual(book.Ledger(root).data["focus"], "serial")
            self.assertEqual(len([p for p in current.paths if p.is_file()]), 2)


class ShelfTests(unittest.TestCase):
    def setUp(self):
        from shiomi.library import Shelf
        self.sandbox = tempfile.TemporaryDirectory()
        self.addCleanup(self.sandbox.cleanup)
        self.root = Path(self.sandbox.name)
        self.shelf = Shelf(self.root)
        self.old, self.old_zip = self.make(sample())
        changed = sample()
        changed["script"][0]["text"] = "修订后的开头"
        self.new, self.new_zip = self.make(changed)

    def make(self, data, extra=None):
        import io
        import zipfile
        raw = book.encode(data)
        stream = io.BytesIO()
        with zipfile.ZipFile(stream, "w") as f:
            f.writestr("episode.json", raw)
            if extra:
                f.writestr(extra, "unexpected")
        payload = stream.getvalue()
        return dict(id="ep1", kind="story", version="1.0", script_sha256=book.digest(raw),
                    sha256=book.digest(payload), size_bytes=len(payload), min_reader=2), payload

    def test_35_fallback_cache_cannot_be_a_pinned_version(self):
        self.shelf.install(self.old, self.old_zip)
        choice = self.shelf.pick(self.new, None)
        self.assertEqual(choice["script_sha256"], self.old["script_sha256"])
        self.assertIsNone(self.shelf.pick(self.new, None, self.new["script_sha256"]))
        self.assertEqual(self.shelf.pick(self.new, None), choice)

    def test_19_new_data_retains_old_and_reverts(self):
        shelf = self.shelf
        shelf.install(self.old, self.old_zip)
        self.assertEqual(shelf.pick(self.new, None)["script_sha256"], self.old["script_sha256"])
        shelf.install(self.new, self.new_zip)
        self.assertEqual(shelf.pick(self.new, self.old)["script_sha256"], self.new["script_sha256"])
        self.assertTrue(shelf.pick(self.old, self.old)["builtin"])
        self.assertEqual(shelf.load(self.old), sample())
        self.assertEqual(shelf.pick(self.old, None)["script_sha256"], self.old["script_sha256"])
        self.assertIsNone(shelf.pick(dict(self.new, revoked=True), self.old))

    def test_20_corrupt_or_incomplete_does_not_displace_previous(self):
        shelf = self.shelf
        shelf.install(self.old, self.old_zip)
        def reject(data):
            raise ValueError("资源缺失")
        with self.assertRaises(ValueError):
            shelf.install(self.new, self.new_zip, reject)
        self.assertEqual(shelf.pick(self.new, None)["script_sha256"], self.old["script_sha256"])
        shelf.install(self.new, self.new_zip)
        shelf.path(self.new).write_bytes(b"bad data")
        self.assertEqual(type(shelf)(self.root).pick(self.new, None)["script_sha256"], self.old["script_sha256"])
        with self.assertRaises(ValueError):
            shelf.load(self.new)

    def test_21_only_exact_catalog_payload(self):
        mismatch = dict(sample(), id="other")
        invalid = [self.make(sample(), "other.rpyc"), self.make(mismatch),
                   (self.old, self.new_zip), (dict(self.old, script_sha256="a"*64), self.old_zip),
                   (dict(self.old, min_reader=999), self.old_zip),
                   (dict(self.old, revoked=True), self.old_zip)]
        for meta, payload in invalid:
            with self.assertRaises(ValueError):
                self.shelf.install(meta, payload)
        self.assertIsNone(self.shelf.pick(self.old, None))

    def test_23_stage_repetition_and_face_spacing(self):
        # 循环播放、续读和翻页后换表情都必须得到同一套角色中心。
        from shiomi.stage import layout
        from itertools import product
        for count in range(2, 6):
            for marks in product(["left", "midleft", "center", "midright", "right"], repeat=count):
                actors = {str(i): (pos, "neutral") for i, pos in enumerate(marks)}
                expected = layout(actors)
                coords = sorted(p[0] for p in expected.values())
                self.assertEqual(len(coords), count)
                self.assertGreaterEqual(min(coords), 0.09)
                self.assertLessEqual(max(coords), 0.91)
                self.assertGreaterEqual(min(b-a for a, b in zip(coords, coords[1:])), 0.19)
                actors["0"] = (marks[0], "happy")
                self.assertEqual(expected, layout(actors))
        self.assertLess(layout({"a":("left", "")})["a"][0], 0.4)

    def test_24_existing_increment_is_not_reapplied(self):
        ep = sample()
        event = {"op":"affection", "id":"bond_1", "who":"hina", "delta":1, "legacy_event":"aff@0"}
        ep["script"].insert(0, event)
        snap = dict(id="ep1", step_id="first", affection_applied={"hina":1}, applied_affection_ids=["aff@0"])
        rebound, warning = content.rebind(snap, ep)
        self.assertEqual(rebound["applied_affection_ids"], ["bond_1"])
        self.assertFalse(warning)
        self.assertEqual(content.rebind(rebound, ep)[0], rebound)
        self.assertEqual(rebound["affection_applied"], {"hina":1})

    def test_22_bad_catalog_cannot_become_authoritative(self):
        for change in (dict(script_sha256=""), dict(script_sha256=" " * 64), dict(size_bytes=0),
                       dict(fallback_urls=["http://other.invalid"]), dict(min_reader=0),
                       dict(depends=["missing"]), dict(size_bytes=True), dict(size_bytes="2"),
                       dict(revoked="false"), dict(parts=["file"])):
            data = ContentTests().catalog()
            data["episodes"][0].update(change)
            with self.assertRaises(ValueError):
                content.validate_manifest(data)


class PackTests(unittest.TestCase):
    def setUp(self):
        import io
        import zipfile
        from shiomi import library
        self.lib = library
        self.dest = tempfile.TemporaryDirectory()
        self.addCleanup(self.dest.cleanup)
        self.path = Path(self.dest.name) / "spring"
        def create(names):
            output = io.BytesIO()
            with zipfile.ZipFile(output, "w", zipfile.ZIP_DEFLATED) as z:
                for name in names:
                    z.writestr(name, b"\x89PNG\r\n\x1a\n" + b"sample")
            data = output.getvalue()
            meta = dict(id="spring", sha256=book.digest(data), size_bytes=len(data), status="ready",
                        url="https://github.com/seven-2077/seabreeze-windchime/releases/download/art-2/spring.zip")
            src = self.path.parent / (meta["sha256"] + ".zip")
            src.write_bytes(data)
            return meta, src
        self.create = create
        self.meta, self.src = create(["bg/spring.png", "sprites/summer.png"])

    def test_30_required_pack_is_explicit(self):
        data = book.from_legacy({}, {})
        item = episode("a", missing_assets=["spring"])
        for wifi in (True, False):
            plan = book.decide(data, [item], serial_only=True, online=wifi)
            self.assertEqual(plan["action"], "assets" if wifi else "offline")
        self.assertEqual(book.decide(data, [dict(item, missing_assets=[])], serial_only=True)["action"], "play")

    def test_31_packs_do_not_change_in_place(self):
        base = dict(ContentTests().catalog(), asset_packs=[self.meta])
        base["episodes"][0]["depends"] = ["spring"]
        content.validate_manifest(base)
        for changes in (dict(sha256="a" * 64), dict(size_bytes=0), dict(url="https://other.invalid/a.zip"),
                        dict(mirrors=["https://other.invalid/a.zip"]), dict(status="coming_soon")):
            newer = dict(base, revision=11, asset_packs=[dict(self.meta, **changes)])
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                content.validate_manifest(newer, base)
        for bad in (dict(asset_packs=[self.meta, self.meta]), dict(voice_packs=[dict(self.meta, sha256="")]),
                    dict(voice_packs=[dict(self.meta, id="../voice")]), dict(asset_packs=[None])):
            with self.assertRaises(ValueError):
                content.validate_manifest(dict(base, **bad))

    def test_32_install_index_and_repair(self):
        lib = self.lib
        result = lib.install_pack(self.meta, self.src, self.path, "art")
        self.assertEqual(len(result), 2)
        self.assertEqual(lib.pack_index(self.meta, self.path, "art"), result)
        target = self.path / "bg/spring.png"
        target.write_bytes(b"bad")
        self.assertFalse(lib.pack_index(self.meta, self.path, "art"))
        replace = os.replace
        def interrupt(src, dst):
            if Path(dst) == self.path and ".stage-" in str(src):
                raise OSError("模拟中断")
            replace(src, dst)
        with mock.patch.object(lib.os, "replace", side_effect=interrupt), self.assertRaises(OSError):
            lib.install_pack(self.meta, self.src, self.path, "art")
        self.assertEqual(target.read_bytes(), b"bad")
        lib.install_pack(self.meta, self.src, self.path, "art")
        self.assertEqual(lib.pack_index(self.meta, self.path, "art"), result)

    def test_33_partial_and_wrong_type_never_activate(self):
        self.lib.install_pack(self.meta, self.src, self.path, "art")
        for names in ([], ["bg/a.png", "setup.rpy"], ["../x.png"], ["bg/x.png", "bg/X.png"], ["x.ogg"]):
            meta, src = self.create(names)
            with self.subTest(names=names), self.assertRaises(ValueError):
                self.lib.install_pack(meta, src, self.path, "art")
            self.assertEqual(len(self.lib.pack_index(self.meta, self.path, "art")), 2)
        with self.assertRaises(ValueError):
            self.lib.install_pack(self.meta, self.src, self.path, "voice")
        with self.assertRaises(ValueError):
            self.lib.install_pack(dict(self.meta, sha256="b" * 64), self.src, self.path, "art")


if __name__ == "__main__":
    unittest.main(verbosity=2)
