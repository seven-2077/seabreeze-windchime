# 仅由 --legacy-fixture 注入独立包名的旧测试包。包含一个未完成分支及收藏。
init 990 python:
    def _fixture_seed():
        import os, json, zipfile
        if not renpy.android:
            return
        os.environ["SHIOMI_SKIP_AUTO_OTA"] = "1"
        if getattr(persistent, "shiomi_test_sample", False):
            return
        with renpy.file("qa/first.json") as fp:
            episode = json.loads(fp.read().decode("utf8"))
        eid = episode["id"]
        folder = ota_episode_dir(eid)
        os.makedirs(folder, exist_ok=True)
        with open(os.path.join(folder, "episode.json"), "w", encoding="utf8") as f:
            json.dump(episode, f, ensure_ascii=False)
        choice = next(step for step in episode["script"] if step.get("op") == "choice")
        key = choice["id"]
        opt = choice["options"][1]
        fp = _ota_option_fingerprint(opt)
        persistent.installed_episodes = {eid: {"id": eid, "version": "1.3.0"}}
        persistent.clear_hina = True
        persistent.text_mode = "zh"
        persistent.font_scale = 1.4
        persistent.unlocked_cgs = {"cg_common_opening"}
        persistent.favorite_quotes = [{"zh":"升级验收", "raw":"升级验收", "who":"测试", "ja":""}]
        _ota_save_episode_progress(eid, episode, key, 11, 269, "分支第二句",
            affection_applied={"shiori":1}, applied_affection_ids=["choice_aff@%s:1" % key],
            choice_history={key:1}, choice_fps={key:fp},
            branch_path=[{"choice_key":key, "option_idx":1, "option_fp":fp,
                          "sub_pc":2, "sub_step_id":opt["steps"][2]["id"]}])
        if renpy.loadable("qa/legacy.zip"):
            path = os.path.join(config.savedir, "qa-old.zip")
            with renpy.file("qa/legacy.zip") as inp, open(path, "wb") as out:
                out.write(inp.read())
            names, version = ota_apply_hotpatch_zip(path, {"version":"1.0.6.3"})
            persistent.hotpatch_version = version
            persistent.hotpatch_installed_files = names
            persistent.hotpatch_pending_verify = True
            persistent.hotpatch_boot_attempts = 0
        persistent.shiomi_test_sample = True
        renpy.save_persistent()
        print("SHIOMI_FIXTURE", config.version, eid, key, persistent.hotpatch_version)

    _fixture_seed()

    def _fixture_verify():
        if renpy.android and renpy.get_screen("main_menu"):
            print("SHIOMI_OLD_STATE", persistent.hotpatch_version or "none",
                  "pending" if persistent.hotpatch_pending_verify else "verified",
                  int(persistent.hotpatch_boot_attempts or 0))

    config.always_shown_screens.append("shiomi_fixture_state")

screen shiomi_fixture_state():
    timer 1.6 repeat True action Function(_fixture_verify, _update_screens=False)
