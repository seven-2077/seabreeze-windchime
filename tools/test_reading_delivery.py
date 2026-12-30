"""模拟离线发集和撤回，只复制 JSON 到临时目录。"""
import copy
import json
import shutil
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import build_reading_content as release
import publish_episode as classic
from script_to_episode import assign_immutable_step_ids
from shiomi import library


class DeliveryTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name)
        self.out = self.base / "v2"
        self.index = self.base / "reading_contract.json"
        self.v1 = self.base / "manifest.json"
        shutil.copytree(release.OTA / "source", self.base / "source")
        shutil.copyfile(release.CONTRACT, self.index)
        shutil.copyfile(release.OTA / "manifest.json", self.v1)
        p = patch.multiple(release, OTA=self.base, CONTRACT=self.index)
        p.start()
        self.addCleanup(p.stop)

    def add(self, key):
        entry = release.read(self.base / "source/s2_ep01.json")
        entry.update(id=key, title="新内容", code=key, week=6)
        (self.base / "source" / (key + ".json")).write_bytes(release.encode(entry))

    def test_ship_reader_local_only(self):
        import ship_ep
        import sys
        original = release.OTA / "source" / "s2_ep01.json"
        previous = original.read_bytes()
        with patch.object(ship_ep, "run") as run, patch.object(ship_ep, "find_vns", return_value=original), \
             patch.object(ship_ep.subprocess, "run") as remote, \
             patch.object(sys, "argv", ["ship_ep.py", "s2_ep01", "--reader", "--dry-run"]):
            self.assertEqual(0, ship_ep.main())
            calls = [c.args[0] for c in run.call_args_list]
            self.assertIn([sys.executable, "tools/publish_episode.py", "s2_ep01", "--reader", "--dry-run"], calls)
            self.assertFalse(any("tools/script_to_episode.py" in c for c in calls))
            remote.assert_not_called()
        self.assertEqual(previous, original.read_bytes())

    def test_prepare_program_separately(self):
        from check_android_upgrade import program_fields, PACKAGE
        original = release.publish(self.out)
        draft = self.base / "Shiomi-1.1.1.apk"
        draft.write_bytes(b"sample")
        fields = program_fields(draft, {"package": PACKAGE, "version": "1.1.1"})
        snapshot = self.index.read_bytes()
        ready = release.prepare_program(fields, self.out, dry_run=True)
        self.assertEqual(ready["revision"], original["revision"] + 1)
        self.assertEqual(ready["episodes"], original["episodes"])
        self.assertEqual(ready["latest_apk_sha256"], fields["latest_apk_sha256"])
        self.assertEqual(snapshot, self.index.read_bytes())
        self.assertEqual(release.read(self.out / "manifest.json"), original)
        self.assertEqual(ready, release.prepare_program(fields, self.out))
        self.assertEqual(ready, release.prepare_program(fields, self.out))
        self.assertEqual(ready, release.prepare(["s2_ep01"], self.out))
        for bad in [dict(fields, latest_apk_sha256="a" * 64), dict(fields, latest_apk_version="1.1.0"),
                    dict(fields, latest_apk_url="https://example.org/other.apk"), dict(fields, story_order=[])]:
            with self.assertRaises(ValueError):
                release.prepare_program(bad, self.out)
        self.add("s2_ep01")
        with self.assertRaisesRegex(ValueError, "内容"):
            release.prepare_program(fields, self.out)
        self.assertEqual(release.read(self.out / "manifest.json"), ready)

    def test_sequence(self):
        before = self.v1.read_bytes()
        initial = release.publish(self.out)
        self.assertNotIn("latest_apk_version", initial)
        self.assertNotIn("ui_hotpatch", initial)
        order = initial["story_order"]
        self.add("extra_qatest")
        self.add("w99_ep01")
        saved_contract = self.index.read_bytes()
        extra = release.prepare(["extra_qatest"], self.out, extra=True, dry_run=True)
        self.assertEqual(extra["story_order"], order)
        self.assertEqual(extra["episodes"][-1]["kind"], "extra")
        self.assertEqual(saved_contract, self.index.read_bytes())
        self.assertEqual(release.read(self.out / "manifest.json"), initial)
        self.assertEqual(release.prepare(["extra_qatest"], self.out, extra=True), extra)
        up = release.prepare(["w99_ep01"], self.out)
        self.assertEqual(up["story_order"], order + ["w99_ep01"])
        self.assertEqual(up["revision"], initial["revision"] + 2)
        self.assertEqual(release.publish(self.out), up)
        self.assertEqual(release.prepare(["w99_ep01"], self.out), up)
        item = next(x for x in up["episodes"] if x["id"] == "w99_ep01")
        data = (self.out / "episodes" / item["url"].split("/")[-1]).read_bytes()
        self.assertEqual(library.unpack(item, data)[1]["id"], "w99_ep01")
        removed = release.prepare(["w99_ep01"], self.out, withdraw=True)
        self.assertEqual(removed["story_order"], up["story_order"])
        self.assertTrue(next(x for x in removed["episodes"] if x["id"] == "w99_ep01")["revoked"])
        self.assertEqual(before, self.v1.read_bytes())

    def test_locations_follow_real_scene(self):
        catalog, files = release.materialize()
        by_scene = {}
        for number, payload in files.items():
            ep = json.loads(payload[0])
            for step in ep["script"]:
                if step["op"] == "bg":
                    by_scene.setdefault((number, step["name"]), []).append(step.get("location"))
        self.assertEqual(set(by_scene["s2_ep01", "corridor_sea_day"]), {"海风学园 · 海景走廊"})
        self.assertEqual(by_scene["s2_ep02", "classroom_day"][0], "海风学园 · 教室")
        src = [{"op":"meta", "location":"专属地点"}, {"op":"bg", "name":"classroom_day"}]
        release.attach_scene_locations(src)
        self.assertNotIn("location", src[1])
        src.extend([{"op":"bg", "name":"library_day", "location":"特定座位"}])
        release.attach_scene_locations(src)
        self.assertEqual(src[1]["location"], "海风学园 · 教室")
        self.assertEqual(src[2]["location"], "特定座位")

    def test_remap_order(self):
        old = release.read(self.base / "source/s2_ep01.json")
        current = copy.deepcopy(old)
        prev = next(step for step in old["script"] if step["op"] == "choice")
        node = next(step for step in current["script"] if step["op"] == "choice")
        node["options"].reverse()
        assign_immutable_step_ids(current, old)
        self.assertEqual(node["id"], prev["id"])
        expected = [v["id"] for v in prev["options"][0]["steps"] if v["op"] == "say"]
        self.assertEqual(expected, [v["id"] for v in node["options"][-1]["steps"] if v["op"] == "say"])

    def test_unannounced_change_rejected(self):
        release.publish(self.out)
        path = self.out / "manifest.json"
        base = path.read_bytes()
        src = self.base / "source/s2_ep01.json"
        changed = release.read(src)
        old = next(x for x in changed["script"] if x["op"] == "say")
        old["text"] = "测试修改"
        src.write_bytes(release.encode(changed))
        with self.assertRaises(ValueError):
            release.prepare(["s2_ep02"], self.out)
        old["id"] = "totally_new"
        src.write_bytes(release.encode(changed))
        with self.assertRaises(ValueError):
            release.prepare(["s2_ep01"], self.out)
        self.assertEqual(base, path.read_bytes())

    def test_classic_does_not_publish_development_build(self):
        initial = release.read(self.v1)
        with patch.object(classic, "MANIFEST_PATH", self.v1), patch.object(classic, "read_apk_version", return_value="90.0"):
            classic.update_manifest({})
        result = release.read(self.v1)
        self.assertEqual(initial["latest_apk_version"], result["latest_apk_version"])
        self.assertEqual(initial["latest_apk_url"], result["latest_apk_url"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
