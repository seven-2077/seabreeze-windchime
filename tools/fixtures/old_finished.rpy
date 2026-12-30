# 隔离验收。旧版已正式看完第一集，没有安装第二集，首页应接到新版内置第二集。
init 990 python:
    def _fixture_finished():
        import os, json
        if not renpy.android:
            return
        os.environ["SHIOMI_SKIP_AUTO_OTA"] = "1"
        if getattr(persistent, "shiomi_test_sample", False):
            return
        with renpy.file("qa/first.json") as fp:
            episode = json.loads(fp.read().decode("utf8"))
        eid = episode["id"]
        choice = next(step for step in episode["script"] if step["op"] == "choice")
        key = choice["id"]
        persistent.installed_episodes = {eid: {"id": eid, "version": "1.3.0"}}
        persistent.clear_hina = True
        persistent.unlocked_cgs = {"cg_common_opening"}
        persistent.text_mode = "zh"
        persistent.font_scale = 1.4
        _ota_save_episode_progress(eid, episode, "end", 269, 269, "本集完", completed=True,
            affection_applied={"shiori":1}, applied_affection_ids=["choice_aff@%s:1" % key],
            choice_history={key:1}, choice_fps={key:_ota_option_fingerprint(choice["options"][1])})
        ota_mark_episode_watched(eid)
        persistent.shiomi_test_sample = True
        renpy.save_persistent()
        print("SHIOMI_FIXTURE", config.version, "first_finished", eid)
    _fixture_finished()
