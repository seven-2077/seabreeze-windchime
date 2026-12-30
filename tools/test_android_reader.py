"""只在独立命名的测试模拟器上覆盖试读包。测试机内仅有生成的旧档，不接触 USB 设备。"""
from __future__ import annotations
import argparse
import io
import json
import os
from pathlib import Path
import re
import subprocess as sp
import time
import sys
import zipfile
from PIL import Image, ImageChops, ImageStat
import xml.etree.ElementTree as ET

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "game/python-packages"))
from shiomi import ledger

APP = "com.shiomi.seabreezewindchime.preview"
ACT = APP + "/org.renpy.android.PythonSDLActivity"
PORT = "51761"
SERIAL = "emulator-5574"


def apk_info(path: Path, version: str) -> int:
    sdk = Path(os.environ["RENPY_SDK"])
    tool = sdk / "rapt/Sdk/build-tools/35.0.0/aapt2.exe"
    line = sp.check_output([tool, "dump", "badging", path], timeout=30).decode("utf8", "replace").splitlines()[0]
    if f"name='{APP}'" not in line or f"versionName='{version}'" not in line:
        raise ValueError("只允许测试对应版本的独立试读包")
    return int(re.search(r"versionCode='(\d+)'", line).group(1))


class Phone:
    def __init__(self, args):
        self.dest = args.out.resolve()
        self.name = args.avd or "shiomi_" + args.case
        self.case = args.case
        if not re.fullmatch("shiomi_" + args.case + r"(?:_\d+)?", self.name):
            raise ValueError("仅允许专用测试设备")
        self.interrupt = args.interrupt
        if self.interrupt and self.case != "clean":
            raise ValueError("仅在全新的测试机中模拟第一次启动中断")
        self.apk = args.apk.resolve()
        self.previous = args.previous
        with zipfile.ZipFile(self.apk) as package:
            build = json.loads(package.read("assets/x-game/x-reading_base/x-build.json"))
            self.core = build["core"]
        assert set(self.core) == {"options", "screens", "ota_updater", "definitions", "episode_player"}
        self.report = {"case": self.case, "apk": self.apk.name, "versionCode": apk_info(self.apk, "1.1.0"),
                       "images": [], "boots": []}
        if args.case in ("clean", "api33"):
            if self.previous:
                raise ValueError("全新安装不需要旧包")
        else:
            if not self.previous:
                raise ValueError("升级测试必须提供旧版样包")
            self.report["previous"] = self.previous.name
            self.report["oldCode"] = apk_info(self.previous, "1.0.6")
            assert self.report["oldCode"] < self.report["versionCode"]
        avd = Path(os.environ["ANDROID_AVD_HOME"])
        if not (avd / (self.name + ".ini")).is_file() or os.environ.get("ANDROID_ADB_SERVER_PORT") != PORT:
            raise ValueError("测试设备或独立服务端口未就绪")
        root = Path(os.environ["ANDROID_HOME"])
        self.adb = [root / "platform-tools/adb.exe", "-P", PORT]
        self.emu = root / "emulator/emulator.exe"
        self.dest.mkdir(parents=True, exist_ok=False)

    def call(self, *args, timeout=35, check=True, raw=False):
        p = sp.run(self.adb + ["-s", SERIAL, *args], stdout=sp.PIPE, stderr=sp.PIPE, timeout=timeout)
        if check and p.returncode:
            raise RuntimeError(f"设备操作失败 {args[0]} {p.stderr.decode('utf8','replace')[:120]}")
        return p.stdout if raw else p.stdout.decode("utf8", "replace").strip()

    def shell(self, *args, **kw):
        return self.call("shell", *args, **kw)

    def pid(self):
        return self.shell("pidof", APP, check=False)

    def run(self):
        sp.run(self.adb + ["start-server"], timeout=30, check=True)
        if SERIAL.encode() in sp.check_output(self.adb + ["devices"], timeout=30):
            raise RuntimeError("已有设备占用这个测试端口")
        print("启动独立模拟器", self.name, flush=True)
        opts = [self.emu, "-avd", self.name, "-no-snapshot", "-no-window", "-no-audio", "-no-boot-anim",
                "-gpu", "swiftshader", "-cores", "2", "-memory", "2048", "-port", "5574", "-no-metrics"]
        with (self.dest / "emulator.log").open("xb") as log:
            proc = sp.Popen(opts, stdout=log, stderr=sp.STDOUT,
                            creationflags=sp.CREATE_NO_WINDOW | sp.BELOW_NORMAL_PRIORITY_CLASS)
            try:
                deadline = time.monotonic() + 320
                while time.monotonic() < deadline:
                    if proc.poll() is not None:
                        raise RuntimeError("测试机启动失败")
                    if self.shell("getprop", "sys.boot_completed", check=False) == "1":
                        break
                    time.sleep(2)
                else:
                    raise TimeoutError("系统启动超时")
                assert self.call("emu", "avd", "name").splitlines()[0] == self.name
                self.verify()
                self.report["passed"] = True
            finally:
                (self.dest / "report.json").write_text(
                    json.dumps(self.report, ensure_ascii=False, indent=2), encoding="utf8")
                if proc.poll() is None and self.call("emu", "avd", "name", check=False).splitlines()[:1] == [self.name]:
                    # 只关闭自己启动的专用模拟器。让刚导出的文件先写完，避免强制断电造成零字节文件。
                    self.shell("sync", check=False)
                    self.call("emu", "kill", check=False)
                    proc.wait(timeout=65)

    def install(self, apk):
        print("安装", apk.name, flush=True)
        status = self.call("install", "-r", str(apk), timeout=210)
        if "Success" not in status:
            raise RuntimeError("安装失败 " + status[-175:])

    def errors(self):
        log = self.call("logcat", "-d", "-s", "python:V", "AndroidRuntime:E")
        if any(x in log for x in ("Traceback (most recent call last)", "Full traceback:", "FATAL EXCEPTION", "阅读进度尚未写入",
                                   "读取进度失败", "An uncaught exception occurred")):
            raise RuntimeError("游戏启动或交互过程中出现异常")
        return log

    def system_nodes(self):
        # 首次打开系统文件页时，前台 Activity 可能早于可访问的控件树出现。
        for attempt in range(3):
            if attempt:
                time.sleep(.6)
            xml = self.call("shell", "-tt", "uiautomator", "dump", "/dev/tty", timeout=45)
            if "<?xml" not in xml or "</hierarchy>" not in xml:
                continue
            tree = ET.fromstring(xml[xml.index("<?xml"):xml.rindex("</hierarchy>")+len("</hierarchy>")])
            nodes = [node.attrib for node in tree.iter("node")]
            if nodes:
                return nodes
        raise RuntimeError("未能取得系统界面控件，无法确认操作目标")

    def choose(self, nodes, pattern):
        for node in nodes:
            if re.fullmatch(pattern, node.get("text", ""), flags=re.I):
                left, top, right, bottom = map(int, re.findall(r"\d+", node["bounds"]))
                self.shell("input", "tap", str((left + right)//2), str((top + bottom)//2))
                return
        raise AssertionError("未找到系统选择项 " + pattern)

    def immersive_visible(self):
        # dumpsys 也列出已失焦的历史窗口。只检查系统当前可见的首次全屏说明。
        windows = self.shell("dumpsys", "window", "windows")
        for block in re.split(r"(?m)^[ \t]*Window #\d+ ", windows)[1:]:
            if "u0 ImmersiveModeConfirmation}" in block.splitlines()[0]:
                return "mHasSurface=false" not in block and "isOnScreen=false" not in block
        return False

    def shoot(self, label, wait=2.5, *, frame_timeout=0):
        time.sleep(wait)
        assert self.pid(), "拍摄前游戏意外退出"
        window = self.shell("dumpsys", "activity", "activities")
        assert any(APP in line and "topResumedActivity=" in line for line in window.splitlines()), "不在游戏前台"
        # 仅限专用 API 33 空白机。识别系统首次进入全屏的说明，关闭后再留图。
        if self.immersive_visible():
            # 另一帧可能已经关闭提示。每次都重新读取可见控件，不按历史坐标点击游戏。
            for _ in range(3):
                nodes = self.system_nodes()
                if not self.immersive_visible():
                    break
                if any(re.fullmatch("Got it|知道了|我知道了", n.get("text",""), flags=re.I) for n in nodes):
                    self.choose(nodes, "Got it|知道了|我知道了")
                    time.sleep(1.5)
                    break
                time.sleep(1)
            if self.immersive_visible():
                (self.dest / (label + "-immersive.png")).write_bytes(self.call("exec-out","screencap","-p",raw=True))
                raise AssertionError("全屏提示仍在遮挡游戏")
        # 只有从系统文件页返回后马上观察提示时才采集连续帧。保留转屏黑帧，持续黑屏仍须失败。
        started = time.monotonic()
        count = 0
        while True:
            buf = self.call("exec-out", "screencap", "-p", raw=True, timeout=70)
            im = Image.open(io.BytesIO(buf)).convert("RGB")
            if im.getbbox() is not None or time.monotonic() - started >= frame_timeout:
                break
            count += 1
            (self.dest / f"{label}-blank-{count}.png").write_bytes(buf)
            time.sleep(.15)
        if count:
            observation = dict(count=count, elapsed=round(time.monotonic()-started, 3))
            self.report.setdefault("blank_frames", {})[label] = observation
            print("已记录文件页返回过程", label, observation, flush=True)
        (self.dest / (label + ".png")).write_bytes(buf)
        assert im.width > im.height and im.height >= 600, im.size
        assert im.getbbox() is not None, f"{label} 处于前台但仍为黑屏"
        self.shape = im.size
        self.report["resolution"] = list(im.size)
        self.report["images"].append(label)
        print("留图", label, self.shape, flush=True)
        self.errors()
        return im

    def point(self, x, y):
        w, h = self.shape
        ratio = min(w / 1920, h / 1080)
        return (round((w - 1920 * ratio) * .5 + x * ratio), round((h - 1080 * ratio) * .5 + y * ratio))

    def tap(self, x, y):
        self.shell("input", "tap", *map(str, self.point(x, y)))

    @staticmethod
    def delta(left, right):
        if left.size != right.size:
            return 255
        diff = ImageChops.difference(left.convert("RGB"), right.convert("RGB"))
        return round(sum(ImageStat.Stat(diff).mean) / 3, 3)

    @classmethod
    def check_navigation(cls, cover, records, shelf, system):
        # 与相邻两个页面比较，避免窗口没关、后续点击被挡住时误判成功。
        assert cls.delta(cover, shelf) > 25, "未进入书架"
        assert cls.delta(records, shelf) > 9, "系统返回键没有收起拾光记忆"
        assert cls.delta(shelf, system) > 4, "没有切换到版本与空间"

    @staticmethod
    def scripts_outside_app(lines):
        valid = re.compile(r"/data/(?:user/\d+|data)/" + re.escape(APP) + r"/files/game/?")
        paths = [path for line in lines for path in line.split("Mobile search paths:", 1)[-1].strip().split()]
        if not paths:
            raise ValueError("未取得实际脚本搜索目录")
        return any(not valid.fullmatch(path) for path in paths)

    def cold(self, label, old=False):
        self.shell("am", "force-stop", APP)
        self.call("logcat", "-c")
        self.shell("input", "keyevent", "KEYCODE_WAKEUP")
        self.shell("wm", "dismiss-keyguard")
        result = self.shell("am", "start", "-W", "-n", ACT, timeout=90)
        print("前台启动", label, " ".join(result.split())[:380], flush=True)
        if "Error:" in result or "Status: ok" not in result:
            raise RuntimeError("调起游戏失败")
        first = time.monotonic()
        deadline = first + 160
        while time.monotonic() < deadline:
            time.sleep(2)
            log = self.errors()
            ready = "SHIOMI_OLD_STATE" in log if old and self.case not in ("nopatch", "finished") else "Hid presplash." in log
            if "Mobile search paths" in log and ready and (old or "SHIOMI_CORE" in log):
                break
            if "onDestroy()" in log or (time.monotonic() - first > 8 and not self.pid()):
                break
        else:
            print("等待引擎初始化超时", label, flush=True)
        if "Mobile search paths" not in log or not ready:
            print("未就绪", label, "进程", self.pid(), "日志尾部", log[-800:], flush=True)
            windows = self.shell("dumpsys", "activity", "activities", check=False)
            print("本次前台", next((s.strip() for s in windows.splitlines() if "topResumedActivity=" in s), "无"), flush=True)
            (self.dest / (label + "-incomplete.png")).write_bytes(
                self.call("exec-out", "screencap", "-p", raw=True, timeout=70))
            raise RuntimeError("未观察到游戏正常启动")
        paths = [x for x in log.splitlines() if "Mobile search paths" in x]
        evidence = {"phase":label, "mobile_search":bool(paths),
                    "external_game":self.scripts_outside_app(paths),
                    "has_fixture": "SHIOMI_FIXTURE" in log, "hotpatch": "1.0.6.3" in log}
        self.report["boots"].append(evidence)
        print("启动记录", evidence, flush=True)
        if old and label == "old-1":
            assert evidence["has_fixture"], "旧包未完成初始化"
            assert evidence["hotpatch"] == (self.case not in ("nopatch", "finished")), "旧补丁预置结果不正确"
        if not old:
            assert paths and not evidence["external_game"] and not evidence["has_fixture"]
        capture = self.shoot(label, 4 if old else 7)
        if not old:
            log = self.errors()
            match = re.search(r"SHIOMI_CORE ([a-z_0-9 =]+)", log)
            assert match, "核心脚本未能全部登记"
            loaded = dict(pair.split("=") for pair in match[1].strip().split())
            assert loaded == self.core, "脚本来源与安装包不符"
            evidence["scripts"] = loaded
            launch = re.search(r"SHIOMI_ENGINE changed=(true|false) interrupted=(true|false) incomplete=(true|false)", log)
            assert launch, "缺少运行库检查结果"
            evidence["engine"] = dict(zip(("changed", "interrupted", "incomplete"), (v == "true" for v in launch.groups())))
        return capture

    def position(self, label):
        # 由游戏公开的备份界面导出。只在专用测试机上读取本次生成的备份，绝不读取应用私有目录。
        path = "/sdcard/Android/data/" + APP + "/files/shiomi_saves_backup.zip"
        previous_size = self.shell("stat", "-c", "%s", path, check=False)
        existed = previous_size.isdigit() and int(previous_size) > 0
        if existed and self.case != "api33":
            raise RuntimeError("空白验收机上不应有旧的导出文件")
        self.tap(282, 700)
        self.shoot("progress", 3)
        self.tap(1725, 71)
        self.shoot("backup", 3)
        self.tap(762, 467)
        if existed:
            self.shoot("backup-replace", 1.6)
            self.tap(801, 625)
        self.shoot("exported", 3.5)
        buf = self.call("exec-out", "cat", path, raw=True)
        if not buf.startswith(b"PK"):
            raise RuntimeError("未能取得导出的备份包")
        with zipfile.ZipFile(io.BytesIO(buf)) as backup:
            assert not backup.testzip() and "persistent" in backup.namelist()
            records = [ledger.parse(backup.read(n)) for n in ledger.FILES if n in backup.namelist()]
        assert records, "备份中没有阅读记录"
        book = max(records, key=lambda d: d["revision"])
        marker = {"focus":book["focus"], "format":book["schema"], "revision":book["revision"]}
        if self.case == "finished":
            assert book["focus"] == "serial" and book["serial"] == "s2_ep02", marker
            finished = book["episodes"]["s2_ep01"]
            assert finished["completed"] and finished["affection_applied"]["shiori"] == 1
            assert finished["choice_history"]["c003"] == 1 and book["unlocks"].get("clear_hina")
            assert "cg_common_opening" in book["unlocks"]["unlocked_cgs"]
            marker.update(episode=book["serial"], previous_complete=True, affection=1, choice=1)
        elif self.previous or self.case == "api33":
            assert book["focus"] == "serial" and book["serial"] == "s2_ep01", marker
            item = book["episodes"][book["serial"]]
            marker.update(episode=book["serial"], choice=item["choice_history"].get("c003"),
                         step=item["branch_path"][-1]["sub_step_id"], affection=item["affection_applied"]["shiori"],
                         ending=book["unlocks"].get("clear_hina", False),
                         gallery="cg_common_opening" in book["unlocks"]["unlocked_cgs"])
            assert marker["choice"] == 1 and marker["step"] == "c003_o2_s02", marker
            assert marker["affection"] == 1 and marker["ending"] and marker["gallery"], marker
        else:
            assert book["focus"] == "main" and book["route"] == "main", marker
            marker.update(chapter=book["routes"]["main"]["anchor"])
            assert marker["chapter"] == "common_ch01", marker
        self.report.setdefault("positions", {})[label] = marker
        print("内容位置", label, marker, flush=True)
        return {k:v for k,v in marker.items() if k != "revision"}

    def interrupt_first_start(self):
        self.call("logcat", "-c")
        self.shell("am", "start", "-n", ACT)
        deadline = time.monotonic() + 40
        while time.monotonic() < deadline:
            log = self.errors()
            if "Hid presplash." in log:
                raise AssertionError("中断太迟，未覆盖首帧之前的恢复")
            if "SHIOMI_ENGINE" in log:
                self.shell("am", "force-stop", APP)
                stopped = self.errors()
                assert "Hid presplash." not in stopped and not self.pid()
                self.report["interrupted_first_start"] = True
                print("已在程序解包开始后、首帧之前中断", flush=True)
                return
            time.sleep(.09)
        raise AssertionError("未到达程序解包阶段")

    def prepare_offline(self):
        self.shell("settings", "put", "system", "screen_off_timeout", "1800000")
        self.shell("input", "keyevent", "82")
        self.shell("svc", "wifi", "disable")
        self.shell("svc", "data", "disable")
        self.report["api"] = self.shell("getprop", "ro.build.version.sdk")

    def verify(self):
        self.prepare_offline()
        self.shell("wm", "size", "720x1520")
        self.shell("wm", "density", "293")
        already = self.shell("pm", "path", APP, check=False)
        if self.case != "api33" and already:
            raise RuntimeError("升级与首装用例必须用空白测试机，保留原环境")
        if self.previous:
            self.install(self.previous)
            self.cold("old-1", old=True)
            if self.case not in ("nopatch", "finished"):
                assert "SHIOMI_OLD_STATE 1.0.6.3 pending" in self.errors(), "未确认旧版补丁待验证状态"
            if self.case == "verified":
                self.cold("old-2", old=True)
                assert self.report["boots"][-1]["external_game"]
                assert "SHIOMI_OLD_STATE 1.0.6.3 verified" in self.errors(), "未确认旧版补丁生效"
            self.shell("am", "force-stop", APP)
        self.install(self.apk)
        if self.interrupt:
            self.interrupt_first_start()
        a = self.cold("cover-1")
        if self.interrupt:
            assert self.report["boots"][-1]["engine"]["interrupted"], "没有识别引擎启动中断"
            assert "Extracting private assets." in self.errors(), "没有重新解包启动文件"
        b = self.cold("cover-2")
        self.report["cover_delta"] = self.delta(a,b)
        assert self.report["cover_delta"] < 28, "两次冷启画面差异过大"
        assert not any(self.report["boots"][-1]["engine"].values()), "重复启动不应重解包"
        if self.case in ("clean", "api33"):
            self.tap(282, 700)
            cards = self.shoot("postcards", 3)
            assert self.delta(b, cards) > 18, "未能打开明信片读档"
            self.tap(1518, 71)
            records = self.shoot("records")
            assert self.delta(cards, records) > 8, "没有打开续读记录"
            self.shell("input", "keyevent", "KEYCODE_BACK")
            assert self.delta(cards, self.shoot("back-postcards", 2)) < 12, "系统返回键没有回到读档页"
            self.shell("input", "keyevent", "KEYCODE_BACK")
            back = self.shoot("back", 2)
            assert self.delta(back, b) < 20, "系统返回键没有回到首页"
            self.tap(1640, 820)
            shelf = self.shoot("shelf", 4)
            for attempt in range(3):
                if self.delta(b, shelf) > 25:
                    break
                shelf = self.shoot("shelf-ready-%d" % attempt, 2)
            self.tap(1650, 158)
            system = self.shoot("system", 3)
            self.check_navigation(b, records, shelf, system)
            b = self.cold("cover-3")
        if self.case == "clean":
            self.tap(291, 560)
        else:
            self.tap(232, 435)
        if self.case == "finished":
            self.shoot("second-recap", 5)
            self.tap(960, 770)
        reading = self.shoot("reading", 9)
        self.report["read_delta"] = self.delta(b, reading)
        assert self.report["read_delta"] > 28, "主按钮没有进入阅读页"
        # 先切后台再原进程回前台，之后再测试在后台被系统关闭。
        before = self.pid()
        self.shell("input", "keyevent", "KEYCODE_HOME")
        time.sleep(5)
        self.shell("am", "start", "-n", ACT)
        resumed = self.shoot("resumed", 6)
        self.report["same_process"] = bool(before and before == self.pid())
        self.report["resume_delta"] = self.delta(reading, resumed)
        assert self.report["same_process"] and self.report["resume_delta"] < 18, "切后台回来时画面跳转"
        self.shell("input", "keyevent", "KEYCODE_HOME")
        time.sleep(5)
        restored = self.cold("cold-restore")
        if self.delta(restored, b) < self.delta(restored, reading):
            self.report["cold_path"] = "home"
            self.tap(232, 435)
            restored = self.shoot("cold-continue", 8)
        else:
            self.report["cold_path"] = "direct"
        self.report["restore_delta"] = self.delta(reading, restored)
        assert self.report["restore_delta"] < 25, "冷启动后阅读位置需要人工复核"
        again = self.cold("backup-cover")
        assert self.delta(again, b) < 28, "导出前没有回到首页"
        self.position("cold")
        self.shell("am", "force-stop", APP)
        print("PASS", self.case, self.report["cold_path"], self.report["restore_delta"], flush=True)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--case", choices=("clean", "verified", "pending", "nopatch", "api33", "finished"), required=True)
    cli.add_argument("--avd", help="专用模拟器名称，重试时可在默认名称后加数字后缀")
    cli.add_argument("--apk", type=Path, required=True)
    cli.add_argument("--previous", type=Path)
    cli.add_argument("--interrupt", action="store_true", help="全新测试机上模拟首页出现前进程退出")
    cli.add_argument("--out", type=Path, required=True)
    Phone(cli.parse_args()).run()
