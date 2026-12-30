"""安卓 13 独立测试机的真实文件选择器验收。只操作预览包和本次生成的文件。"""
from pathlib import Path
import argparse
import io
import json
import re
import time
import zipfile

from test_android_reader import Phone, APP, ACT
from shiomi import ledger, portable


def marker(book):
    item = book["episodes"]["s2_ep01"]
    return dict(focus=book["focus"], serial=book["serial"], revision=book["revision"],
                choice=item["choice_history"]["c003"], step=item["step_id"],
                branch=(item["branch_path"][-1]["sub_step_id"] if item.get("branch_path") else ""),
                affection=item["affection_applied"]["shiori"], ending=book["unlocks"].get("clear_hina", False),
                gallery="cg_common_opening" in book["unlocks"]["unlocked_cgs"])


class Documents(Phone):
    def wait_picker(self, label):
        for _ in range(48):
            time.sleep(.23)
            current = self.shell("dumpsys", "activity", "activities")
            if any("documentsui" in s and "topResumedActivity=" in s for s in current.splitlines()):
                break
        else:
            self.shoot(label + "-unexpected", .1)
            raise AssertionError("系统未打开文件选择器")

    def picker(self, label):
        self.wait_picker(label)
        time.sleep(.9)
        nodes = self.system_nodes()
        image = self.call("exec-out", "screencap", "-p", raw=True, timeout=60)
        (self.dest / (label + ".png")).write_bytes(image)
        self.report["images"].append(label)
        return nodes

    def back_to_game(self, name, wait=3.5):
        for _ in range(25):
            time.sleep(1)
            if any(APP in s and "topResumedActivity=" in s for s in
                   self.shell("dumpsys", "activity", "activities").splitlines()):
                return self.shoot(name, wait, frame_timeout=2 if wait < 1 else 0)
        raise AssertionError("未能从系统文件界面返回")

    def backup_panel(self, prefix):
        self.tap(282,700)
        self.shoot(prefix + "-records", 3)
        self.tap(1725,71)
        return self.shoot(prefix + "-document", 3)

    def last_local(self):
        path = "/sdcard/Android/data/" + APP + "/files/shiomi_saves_backup.zip"
        data = self.call("exec-out", "cat", path, raw=True)
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            assert "persistent" in z.namelist() and z.getinfo("persistent").file_size and not z.testzip()
            return max((ledger.parse(z.read(k)) for k in ledger.FILES if k in z.namelist()), key=lambda b:b["revision"])

    def exported(self, name):
        assert re.fullmatch(r"Shiomi-\d{8}-\d{6}\.json", name)
        content = self.call("exec-out", "cat", "/sdcard/Download/" + name, raw=True)
        return marker(portable.load(content.decode("ascii")))

    def save_to_downloads(self):
        self.tap(762,630)
        nodes = self.picker("android-save")
        # 名称必须来自当前输入框。目录里可能已有同一命名规则的历史备份。
        name, = (n["text"] for n in nodes if n.get("class") == "android.widget.EditText"
                 and re.fullmatch(r"Shiomi-\d{8}-\d{6}\.json", n.get("text", "")))
        self.choose(nodes, "Save|保存")
        self.back_to_game("saved")
        proof = self.exported(name)
        assert proof["branch"] == "c003_o2_s02" and proof["choice"] == 1 and proof["affection"] == 1
        assert proof["ending"] and proof["gallery"]
        self.report["export"] = proof
        return name

    def select_file(self, name, action, wait=3.5):
        self.tap(1158,630)
        nodes = self.picker("android-open-" + action)
        self.choose(nodes, re.escape(name))
        return self.back_to_game(action, wait)

    def repeated_cancel(self, panel, rounds=24):
        # 系统页横竖屏切换快慢不同，不能只检查进程还活着或前台窗口名称。
        pid = self.pid()
        assert pid
        results = self.report["cancel_deltas"] = []
        for i in range(rounds):
            label = f"cancel-{i + 1:02d}"
            time.sleep((0, .6, 2.5, 1.5)[i % 4])
            self.tap(1158, 630)
            self.wait_picker(label)
            time.sleep((1.1, 2.5, 4.7, 1.9)[i % 4])
            self.shell("input", "keyevent", "KEYCODE_BACK")
            screen = self.back_to_game(label, 2.9)
            results.append(self.delta(panel, screen))
            assert self.pid() == pid, "取消文件选择时游戏进程被重新启动"
            assert results[-1] < 10, f"第 {i + 1} 次取消后没有回到原来的存档备份弹窗"

    def verify(self):
        self.prepare_offline()
        assert self.case == "verified" and not self.shell("pm", "path", APP, check=False)
        self.install(self.previous)
        self.cold("old-1", old=True)
        self.cold("old-2", old=True)
        assert self.report["boots"][-1]["external_game"], "未实际加载旧版外部脚本"
        assert "SHIOMI_OLD_STATE 1.0.6.3 verified" in self.errors()
        self.install(self.apk)
        self.cold("new")
        self.backup_panel("start")
        self.test_transfer()

    def test_transfer(self):
        start = self.shoot("start-panel", 1)
        name = self.save_to_downloads()
        self.tap(1158,630)
        self.picker("android-cancel")
        self.shell("input","keyevent","KEYCODE_BACK")
        assert self.delta(start, self.back_to_game("cancelled")) < 10
        self.repeated_cancel(start)
        # 无效文件只放入这台测试机的下载文件夹，检查错误信息确实位于模态层上方。
        broken = self.dest / ("Invalid-" + name)
        broken.write_bytes(b'{"format":"shiomi-reading-1","book":')
        target = "/sdcard/Download/" + broken.name
        assert self.shell("ls", target, check=False) != target
        self.call("push", str(broken), target)
        self.shell("am","broadcast","-a","android.intent.action.MEDIA_SCANNER_SCAN_FILE",
                   "-d","file://" + target, check=False)
        warning = self.select_file(broken.name, "invalid-message", 0.7)
        region = (*self.point(450,28), *self.point(1430,109))
        difference = self.delta(start.crop(region), warning.crop(region))
        self.report["warning_delta"] = difference
        assert difference > 3, "文件损坏提示未显示"
        assert self.delta(start, self.shoot("invalid-safe", 3.7)) < 10

        self.cold("resume-before")
        self.tap(232,435)
        original = self.shoot("original", 8)
        self.tap(915,887)
        time.sleep(2)
        self.tap(915,887)
        later = self.shoot("advanced", 3)
        assert self.delta(original, later) > 2, "没有前进到下一句"
        self.cold("later")
        self.backup_panel("later")
        self.select_file(name, "confirm")
        self.tap(800,660)
        self.shoot("after", 4)
        self.cold("reopened")
        self.backup_panel("final")
        path = "/sdcard/Android/data/" + APP + "/files/shiomi_saves_backup.zip"
        previous_size = self.shell("stat", "-c", "%s", path, check=False)
        self.tap(762,467)
        if previous_size.isdigit() and int(previous_size) > 0:
            self.shoot("replace", 2)
            self.tap(800,625)
        self.shoot("full-backup", 4)
        proof = marker(self.last_local())
        self.report["restore"] = proof
        before = self.report["export"]
        assert proof["revision"] > before["revision"] and all(proof[k] == v for k,v in before.items() if k != "revision")
        self.cold("reopen-again")
        self.tap(232,435)
        restored = self.shoot("restored", 8)
        self.report["screen_delta"] = self.delta(original, restored)
        assert self.report["screen_delta"] < self.delta(later,restored)
        self.shell("am","force-stop",APP)
        self.shell("sync")
        print("PASS", proof)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--apk", type=Path, required=True)
    cli.add_argument("--previous", type=Path, required=True)
    cli.add_argument("--avd", required=True)
    cli.add_argument("--out", type=Path, required=True)
    cli.set_defaults(case="verified", interrupt=False)
    Documents(cli.parse_args()).run()
