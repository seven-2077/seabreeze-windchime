# 临时验证工程中的两集接续。每个阶段由独立的 Ren'Py 进程运行。
init 995 python:
    def _verify_two_episodes(phase):
        import os, json
        from pathlib import Path
        db = _reading.db
        archive = Path(os.environ["JOURNEY_ROOT"])
        first, second = "s2_ep01", "s2_ep02"

        def enter(eid, preview=False, resume=False):
            reader_set_mode(preview)
            store.ota_active_ep_id = eid
            store.ota_in_episode = True
            store.ota_resume_from_checkpoint = resume
            _ota_init_active_episode_session()
            assert store._ota_vm_active

        def release(version):
            meta = json.loads((archive / (version + ".json")).read_bytes())
            _ota_apply_manifest(meta, "本地接续测试")
            return meta["episodes"][-1]

        def install(version, meta):
            ota_install_local_zip(str(archive / (version + ".zip")), meta)

        if phase == "journey_first":
            assert len(ota_get_catalog()) == 1
            enter(first)
            assert _ota_vm_next_interaction()[0] == "choice"
            _ota_vm_complete_choice(1)
            assert _ota_vm_next_interaction()[2] == "乙"
            assert _ota_vm_next_interaction()[0] == "done"
            assert db.data["episodes"][first]["affection_applied"] == {"shiori":1}
            assert reader_home()["action"] == "waiting"
            return

        assert db.data["episodes"][first]["completed"]
        assert db.data["episodes"][first]["option_ids"] == {"c":"right"}
        if phase == "journey_upgrade":
            ota_state["offline"] = True
            assert reader_home()["action"] == "waiting" and reader_home()["last"]["id"] == first
            assert ota_is_episode_watched(first)
            return
        if phase == "journey_second":
            entry = release("second")
            assert reader_home()["action"] == "download"
            assert reader_home()["id"] == second
            ota_state["offline"] = True
            assert reader_home()["action"] == "offline"
            ota_state["offline"] = False
            install("second", entry)
            assert reader_home()["action"] == "play"
            enter(second)
            assert store.affection["shiori"] == 1
            assert _ota_vm_next_interaction()[0] == "choice"
            _ota_vm_complete_choice(1)
            assert store.affection["shiori"] == 2
            return

        assert reader_home()["id"] == second
        if phase == "journey_reorder":
            entry = release("reorder")
            assert ota_get_catalog()[1]["has_update"]
            install("reorder", entry)
            enter(second, resume=True)
            assert _ota_vm_next_interaction()[2] == "乙"
            assert store.affection["shiori"] == 2
            assert db.data["episodes"][second]["choice_history"]["c"] == 0
            assert db.data["episodes"][second]["option_ids"]["c"] == "right"
            return

        second_save = db.data["episodes"][second]
        assert second_save["option_ids"]["c"] == "right"
        assert second_save["choice_history"]["c"] == 0
        if phase == "journey_replay":
            before = _reader_book.encode(db.data)
            (archive / "before-replay").write_bytes(before)
            slots = set(renpy.list_slots())
            enter(first, preview=True)
            assert not config.save_on_mobile_background and not config.has_autosave
            assert _ota_vm_next_interaction()[0] == "choice"
            _ota_vm_complete_choice(0)
            assert _ota_vm_next_interaction()[2] == "甲"
            save_latest_checkpoint()
            assert _ota_vm_next_interaction()[0] == "done"
            assert not reader_playlist_next(first)
            assert set(renpy.list_slots()) == slots
            assert _reader_book.encode(db.data) == before
            return
        assert phase == "journey_reopen"
        assert _reader_book.encode(db.data) == (archive / "before-replay").read_bytes()
        assert reader_home()["id"] == second
        assert not reader_previewing()
        enter(second, resume=True)
        assert _ota_vm_next_interaction()[2] == "乙"
        assert store.affection["shiori"] == 2 and store.affection["hina"] == 0
        assert _ota_vm_next_interaction()[0] == "done"
        assert reader_home()["action"] == "waiting" and reader_home()["last"]["id"] == second
