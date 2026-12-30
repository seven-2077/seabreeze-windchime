"""真实引擎跨进程读档测试。临时项目包含完整底本，不读写开发项目存档。"""
from pathlib import Path
import json
import os
import sys
import shutil
import tempfile
import subprocess
import unittest

from test_player_experience_regression import find_renpy_sdk
from build_reading_content import stage_base

ROOT = Path(__file__).resolve().parents[1]

PROBE = r'''
init 999 python:
    def _qa_reader():
        import os, json, traceback
        import renpy.display.screen as sc
        mode = os.environ["QA_MODE"]
        result = {}
        def run():
            renpy.game.log = renpy.python.RollbackLog()
            renpy.game.contexts = [renpy.execution.Context(True)]
            renpy.game.after_init = True
            renpy.execute_default_statement(True)
            renpy.translation.change_language("schinese", rebuild=True)
            sc.prepare_screens()
            renpy.game.interface.enter_context()
            renpy.context()._menu = renpy.context()._main_menu = False
            store.main_menu = False
            renpy.game.log.begin(force=True)
            result["path"] = config.savedir
            if mode == "high":
                persistent.save_schema = 5
                persistent.font_scale = 1.4
                renpy.save_persistent()
                return
            if mode == "locked":
                assert persistent.save_schema == 5, persistent.save_schema
                assert _reading.blocked and not config.save_persistent
                return
            if mode == "legacy":
                persistent.ota_progress = {"s2_ep01":{"id":"s2_ep01", "completed":True,
                    "affection_applied":{"hina":2}}}
                persistent.clear_hina = True
                persistent.font_scale = 1.4
                renpy.save_persistent()
                return
            reader_start()
            assert not _reading.blocked, _reading.blocked
            db = _reading.db
            assert db is not None
            assert not ota_hotpatch_supported()
            cat = ota_get_catalog()
            if mode.startswith("journey_"):
                _verify_two_episodes(mode)
                return
            if mode in ("resources", "resources_reboot"):
                import io, copy, zipfile
                from pathlib import Path
                eid = "s2_ep01"
                names = ["bg/hello.png", "sprites/guest.png"]
                if mode == "resources_reboot":
                    assert ota_find_shared_asset("bg/hello.png")
                    assert reader_home(True)["action"] == "play"
                    assert any(x["id"] == "spring" and x["is_installed"] for x in ota_get_asset_packs())
                    return
                # 混入旧目录、临时解压、旧版名同图不同，均不能污染随包美术。
                builtin = next(iter(_reading.assets))
                original = next(iter(_reading.assets[builtin]))
                legacy = Path(config.savedir) / "ota_assets" / "zzz.tmp_extract" / original
                legacy.parent.mkdir(parents=True)
                legacy.write_bytes(b"old")
                ota_refresh_shared_asset_index()
                assert ota_find_shared_asset(original) == _reading.assets[builtin][original]
                data = copy.deepcopy(_reading.catalog)
                data["revision"] += 1
                stream = io.BytesIO()
                with renpy.file(_reading.assets[builtin][original]) as fh:
                    image = fh.read()
                with zipfile.ZipFile(stream,"w") as f:
                    for name in names:
                        f.writestr(name, image)
                blob = stream.getvalue()
                pack = dict(id="spring", status="ready", size_bytes=len(blob), title="春季",
                    sha256=_reader_book.digest(blob), url="https://github.com/seven-2077/seabreeze-windchime/releases/download/art2/spring.zip")
                data["asset_packs"].append(pack)
                data["episodes"][0]["depends"] = ["spring"]
                _reading.accept_catalog(renpy, data)
                assert reader_home(True)["action"] == "assets", reader_home(True)["action"]
                target = next(e for e in ota_get_catalog() if e["id"] == eid)
                assert target["missing_assets"] == ["spring"]
                assert not ota_get_pending_auto_download_episodes()
                store.ota_in_episode = True
                store.ota_active_ep_id = "s2_ep02"
                _ota_init_active_episode_session()
                def open_local(url, timeout=8, extra_headers=None):
                    resp = io.BytesIO(blob)
                    resp.headers = {"Content-Length":str(len(blob))}
                    resp.status = 200
                    return resp
                store._ota_urlopen = open_local
                assert not ota_find_shared_asset(names[0])
                success, reason = _ota_download_single_asset_pack_sync(pack)
                assert success, reason
                _ota_bump(downloading=False, downloading_asset_id=None)
                assert not ota_find_shared_asset(names[0]), "本集播放中途切换了画面来源"
                assert reader_home(True)["action"] == "play"
                store.ota_in_episode = False
                assert Path(ota_find_shared_asset(names[0])).read_bytes() == image
                assert any(x["id"] == "spring" and x["is_installed"] for x in ota_get_asset_packs())
                return
            if mode == "prefetch":
                calls = []
                store.ota_maybe_auto_download_episodes = lambda sync_for_test=False, only=None: calls.append(only) or "started:1"
                store.ota_is_on_wifi = store.ota_is_network_connected = lambda: True
                store.ota_get_next_episode = lambda eid: {"id":"s2_ep02","url":"test"}
                store.ota_download_episode_async = lambda ep: calls.append("manual")
                persistent.ota_auto_download_episodes = True
                os.environ.pop("SHIOMI_SKIP_AUTO_OTA", None)
                reader_set_mode(True)
                ota_prefetch_next_episode("s2_ep01")
                assert not calls, calls
                reader_set_mode(False)
                ota_prefetch_next_episode("s2_ep01")
                assert calls == ["s2_ep02"], calls
                return
            if mode == "channel":
                import copy
                data = copy.deepcopy(_reading.catalog)
                data.update(revision=data["revision"] + 1, latest_apk_version="1.2.1", latest_apk_size_bytes=18,
                            latest_apk_sha256="f"*64,
                            latest_apk_url="https://github.com/seven-2077/seabreeze-windchime/releases/download/v1.2.1/upgrade.apk")
                for channel in ("android-preview", "windows-preview", "windows"):
                    _reading.channel = channel
                    _ota_apply_manifest(data, "渠道测试")
                    assert not ota_has_apk_update(), channel
                    assert ota_get_apk_info()["check_state"] == "other_channel"
                    assert ota_download_apk_async(sync_for_test=True) == "unsupported"
                    assert ota_update_badge_count() == 0
                _reading.channel = "android"
                _ota_apply_manifest(data, "渠道测试")
                assert ota_has_apk_update()
                _reading.last_synced = False
                ota_state["offline"] = True
                ota_state["latest_apk_url"] = OTA_RELEASES_WEB_URL
                info = ota_get_apk_info()
                assert info["check_state"] == "offline" and info["direct_url"] == data["latest_apk_url"]
                return
            if mode == "real_queue":
                _reading.channel = "android"
                import copy, io, threading, time, zipfile
                new = copy.deepcopy(_reading.catalog)
                new["revision"] += 1
                eid = "w06_ep01"
                target = dict(new["episodes"][-1], id=eid, title="下一集", week=6, episode=1)
                script = _reader_book.encode({"id":eid,"script":[{"id":"s","op":"say","text":"新内容"}]})
                stream = io.BytesIO()
                with zipfile.ZipFile(stream, "w") as z:
                    z.writestr("episode.json", script)
                blob = stream.getvalue()
                sig = _reader_book.digest(blob)
                target.update(url="https://raw.githubusercontent.com/seven-2077/seabreeze-windchime/main/ota/v2/episodes/w06_ep01-" + sig[:20] + ".zip",
                            sha256=sig, script_sha256=_reader_book.digest(script), size_bytes=len(blob))
                new["episodes"].append(target)
                new["story_order"].append(eid)
                new.update(latest_apk_version="1.1.1", latest_apk_url="https://github.com/seven-2077/seabreeze-windchime/releases/download/v1.1.1/shiomi.apk",
                           latest_apk_size_bytes=len(blob), latest_apk_sha256=sig)
                requests = []
                def open_local(url, timeout=None, extra_headers=None):
                    requests.append((url, threading.get_ident()))
                    if "manifest.json" in url:
                        invalid = dict(new, episodes=new["episodes"][:-2])
                        return io.BytesIO(_reader_book.encode(invalid if len(requests)==1 else new))
                    resp = io.BytesIO(blob)
                    resp.headers = {"Content-Length":str(len(blob))}
                    resp.status = 200
                    return resp
                store._ota_urlopen = open_local
                store.ota_is_on_wifi = lambda: True
                store.ota_is_network_connected = lambda: True
                store.ota_get_public_dir = lambda: os.path.join(config.savedir, "sandbox")
                persistent.ota_auto_download_episodes = persistent.ota_wifi_only = True
                persistent.ota_route_mode = "mirror2"
                assert "fastly." in ota_get_manifest_urls()[0], ota_get_manifest_urls()
                persistent.ota_route_mode = "mirror1"
                assert "gcore." in ota_get_manifest_urls()[0]
                persistent.ota_route_mode = "direct"
                assert "raw.githubusercontent.com" in ota_get_manifest_urls()[0]
                persistent.ota_route_mode = "auto"
                os.environ["SHIOMI_SKIP_AUTO_OTA"] = "0"
                ota_check_updates_async(silent=True)
                deadline = time.monotonic() + 20
                while time.monotonic() < deadline and (ota_is_busy() or not ota_get_installed_info(eid)):
                    time.sleep(0.06)
                ota_flush_pending_persistent()
                assert not ota_is_busy()
                assert len(requests) == 3, requests
                assert all(n!=threading.get_ident() for _, n in requests)
                assert all("/ota/v2/" in url for url, _ in requests)
                assert reader_home()["action"] == "start"
                assert ota_load_episode_data(eid)[1]["script"][0]["text"] == "新内容"
                assert ota_get_apk_info()["check_state"] == "has_update"
                assert not ota_get_apk_info()["ready_install"]
                ota_download_apk_async(sync_for_test=True)
                info = ota_get_apk_info()
                assert len(requests) == 4 and requests[-1][0] == new["latest_apk_url"]
                assert info["ready_install"]
                with open(info["downloaded_path"], "ab") as fp:
                    fp.write(b"changed")
                assert not ota_launch_apk_installer()
                assert not ota_get_apk_info()["ready_install"]
                return
            if mode.startswith("v2_"):
                import io, copy, zipfile
                if mode == "v2_offline":
                    assert len(cat) == 36 and cat[-1]["is_installed"]
                    assert ota_load_episode_data("w06_ep01")[1]["script"][0]["text"] == "新集"
                    assert ota_load_episode_data("s2_ep01")[1]["script"][0]["text"] == "同号修订"
                    old = copy.deepcopy(_reading.catalog)
                    new = copy.deepcopy(old)
                    new["revision"] += 1
                    new["episodes"][-1]["revoked"] = True
                    _ota_apply_manifest(new, "本地")
                    assert not ota_get_installed_info("w06_ep01")
                    assert not ota_get_next_episode("w05_ep07")
                    assert ota_load_episode_data("w06_ep01") == (None, None)
                    try:
                        _ota_apply_manifest(old, "旧镜像")
                        assert False
                    except ValueError:
                        pass
                    return
                if mode == "v2_retired":
                    assert len(cat) == 35
                    assert ota_load_episode_data("w06_ep01") == (None, None)
                    assert ota_get_catalog(True)[-1]["revoked"]
                    return
                new = copy.deepcopy(_reading.catalog)
                new["revision"] += 1
                new["story_order"].append("w06_ep01")
                new["episodes"].append(dict(new["episodes"][-1], id="w06_ep01", title="新集"))
                files = {}
                for item, msg in [(new["episodes"][-1], "新集"), (new["episodes"][0], "同号修订")]:
                    ep = dict(id=item["id"], script=[dict(op="say", id="first", text=msg)])
                    raw = _reader_book.encode(ep)
                    stream = io.BytesIO()
                    with zipfile.ZipFile(stream, "w") as archive:
                        archive.writestr("episode.json", raw)
                    payload = stream.getvalue()
                    item.update(sha256=_reader_book.digest(payload), size_bytes=len(payload),
                                script_sha256=_reader_book.digest(raw))
                    item["url"] = "https://raw.githubusercontent.com/seven-2077/seabreeze-windchime/main/ota/v2/episodes/" + item["id"] + ".zip"
                    files[item["id"]] = payload
                _ota_apply_manifest(new, "本地")
                assert [e["id"] for e in ota_get_pending_auto_download_episodes()] == ["s2_ep01", "w06_ep01"]
                assert ota_get_next_episode("w05_ep07")["id"] == "w06_ep01"
                assert ota_get_apk_info()["check_state"] == "no_release"
                assert ota_download_apk_async(auto_triggered=True) == "disabled"
                calls = []
                wifi = [True]
                def partial_response(url, timeout=None, extra_headers=None):
                    eid = url.rsplit("/", 1)[-1].split(".")[0]
                    part = (extra_headers or {}).get("Range", "")
                    calls.append((eid, part))
                    blob = files[eid]
                    stream = io.BytesIO(blob[52:] if part else blob[:52])
                    stream.status = 206 if part else 200
                    stream.headers = {"Content-Length": str(len(blob) - (52 if part else 0))}
                    if len(calls) == 1:
                        stream.close_original = stream.close
                        def drop_after_first():
                            stream.close_original()
                            wifi[0] = False
                        stream.close = drop_after_first
                    return stream
                store._ota_urlopen = partial_response
                store.ota_is_on_wifi = lambda: False
                store.ota_is_network_connected = lambda: True
                persistent.ota_auto_download_episodes = True
                persistent.ota_wifi_only = True
                assert not calls
                assert "waiting_wifi" in ota_maybe_auto_sync_all() and not calls
                assert ota_maybe_auto_download_episodes(True) == "waiting_wifi"
                store.ota_is_on_wifi = lambda: wifi[0]
                ota_maybe_auto_download_episodes(True)
                assert calls == [("s2_ep01", "")], calls
                assert ota_snapshot()["auto_next"] == "wifi"
                assert not ota_get_installed_info("w06_ep01")
                wifi[0] = True
                ota_maybe_auto_download_episodes(True)
                ota_flush_pending_persistent()
                assert not ota_get_pending_auto_download_episodes(), (calls, ota_snapshot().get("error"))
                assert calls == [(e, part) for e in ("s2_ep01", "w06_ep01") for part in ("", "bytes=52-")], calls
                store.ota_download_apk_async = lambda **kwargs: calls.append("apk")
                store.ota_maybe_auto_download_hotpatch = lambda: calls.append("patch")
                ota_maybe_auto_sync_all()
                assert "apk" not in calls and "patch" not in calls
                assert ota_load_episode_data("w06_ep01")[1]["script"][0]["text"] == "新集"
                assert ota_load_episode_data("s2_ep01")[1]["script"][0]["text"] == "同号修订"
                return
            assert len(cat) == 35, (len(cat), ota_snapshot()["status"])
            assert all(item["is_installed"] for item in cat)
            assert sum(1 for x in ota_get_asset_packs() if x["is_installed"]) == 3
            if mode in ("io", "empty_choice", "io_reopen"):
                eid = "s2_ep01"
                if mode == "io_reopen":
                    assert reader_home()["id"] == "s2_ep02"
                    assert ota_is_episode_watched(eid)
                    assert db.data["episodes"][eid]["affection_applied"] == {"hina":1}
                    return
                store.ota_active_ep_id = eid
                store.ota_in_episode = True
                store.reader_episode_sha = reader_content_id(eid)
                script = [{"op":"choice", "id":"c", "options":[{"label":"左", "id":"left",
                    "affection":["hina",1], "steps":[]}]}, {"op":"say", "id":"s", "text":"已选择"}]
                episode = dict(id=eid, script=script)
                vm = _ota_vm_create("", episode, script)
                assert _ota_vm_next_interaction(vm, "", episode, script)[0] == "choice"
                _ota_vm_complete_choice(0, vm, episode, script)
                if mode == "empty_choice":
                    last = db.data["episodes"][eid]
                    assert last["option_ids"] == {"c":"left"}, last
                    assert last["branch_path"][0]["option_idx"] == 0
                    mapped, note = _reader_content.rebind(last, episode)
                    assert not note
                    again = _ota_vm_create("", episode, script, saved_rec=mapped)
                    assert _ota_vm_next_interaction(again, "", episode, script)[0] == "say"
                    assert store.affection["hina"] == 1
                    revision = db.data["revision"]
                    cp = dict(db.data["episodes"][eid], ts=9999, updated_at="2027")
                    reader_record_episode(cp)
                    assert db.data["revision"] == revision
                    return
                assert _ota_vm_next_interaction(vm, "", episode, script)[0] == "say"
                before = _reader_book.encode(db.data)
                original_fn = _reader_book.atomic
                def full(path, value):
                    raise OSError("没有可用空间")
                _reader_book.atomic = full
                assert _ota_vm_next_interaction(vm, "", episode, script)[0] == "done"
                assert _reading.pending and _reading.save_error
                assert not ota_is_episode_watched(eid)
                assert _reader_book.encode(db.data) == before
                reader_retry_write()
                assert _reading.pending
                _reader_book.atomic = original_fn
                assert not reader_write(db.commit, focus="main"), "不能用下一次写入抹掉待重试的结算"
                reader_retry_write()
                assert not _reading.pending
                assert ota_is_episode_watched(eid) and db.data["episodes"][eid]["completed"]
                assert reader_home()["id"] == "s2_ep02"
                return
            if mode == "pin":
                import copy, io, zipfile
                eid = "s2_ep01"
                _, old = ota_load_episode_data(eid)
                original = reader_content_id(eid)
                key = next(s["id"] for s in old["script"] if s.get("op") == "choice")
                choice = next(s for s in old["script"] if s.get("id") == key)
                opt = choice["options"][1]
                sub = next(s for s in opt["steps"] if s["op"] == "say")
                snap = {"id":eid, "idx":116, "step_id":key, "content_revision":original,
                        "choice_history":{key:1}, "option_ids":{key:opt["id"]},
                        "choice_fps":{key:"id:" + opt["id"]},
                        "branch_path":[dict(choice_key=key, option_idx=1, sub_step_id=sub["id"])],
                        "affection_applied":{"shiori":1}}
                db.record(snap)
                _reading.sync_progress(persistent)
                def update(revised):
                    manifest = copy.deepcopy(_reading.catalog)
                    manifest["revision"] += 1
                    meta = manifest["episodes"][0]
                    stream = io.BytesIO()
                    raw = _reader_book.encode(revised)
                    with zipfile.ZipFile(stream, "w") as z:
                        z.writestr("episode.json", raw)
                    meta.update(script_sha256=_reader_book.digest(raw), sha256=_reader_book.digest(stream.getvalue()),
                                size_bytes=len(stream.getvalue()))
                    _ota_apply_manifest(manifest, "本地")
                    path = os.path.join(config.savedir, "qa.zip")
                    with open(path, "wb") as fp:
                        fp.write(stream.getvalue())
                    ota_install_local_zip(path, meta)
                changed = copy.deepcopy(old)
                alt = next(s for s in changed["script"] if s.get("id") == key)
                alt["options"].reverse()
                alt["options"][0]["label"] = "调整后的文字"
                update(changed)
                pin, cp, reason = reader_resolve_resume(eid, snap)
                assert not reason and cp["choice_history"][key] == 0 and pin != original
                alt["options"].pop(0)
                update(changed)
                pin, cp, reason = reader_resolve_resume(eid, snap)
                assert reason and pin == original, "原版在机时应该固定原内容"
                unknown = dict(snap, content_revision="f"*64)
                assert not reader_resolve_resume(eid, unknown)[0], "正反映射都不确定，保留进度"
                store.ota_active_ep_id = eid
                store.ota_resume_from_checkpoint = True
                store.ota_in_episode = True
                _ota_init_active_episode_session()
                ev = _ota_vm_next_interaction()
                assert ev[0] == "say" and ev[2] == sub["text"]
                assert store.reader_episode_sha == original and store.affection["shiori"] == 1
                return
            if mode == "reread":
                assert persistent.clear_rion and "winter" in persistent.unlocked_journal_stamps
                assert persistent.favorite_quotes[0]["raw"] == "留下这句"
                assert "new_cg" in persistent.unlocked_cgs
                assert reader_home()["action"] == "main"
                assert _reading.active_build and _reading.active_build != config.version
                return
            if mode == "offline_ui":
                ota_state["offline"] = True
                assert ota_get_apk_info()["check_state"] == "offline", ota_get_apk_info()["check_state"]
                assert reader_shelf_action(cat[0]) == "开始阅读"
                assert reader_shelf_action(cat[1]) == "试读本集"
                assert reader_shelf_number(cat[7]).startswith("第 8 集")
                assert "第 2 周" in reader_shelf_number(cat[7])
                assert reader_shelf_number(dict(cat[7], kind="extra")) == "番外"
                assert reader_filter([dict(cat[0], is_watched=True), cat[1]], False) == [cat[1]]
                assert reader_month_name({"key":"2026-09", "count":10}) == "2026 年 9 月"
                assert len(reader_caption({"action":"play","id":"s2_ep01","checkpoint":{"idx":1150,
                                    "scene_location":"海"*72}})[1]) <= 17
                assert reader_endnote({"action":"play","id":"w02_ep01"}).endswith("第 8 集。")
                assert "更新" in reader_endnote({"action":"upgrade","id":"w02_ep01"})
                assert "未保存" not in reader_endnote({"action":"caught"})
                assert "公告" not in reader_memory({"serial":"s2_ep01","episodes":{
                    "s2_ep01":{"preview":"公告","completed":True}}})
                quote = reader_memory({"serial":"s2_ep01", "episodes":{
                    "s2_ep01":{"preview":"「海边的第一句……"}}})
                assert quote.count("「") == quote.count("」") == 1 and "海边" in quote, quote
                assert reader_shelf_action(dict(cat[0], is_watched=True)) == "回顾本集"
                assert all(e["builtin"] for e in cat)
                assert not [s for s in get_shiomi_journal_data()["stamps"] if s["id"] == "autumn" and s["unlocked"]]
                assert not ota_get_storage_summary()["installed_count"]
                ota_state["offline"] = False
                assert ota_get_apk_info()["check_state"] == "unchecked"
                ota_state["error"] = "网络超时"
                assert ota_get_apk_info()["check_state"] == "error"
                persistent.ota_last_check = "2026-11-01 15:03"
                assert reader_sync_text() == "尚未同步"
                persistent.reader_last_sync = "2026-12-27 18:37"
                assert reader_sync_text() == "上次同步 2026-12-27 18:37"
                assert "12.27 18:37" in reader_caption({"action":"waiting","last":cat[-1]})[1]
                assert "第 2 集" in reader_recovery_text({"focus":"serial", "serial":"s2_ep02",
                                                       "episodes":{"s2_ep02":{"idx":513}}})
                assert "第 2 集" not in reader_recovery_text({"focus":"choose"})
                assert "玻璃花房" in reader_recovery_text({"focus":"main","route":"hina",
                                                     "routes":{"hina":{"chapter":"玻璃花房"}}})
                calls = []
                store.ota_is_network_connected = lambda: True
                store.ota_check_updates_async = lambda silent: calls.append(silent)
                store._ota_last_check_ok_ts = 60.
                store._ota_last_check_fail_ts = 0.
                store._ota_last_net_online = True
                store._ota_last_tick_mono = 11.
                os.environ["SHIOMI_SKIP_AUTO_OTA"] = "0"
                assert ota_lifecycle_tick(16., 1859.) is None and not calls
                assert ota_lifecycle_tick(21., 1860.) == "refresh" and calls == [True]
                store._ota_last_check_fail_ts = 1861.
                assert ota_lifecycle_tick(26., 1866.) is None and calls == [True]
                return
            if mode == "matrix":
                import itertools, copy
                # 演出画面另走真机和桌面测试。这里仅去掉转场等待，不跳过播放器的一条指令。
                store._ota_get_transition = lambda name: None
                reader_set_mode(True)
                store.ota_in_episode = True
                initial = _reader_book.encode(db.data)
                count = 0
                resumptions = 0
                for item in cat:
                    eid = item["id"]
                    store.ota_active_ep_id = eid
                    directory, data = _ota_get_cached_episode(eid)
                    old = json.loads(open(os.path.join(os.environ["QA_ORIGINAL"], eid + ".json"), encoding="utf8").read())
                    possibilities = [range(len(s["options"])) for s in old["script"] if s["op"] == "choice"]
                    for answers in itertools.product(*possibilities):
                        count += 1
                        original = old["script"]
                        previous = _ota_vm_create(directory, old, original)
                        ai = 0
                        compare_next = False
                        for n in range(3000):
                            ev = _ota_vm_next_interaction(previous, directory, old, original)
                            if ev[0] == "choice":
                                _ota_vm_complete_choice(answers[ai], previous, old, original)
                                ai += 1
                                compare_next = True
                            elif ev[0] == "say" and compare_next:
                                compare_next = False
                                cp = copy.deepcopy(store.ota_slot_checkpoint)
                                affection = dict(store.affection)
                                translated, note = _reader_content.rebind(cp, data)
                                assert not note, (eid, answers, note)
                                pc = _ota_locate_resume_pc(data["script"], translated)
                                newvm = _ota_vm_create(directory, data, data["script"], start_pc=pc, saved_rec=translated)
                                newev = _ota_vm_next_interaction(newvm, directory, data, data["script"])
                                assert ev == newev, (eid, answers, cp["step_id"], "对白")
                                assert affection == store.affection, (eid, answers, cp["step_id"], "好感")
                                assert newvm["cast"] == previous["cast"], (eid, answers, cp["step_id"], "站位")
                                assert newvm["aff_applied"] == previous["aff_applied"]
                                assert newvm["choice_history"] == previous["choice_history"]
                                assert all("aff@" not in k or k.startswith("choice_aff@") for k in newvm["aff_ids"])
                                resumptions += 1
                            elif ev[0] == "done":
                                assert ai == len(answers)
                                break
                        assert ev[0] == "done", (eid, answers)
                        assert not compare_next
                assert _reader_book.encode(db.data) == initial
                assert count == 138 and resumptions == 274, (count, resumptions)
                result.update(paths=count, resumes=resumptions)
                return
            if mode == "portable":
                from shiomi import portable
                store.main_menu = True
                db.commit(focus="main", routes={"main":{"chapter":"带回的章节", "anchor":"common_ch02",
                           "slot":"1-1","revision":1,"variables":{"affection":{"shiori":3}}}})
                persistent.unlocked_cgs = {"cg_common_opening"}
                payload = portable.dump(db.data, _reading.make_unlocks(persistent))
                db.commit(focus="serial", routes={})
                persistent.clear_rion = True
                persistent.unlocked_cgs = {"extra"}
                persistent.favorite_quotes = [{"who":"测试", "raw":"保留本机摘录"}]
                before = db.data["revision"]
                assert reader_file_ready()
                reader_preview_file(payload[:-3])
                assert _reading.db.data["revision"] == before
                reader_apply_file(portable.load(payload), before)
                assert _reading.db.data["revision"] > before, _reading.db.data["focus"]
                assert reader_home()["action"] == "main"
                row = _reading.db.data["routes"]["main"]
                assert row["anchor"] == "common_ch02" and not reader_main_slot("main", row)
                assert {"cg_common_opening", "extra"} <= persistent.unlocked_cgs
                assert persistent.clear_rion and persistent.favorite_quotes[0]["raw"] == "保留本机摘录"
                return
            if mode == "portable_again":
                assert reader_home()["action"] == "main"
                assert db.data["routes"]["main"]["anchor"] == "common_ch02"
                assert persistent.clear_rion and {"cg_common_opening", "extra"} <= persistent.unlocked_cgs
                return
            if mode == "backup":
                import zipfile
                store.main_menu = True
                db.commit(focus="main", routes={"main":{"chapter":"备份前", "anchor":"common_ch01"}})
                persistent.font_scale = 1.25
                ota_export_saves_backup()
                path = os.path.join(ota_get_public_dir(), "shiomi_saves_backup.zip")
                with zipfile.ZipFile(path) as z:
                    assert "reading-a.json" in z.namelist() and "reading-b.json" in z.namelist()
                assert "同一" in reader_backup_message(), reader_backup_message()
                db.commit(focus="serial")
                check = reader_backup_message()
                assert "备份前" in check and "第 1 集" in check and "\n" in check, check
                persistent.font_scale = 1.4
                persistent.clear_rion = True
                persistent.unlocked_journal_stamps = {"winter"}
                persistent.unlocked_cgs = set(persistent.unlocked_cgs or []) | {"new_cg"}
                persistent.favorite_quotes = [{"who":"测试", "raw":"留下这句"}]
                latest = db.data["revision"]
                ota_import_saves_backup()
                assert reader_home()["action"] == "main", reader_home()
                assert persistent.font_scale == 1.25
                assert _reading.db.data["revision"] > latest, "恢复后序号倒退"
                assert persistent.clear_rion and "winter" in persistent.unlocked_journal_stamps
                assert "new_cg" in persistent.unlocked_cgs
                assert persistent.favorite_quotes[0]["raw"] == "留下这句"
                # 即使进度本身有效，缺少 persistent 的半份备份也不能替换当前数据。
                with zipfile.ZipFile(path, "w") as z:
                    z.writestr("reading-a.json", open(_reading.db.paths[_reading.db.index], "rb").read())
                reading_bytes = [f.read_bytes() for f in _reading.db.paths]
                assert reader_backup_message() is None, "半份备份不能弹出可恢复提示"
                ota_import_saves_backup()
                assert reading_bytes == [f.read_bytes() for f in _reading.db.paths]
                with zipfile.ZipFile(path, "w") as z:
                    z.writestr("reading-a.json", b"broken")
                ota_import_saves_backup()
                assert reader_home()["action"] == "main"
                return
            if mode == "anchors":
                for entry in ["common_ch01", "common_ch10", "route_hina_start", "reader_hina_2", "reader_hina_4", "true_epilogue_start"]:
                    assert renpy.has_label(entry), entry
                store.current_chapter = "第10章"
                store.affection = {"hina":2, "honoka":1, "shiori":4, "rion":3}
                reader_anchor("common_ch10")
                store.active_route = "hina"
                store.current_chapter = "阳菜线 Ch.2"
                reader_anchor("reader_hina_2")
                assert reader_home()["route"] == "hina"
                assert _reading.db.data["routes"]["main"]["anchor"] == "common_ch10"
                reader_finish()
                assert reader_home()["action"] == "ending"
                return
            if mode == "route":
                assert reader_home()["action"] == "ending"
                reader_restore_anchor("main")
                assert store.active_route is None and store.affection["shiori"] == 4
                assert _reading.db.data["routes"]["hina"]["finished"]
                return
            if mode == "install":
                assert reader_home()["action"] == "start"
                for item in cat:
                    detail = ota_validate_episode_runtime(item["id"])
                    assert detail["checked_ops"] > 0, item["id"]
                return
            assert persistent.clear_hina and persistent.font_scale == 1.4
            assert db.data["episodes"]["s2_ep01"]["completed"]
            assert ota_reading_affection(cat, "s2_ep02")["hina"] == 2
            if mode == "migrate":
                assert reader_home()["id"] == "s2_ep02", reader_home()
                store.ota_active_ep_id = "s2_ep02"
                store.ota_in_episode = True
                store.ota_resume_from_checkpoint = False
                _ota_init_active_episode_session()
                for n in range(500):
                    ev = _ota_vm_next_interaction()
                    if ev[0] == "choice":
                        _ota_vm_complete_choice(1)
                        break
                assert ev[0] == "choice"
                ev = _ota_vm_next_interaction()
                cp = store.ota_slot_checkpoint
                assert cp["branch_path"] and cp["option_ids"], cp
                result["branch"] = cp["branch_path"][-1]["sub_step_id"]
                result["answers"] = dict(cp["option_ids"])
                result["aff"] = dict(store.affection)
                return
            if mode == "resume":
                assert reader_home()["id"] == "s2_ep02"
                store.ota_active_ep_id = "s2_ep02"
                store.ota_in_episode = True
                store.ota_resume_from_checkpoint = True
                _ota_init_active_episode_session()
                ev = _ota_vm_next_interaction()
                cp = store.ota_slot_checkpoint
                result["branch"] = cp["branch_path"][-1]["sub_step_id"]
                result["answers"] = dict(cp["option_ids"])
                result["aff"] = dict(store.affection)
                return
            if mode == "replay":
                rev = db.data["revision"]
                master = json.dumps(db.data, sort_keys=True)
                store.ota_in_episode = True
                store.ota_active_ep_id = "s2_ep01"
                reader_set_mode(True)
                _ota_init_active_episode_session()
                for n in range(1200):
                    ev = _ota_vm_next_interaction()
                    if ev[0] == "choice":
                        _ota_vm_complete_choice(0)
                    if ev[0] == "done":
                        break
                assert ev[0] == "done"
                unlock_cg("replay-only")
                assert "replay-only" not in persistent.unlocked_cgs
                assert not config.has_autosave and not config.save_on_mobile_background
                assert json.dumps(db.data, sort_keys=True) == master
                assert reader_home()["id"] == "s2_ep02"
                reader_set_mode(False)
                assert config.has_autosave
                return
            raise AssertionError(mode)
        try:
            run()
            result["ok"] = True
        except Exception:
            result["error"] = traceback.format_exc()
        with open(os.environ["QA_RESULT"], "w", encoding="utf8") as out:
            json.dump(result, out, ensure_ascii=False)
        if result.get("ok") and mode in ("journey_first", "journey_second", "journey_replay"):
            # 严格模拟杀进程。不能依赖正常退出带来的额外存档或持久化刷新。
            os._exit(0)
        return False

    renpy.arguments.register_command("qa_reader", _qa_reader)
'''


class Runtime(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sdk = find_renpy_sdk()
        cls.work = tempfile.TemporaryDirectory(prefix="shiomi_runtime_")
        cls.addClassCleanup(cls.work.cleanup)
        cls.root = Path(cls.work.name)
        cls.proj = cls.root / "project"
        game = cls.proj / "game"
        shutil.copytree(ROOT / "game", game, ignore=shutil.ignore_patterns(
            "saves", "reading_base", "cache", "*.rpyc", "__pycache__", "_hotpatch"))
        stage_base(game / "reading_base")
        (game / "zz_probe.rpy").write_text(PROBE, encoding="utf8")

    def probe(self, mode, case="upgrade"):
        output = self.root / (mode + ".json")
        savedir = self.root / case
        # 桌面引擎另有项目内镜像，不同用例必须连镜像一起隔离。
        proj = self.root / ("proj_" + case)
        if not proj.exists():
            shutil.copytree(self.proj, proj)
        env = dict(os.environ, SDL_AUDIODRIVER="dummy", SDL_VIDEODRIVER="dummy",
                   SHIOMI_SKIP_AUTO_OTA="1", RENPY_RENDERER="sw", RENPY_DISABLE_SOUND="1",
                   QA_ORIGINAL=str(ROOT / "ota" / "source"), JOURNEY_ROOT=str(self.root),
                   RENPY_PATH_TO_SAVES=str(savedir), QA_MODE=mode, QA_RESULT=str(output))
        proc = subprocess.run([self.sdk / "lib/py3-windows-x86_64/python.exe",
                               self.sdk / "renpy.py", proj, "qa_reader"],
                              env=env, capture_output=True, text=True, encoding="utf8", errors="replace", timeout=600 if mode == "matrix" else 90)
        self.assertTrue(output.exists(), (proc.stdout + proc.stderr)[-1250:])
        result = json.loads(output.read_text("utf8"))
        self.assertTrue(result.get("ok"), result.get("error"))
        self.assertTrue(Path(result["path"]).is_relative_to(savedir), result["path"])
        return result

    def test_13_two_episodes_six_cold_starts(self):
        from build_reading_content import encode, digest, make_package, URL
        game = self.root / "proj_journey" / "game"
        shutil.copytree(self.proj / "game", game)
        shutil.copy2(ROOT / "tools/fixtures/reader_journey.rpy", game / "zz_journey.rpy")
        base = game / "reading_base"
        catalog = dict(schema_version=2, revision=1, story_order=[], episodes=[])
        for number, tag in [(1, "first"), (2, "second"), (2, "reorder")]:
            eid = "s2_ep0" + str(number)
            opts = [{"id":"left", "label":"左", "steps":[dict(op="say", id="a", text="甲")], "affection":["hina",1]},
                    {"id":"right", "label":"右", "steps":[dict(op="say", id="b", text="乙")], "affection":["shiori",1]}]
            if tag == "reorder":
                opts.reverse()
                opts[0]["label"] = "原来的第二项"
            episode = dict(id=eid, title="接续验收", season=2, episode=number, version="1.0",
                           script=[dict(op="choice", id="c", options=opts)])
            raw = encode(episode)
            blob = make_package(raw)
            entry = dict(id=eid, title="接续验收", season=2, episode=number, kind="story", version="1.0",
                         sha256=digest(blob), size_bytes=len(blob), script_sha256=digest(raw),
                         url=URL + "episodes/" + eid + "-" + digest(blob)[:20] + ".zip")
            if tag == "reorder":
                catalog["episodes"][-1] = entry
            else:
                catalog["episodes"].append(entry)
                catalog["story_order"].append(eid)
            if number == 1:
                (base / "manifest.json").write_bytes(encode(catalog))
                (base / "episodes" / (eid + ".json")).write_bytes(raw)
            else:
                catalog["revision"] += 1
                (self.root / (tag + ".json")).write_bytes(encode(catalog))
                (self.root / (tag + ".zip")).write_bytes(blob)
        self.probe("journey_first", "journey")
        # 切换程序版本标记，使用同一个持久化目录。
        (base / "build.json").write_bytes(encode({"code_id":"after-update"}))
        for phase in ("upgrade", "second", "reorder", "replay", "reopen"):
            self.probe("journey_" + phase, "journey")

    def test_14_shared_media(self):
        self.probe("resources", "media")
        self.probe("resources_reboot", "media")

    def test_15_prefetch_obeys_preferences(self):
        self.probe("prefetch", "prefetch")

    def test_16_update_channel(self):
        self.probe("channel", "channel")

    def test_12_auto_queue(self):
        self.probe("real_queue", "sync_queue")

    def test_10_failed_settlement(self):
        self.probe("io", "full_disk")
        self.probe("io_reopen", "full_disk")

    def test_11_empty_choice(self):
        self.probe("empty_choice", "branch_without_steps")

    def test_09_content_pin(self):
        self.probe("pin", "pin")

    def test_08_offline_ui(self):
        self.probe("offline_ui", "offline_ui")

    def test_07_legacy_matrix(self):
        stats = self.probe("matrix", "matrix")
        self.assertEqual((stats["paths"], stats["resumes"]), (138, 274))

    def test_06_offline_update(self):
        for mode in ["v2_fetch", "v2_offline", "v2_retired"]:
            self.probe(mode, "v2")

    def test_01_fresh(self):
        self.probe("install", "fresh")

    def test_17_portable_and_cold_open(self):
        self.probe("portable", "portable")
        self.probe("portable_again", "portable")

    def test_05_full_backup(self):
        self.probe("backup", "backup")
        self.probe("reread", "backup")

    def test_04_main_routes(self):
        self.probe("anchors", "main")
        self.probe("route", "main")

    def test_02_unknown_legacy(self):
        root = Path(self.probe("high", "future")["path"])
        before = (root / "persistent").read_bytes()
        self.probe("locked", "future")
        self.assertEqual(before, (root / "persistent").read_bytes())

    def test_03_migrate_resume_and_replay(self):
        root = Path(self.probe("legacy")["path"])
        old = (root / "persistent").read_bytes()
        expected = self.probe("migrate")
        self.assertIn(old, [f.read_bytes() for f in (root / "reading-backups").glob("*/persistent")])
        self.assertEqual(self.probe("resume"), expected)
        self.probe("replay")
        self.assertEqual(self.probe("resume"), expected)


if __name__ == "__main__":
    unittest.main(verbosity=2)
