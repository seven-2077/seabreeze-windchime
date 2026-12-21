## ============================================================================
## 《汐见风铃与盛夏微光》 — 原生级「连续剧剧场播放器」(OTA Episode Player)
## 完全复用本体 v4 琉璃风铃对话框、无框渐变名签、3 档双语切换、站位/动效/转场、
## 20 背景 / 24 透明立绘 / 13 CG / 20 BGM / 24 SFX，并支持剧集包自带新增音画资产！
## ============================================================================

default ota_active_ep_id = ""
default ota_resume_from_checkpoint = False
default ota_in_episode = False

init python:
    import builtins as _ep_builtins
    import json
    import os
    import time as _ep_time

    def _ota_get_character(who_key):
        if not who_key or who_key in ("narrator", "none", "narration"):
            return narrator
        mapping = {
            "haruma": haruma,
            "hina": hina,
            "shiori": shiori,
            "honoka": honoka,
            "rion": rion,
            "takumi": takumi,
            "kotoha": kotoha,
            "sosuke": sosuke,
            "ramune": ramune,
            "saku": saku,
            "saku_unknown": saku_unknown,
            "nagisa": nagisa,
            "misaki": misaki,
            "classmate_a": classmate_a,
            "classmate_b": classmate_b,
            "c_boy": c_boy,
            "neighbor_girl_a": neighbor_girl_a,
            "neighbor_girl_b": neighbor_girl_b,
            "referee": referee,
        }
        k = str(who_key).strip().lower()
        if k in mapping:
            return mapping[k]
        # 允许新剧集引入临时客串角色（自动继承风铃 CTC）
        return Character(str(who_key), color="#E4F2FF", ctc="ctc_chime_anim", ctc_position="nestled")

    def _ota_get_transition(name):
        if not name:
            return None
        mapping = {
            "dissolve": dissolve,
            "fade": fade,
            "sunlight_fade": sunlight_fade,
            "ocean_dissolve": ocean_dissolve,
            "glass_flash": glass_flash,
            "tram_wipe": tram_wipe,
            "petal_dissolve": petal_dissolve,
            "dream_fade": dream_fade,
            "sunset_fade": sunset_fade,
            "night_fade": night_fade,
            "breeze_wipe": breeze_wipe,
        }
        return mapping.get(str(name).strip().lower(), dissolve)

    def _ota_get_pos_transform(pos_name):
        mapping = {
            "left": pos_left,
            "midleft": pos_midleft,
            "center": pos_center,
            "midright": pos_midright,
            "right": pos_right,
            "sprite_left": sprite_left,
            "sprite_center": sprite_center,
            "sprite_right": sprite_right,
        }
        return mapping.get(str(pos_name or "center").strip().lower(), pos_center)

    def _ota_get_anim_transform(anim_name):
        if not anim_name:
            return None
        mapping = {
            "breathe": sprite_breathe,
            "hop": sprite_hop,
            "shy": sprite_shy,
            "shock": sprite_shock,
            "closer": sprite_closer,
            "step_back": sprite_step_back,
        }
        return mapping.get(str(anim_name).strip().lower())

    def _ota_load_local_image(ep_dir, sub_candidates, scale_to_1080=False, sprite_zoom=None):
        if not ep_dir:
            return None
        for rel in sub_candidates:
            full = os.path.join(ep_dir, rel)
            if os.path.isfile(full):
                with open(full, "rb") as f:
                    raw = f.read()
                disp = renpy.display.im.Data(raw, os.path.basename(full))
                if scale_to_1080:
                    return Transform(disp, xsize=1920, ysize=1080)
                if sprite_zoom is not None:
                    return Transform(disp, zoom=sprite_zoom)
                return disp
        return None

    ## 音频别名与优雅降级映射（优先使用本地/本体真实同名音频；未落盘时映射至最相近内置音效/BGM，杜绝安装回滚）
    _OTA_SFX_GRACEFUL_FALLBACK = {
        "sfx_cat_meow": "sfx_heart_warm",
        "sfx_switch_click": "sfx_ui_click",
        "sfx_window_creak": "sfx_door_chime",
        "sfx_town_ambience": "sfx_ocean_breeze",
        "sfx_school_bell": "sfx_windchime_soft",
        "sfx_school_chime": "sfx_windchime_soft",
        "sfx_rain_soft": "sfx_rain_glass",
        "sfx_door_open_wood": "sfx_door_chime",
        "sfx_floor_creak": "sfx_footsteps_wood",
        "sfx_confetti_pop": "sfx_fireworks",
    }

    _OTA_BGM_GRACEFUL_FALLBACK = {
        "bgm_cafe_afternoon": "bgm_warm_memory",
        "bgm_school_morning": "bgm_morning_tram",
        "bgm_campus_breeze": "bgm_summer_daily",
    }

    def _ota_load_audio_source(ep_dir, kind, ref):
        if not ref:
            return None
        ref_s = str(ref).strip()
        local_candidates = [
            ref_s,
            os.path.join(kind, ref_s),
            os.path.join(kind, f"{ref_s}.ogg"),
            os.path.join(kind, f"{ref_s}.mp3"),
            os.path.join(kind, f"{ref_s}.wav"),
        ]
        for rel in local_candidates:
            full = os.path.join(ep_dir, rel)
            if os.path.isfile(full):
                with open(full, "rb") as f:
                    raw = f.read()
                return AudioData(raw, os.path.basename(full))

        if kind == "voice":
            try:
                _finder = getattr(store, "ota_find_voice_file", None)
                if callable(_finder):
                    _ext_voice = _finder(ref_s)
                    if _ext_voice is not None:
                        return _ext_voice
            except Exception:
                pass

        base_candidates = [
            ref_s,
            f"audio/{kind}/{ref_s}",
            f"audio/{kind}/{ref_s}.ogg",
        ]
        for path in base_candidates:
            if renpy.loadable(path):
                return path

        fb_map = _OTA_SFX_GRACEFUL_FALLBACK if kind == "sfx" else (_OTA_BGM_GRACEFUL_FALLBACK if kind == "bgm" else None)
        if fb_map:
            ref_key = os.path.splitext(os.path.basename(ref_s))[0]
            fb_name = fb_map.get(ref_key)
            if fb_name:
                fb_path = f"audio/{kind}/{fb_name}.ogg"
                if renpy.loadable(fb_path):
                    return fb_path
        return None

    def _ota_load_shared_image(sub_candidates, scale_to_1080=False, sprite_zoom=None):
        """从共享季包 savedir/ota_assets/{pack_id}/ 加载换装/多表情/新角色或共享背景 CG。"""
        finder = getattr(store, "ota_find_shared_asset", None)
        if not callable(finder):
            return None
        full = finder(sub_candidates)
        if not full:
            return None
        try:
            with open(full, "rb") as f:
                raw = f.read()
            disp = renpy.display.im.Data(raw, os.path.basename(full))
            if scale_to_1080:
                return Transform(disp, fit="cover", xsize=1920, ysize=1080, xalign=0.5, yalign=0.5)
            if sprite_zoom is not None:
                return Transform(disp, zoom=sprite_zoom)
            return disp
        except Exception:
            return None

    ## 手机端未下载扩展场景包（pack_campus_scenes_20）时的优雅降级映射，确保 0 黑屏 0 报错
    _OTA_BG_GRACEFUL_FALLBACK = {
        "library_day": "conservatory_day",
        "library_dusk": "conservatory_dusk",
        "library_rain": "conservatory_day",
        "library_night_lamp": "conservatory_night",
        "classroom_dusk": "classroom_day",
        "tram_dusk": "tram_interior",
        "old_stairs_dusk": "corridor_dusk",
        "splash_windchime_dawn": "slope_day",
        "school_gate_morning": "slope_day",
        "school_gate_day": "school_gate_morning",
        "corridor_sea_day": "corridor_dusk",
        "courtyard_fountain": "flower_terrace_day",
        "music_room_dusk": "classroom_day",
        "infirmary_afternoon": "classroom_day",
        "track_field_dusk": "slope_dusk",
        "rooftop_dusk": "rooftop_day",
        "cafe_reading_booth": "cafe_dusk",
        "old_bookstore_day": "conservatory_day",
        "cosmos_path_dusk": "slope_dusk",
        "shrine_autumn_dusk": "slope_dusk",
        "station_platform_dusk": "station_rain",
        "gymnasium_day": "classroom_day",
        "station_mall_day": "shopping_street_day",
        "arcade_gacha_corner": "cafe_dusk",
        "mall_foodcourt_dusk": "cafe_dusk",
        "shopping_street_night": "festival_night",
        "photo_shop_street_day": "shopping_street_day",
        "convenience_store_night": "workshop_night",
        "rooftop_starry_night": "conservatory_night",
    }

    def _ota_resolve_bg(ep_dir, name):
        n = str(name or "").strip()
        clean = n[3:] if n.startswith("bg_") else n
        cands = [
            n,
            os.path.join("bg", n),
            os.path.join("bg", f"{n}.webp"),
            os.path.join("bg", f"bg_{clean}.webp"),
            os.path.join("bg", f"{n}.png"),
            os.path.join("bg", f"bg_{clean}.png"),
        ]
        ## 1) 本集包内优先
        local = _ota_load_local_image(ep_dir, cands, scale_to_1080=True)
        if local is not None:
            return ("local", local)
        ## 2) 共享季包 savedir/ota_assets/{pack_id}/bg/
        shared = _ota_load_shared_image(cands, scale_to_1080=True)
        if shared is not None:
            return ("local", shared)
        ## 3) 本体 game/images/bg/（若实图文件已落盘则直接使用）
        if any(
            renpy.loadable(p)
            for p in (
                f"images/bg/bg_{clean}.webp",
                f"images/bg/bg_{clean}.png",
                f"images/bg/{clean}.webp",
                f"images/bg/{clean}.png",
            )
        ):
            if renpy.has_image(("bg", clean), exact=True):
                return ("image", ("bg", clean))
            if renpy.has_image(("bg", n), exact=True):
                return ("image", ("bg", n))
        ## 4) 未下载场景扩展包时平滑降级到最相近本体场景
        fb_tag = _OTA_BG_GRACEFUL_FALLBACK.get(clean)
        if fb_tag and renpy.has_image(("bg", fb_tag), exact=True):
            return ("image", ("bg", fb_tag))
        if renpy.has_image(("bg", clean), exact=True):
            return ("image", ("bg", clean))
        if renpy.has_image(("bg", n), exact=True):
            return ("image", ("bg", n))
        return ("image", ("bg", "title_seabreeze"))

    def _ota_resolve_cg(ep_dir, name):
        n = str(name or "").strip()
        cands = [
            n,
            os.path.join("cg", n),
            os.path.join("cg", f"{n}.webp"),
            os.path.join("cg", f"cg_{n}.webp"),
            os.path.join("cg", f"{n}.png"),
            os.path.join("cg", f"cg_{n}.png"),
        ]
        local = _ota_load_local_image(ep_dir, cands, scale_to_1080=True)
        if local is not None:
            return ("local", local)
        shared = _ota_load_shared_image(cands, scale_to_1080=True)
        if shared is not None:
            return ("local", shared)
        clean = n[3:] if n.startswith("cg_") else n
        if renpy.has_image(("cg", clean), exact=True):
            return ("image", ("cg", clean))
        if renpy.has_image(("cg", n), exact=True):
            return ("image", ("cg", n))
        return ("image", ("bg", "conservatory_dusk"))

    ## 手机端未下载 32 表情扩展包（pack_expressions_32）时的优雅降级映射，确保 0 报错 0 人物消失
    _OTA_SPRITE_GRACEFUL_FALLBACK = {
        "smile_soft": "smile",
        "happy_wink": "happy",
        "blush_fluster": "blush",
        "blush_pout": "blush",
        "surprised_sparkle": "surprised",
        "sleepy_yawn": "neutral",
        "serious_focus": "neutral",
        "teasing_grin": "happy",
        "smile_closed": "smile",
        "happy_gentle": "happy",
        "blush_whisper": "blush",
        "blush_avert": "blush",
        "surprised_blink": "surprised",
        "sleepy_doze": "neutral",
        "thinking_read": "neutral",
        "deadpan_tease": "neutral",
        "smile_sweet": "smile",
        "happy_beam": "happy",
        "blush_shy": "blush",
        "blush_cover": "blush",
        "surprised_fluster": "surprised",
        "sad_teary": "sad",
        "thinking_note": "neutral",
        "cheer_encourage": "happy",
        "smile_dere": "smile",
        "happy_proud": "happy",
        "blush_tsun": "blush",
        "blush_melting": "blush",
        "surprised_stiff": "surprised",
        "pout_strict": "blush",
        "thinking_focus": "neutral",
        "sleepy_soft": "neutral",
    }

    _OTA_SPRITE_PREFIX_FALLBACK = (
        ("smile", "smile"),
        ("happy", "happy"),
        ("cheer", "happy"),
        ("teasing", "happy"),
        ("blush", "blush"),
        ("pout", "blush"),
        ("surprised", "surprised"),
        ("sad", "sad"),
        ("sleepy", "neutral"),
        ("thinking", "neutral"),
        ("serious", "neutral"),
        ("deadpan", "neutral"),
    )

    _OTA_OPTIONAL_SPRITE_CHARS = frozenset(("saku", "saku_unknown", "nagisa", "misaki", "classmate_a", "classmate_b", "c_boy", "neighbor_girl_a", "neighbor_girl_b", "referee", "takumi", "kotoha", "sosuke", "ramune"))

    _OTA_SIDE_CHAR_DEFAULT_EXPR = {
        "saku": "default_gentle",
        "misaki": "default_warm",
        "nagisa": "default_cool",
        "kotoha": "default_bright",
        "takumi": "default_grin",
        "sosuke": "default_gentle",
        "ramune": "default_cute",
    }

    _OTA_SIDE_CHAR_EXPR_ALIAS = {
        ("nagisa", "off_glasses_reading"): "off_glasses_fluster",
    }

    def _ota_resolve_builtin_sprite(who, expr):
        """优先返回已注册图像名；若本体 game/images/sprites/ 已有实图但未显式注册，直接按相对路径加载。"""
        for p in (f"images/sprites/{who}_{expr}.webp", f"images/sprites/{who}_{expr}.png"):
            if renpy.loadable(p):
                if renpy.has_image((who, expr), exact=True):
                    return ("image", (who, expr))
                return ("local", Transform(p, zoom=0.68))
        return None

    def _ota_resolve_sprite(ep_dir, who, expr):
        w = str(who or "").strip().lower()
        e = str(expr or "neutral").strip().lower()
        if not w:
            return None
        alias_e = _OTA_SIDE_CHAR_EXPR_ALIAS.get((w, e))
        default_side_e = _OTA_SIDE_CHAR_DEFAULT_EXPR.get(w)
        cands = [
            os.path.join("sprites", f"{w}_{e}.webp"),
            os.path.join("sprites", f"{w}_{e}.png"),
            f"{w}_{e}.webp",
            f"{w}_{e}.png",
        ]
        if alias_e and alias_e != e:
            cands.extend([
                os.path.join("sprites", f"{w}_{alias_e}.webp"),
                os.path.join("sprites", f"{w}_{alias_e}.png"),
                f"{w}_{alias_e}.webp",
                f"{w}_{alias_e}.png",
            ])
        if default_side_e and default_side_e not in (e, alias_e):
            cands.extend([
                os.path.join("sprites", f"{w}_{default_side_e}.webp"),
                os.path.join("sprites", f"{w}_{default_side_e}.png"),
                f"{w}_{default_side_e}.webp",
                f"{w}_{default_side_e}.png",
            ])
        ## 1) 本集包内优先
        local = _ota_load_local_image(ep_dir, cands, sprite_zoom=0.68)
        if local is not None:
            return ("local", local)
        ## 2) 共享季包 savedir/ota_assets/{pack_id}/sprites/
        shared = _ota_load_shared_image(cands, sprite_zoom=0.68)
        if shared is not None:
            return ("local", shared)
        ## 3) 本体 game/images/sprites/（含配角内置实图与别名）
        for try_e in (e, alias_e):
            if try_e:
                hit = _ota_resolve_builtin_sprite(w, try_e)
                if hit is not None:
                    return hit
        ## 4) 未下载扩展包时按精确名/前缀优雅降级至本体基础表情
        fb_expr = _OTA_SPRITE_GRACEFUL_FALLBACK.get(e)
        if not fb_expr:
            for prefix, base_expr in _OTA_SPRITE_PREFIX_FALLBACK:
                if e.startswith(prefix):
                    fb_expr = base_expr
                    break
        if fb_expr:
            hit = _ota_resolve_builtin_sprite(w, fb_expr)
            if hit is not None:
                return hit
            if renpy.has_image((w, fb_expr), exact=True):
                return ("image", (w, fb_expr))
        if renpy.has_image((w, e), exact=True):
            return ("image", (w, e))
        if default_side_e:
            hit = _ota_resolve_builtin_sprite(w, default_side_e)
            if hit is not None:
                return hit
            if renpy.has_image((w, default_side_e), exact=True):
                return ("image", (w, default_side_e))
        hit = _ota_resolve_builtin_sprite(w, "neutral")
        if hit is not None:
            return hit
        if renpy.has_image((w, "neutral"), exact=True):
            return ("image", (w, "neutral"))
        return None

    def ota_load_episode_data(ep_id):
        ep_dir = ota_episode_dir(ep_id)
        ep_json = os.path.join(ep_dir, "episode.json")
        if not os.path.isfile(ep_json):
            return None, None
        with open(ep_json, "r", encoding="utf-8") as f:
            data = json.load(f)
        return ep_dir, data

    def ota_validate_episode_runtime(ep_id):
        """校验已安装剧集的所有指令与资产引用，确保运行时 0 异常（供真机冒烟自检调用）。"""
        ep_dir, data = ota_load_episode_data(ep_id)
        if not data or not isinstance(data.get("script"), _ep_builtins.list):
            raise ValueError(f"剧集 {ep_id} 数据缺失或 script 无效")

        labels = set()
        for step in data["script"]:
            if isinstance(step, _ep_builtins.dict) and step.get("op") == "label":
                labels.add(step.get("name"))

        checked_ops = 0

        def _check_steps(steps):
            nonlocal checked_ops
            for step in steps:
                op = step.get("op")
                checked_ops += 1
                if op == "bg":
                    _ota_resolve_bg(ep_dir, step.get("name"))
                elif op == "cg":
                    _ota_resolve_cg(ep_dir, step.get("name"))
                elif op == "show":
                    who_k = str(step.get("who") or "").strip().lower()
                    sp = _ota_resolve_sprite(ep_dir, who_k, step.get("expr"))
                    if sp is None and who_k not in _OTA_OPTIONAL_SPRITE_CHARS:
                        raise ValueError(f"立绘未解析：{step.get('who')} {step.get('expr')}")
                elif op == "bgm":
                    nm = step.get("name")
                    if nm and nm != "stop":
                        if _ota_load_audio_source(ep_dir, "bgm", nm) is None:
                            raise ValueError(f"BGM 未找到：{nm}")
                elif op == "sfx":
                    nm = step.get("name")
                    if nm and _ota_load_audio_source(ep_dir, "sfx", nm) is None:
                        raise ValueError(f"SFX 未找到：{nm}")
                elif op == "say":
                    _ota_get_character(step.get("who"))
                elif op == "choice":
                    for opt in step.get("options") or []:
                        if opt.get("goto") and opt.get("goto") not in labels:
                            raise ValueError(f"选项跳转目标未定义：{opt.get('goto')}")
                        if opt.get("steps"):
                            _check_steps(opt["steps"])
                elif op == "goto":
                    if step.get("target") not in labels:
                        raise ValueError(f"goto 目标未定义：{step.get('target')}")

        _check_steps(data["script"])
        return {
            "id": ep_id,
            "title": data.get("title", ep_id),
            "checked_ops": checked_ops,
        }

    def _ota_apply_particles(mode):
        if not persistent.fx_particles:
            return
        m = str(mode or "").strip().lower()
        if m in ("bokeh", "both"):
            renpy.show("shinkai_bokeh_field")
        if m in ("petals", "both"):
            renpy.show("summer_petals_drift")
        if m == "dust":
            renpy.show("glass_shimmer_dust")

    def _ota_save_episode_progress(
        ep_id,
        ep_data,
        step_id,
        scene_idx,
        scene_total,
        preview_text="",
        completed=False,
        affection_applied=None,
        applied_affection_ids=None,
        choice_history=None,
        branch_path=None,
        flush_disk=True,
    ):
        """将 OTA 剧集进度、已选分支路径、子步骤断点与累计好感快照写入 persistent.ota_progress。"""
        try:
            prog = dict(persistent.ota_progress or {})
            _, zh = split_bilingual(preview_text)
            preview_short = str(zh or preview_text or "").strip()
            if len(preview_short) > 28:
                preview_short = preview_short[:28] + "…"
            rec = {
                "id": ep_id,
                "title": ep_data.get("title", ep_id),
                "step_id": str(step_id or ""),
                "idx": max(1, int(scene_idx)),
                "total": max(1, int(scene_total)),
                "preview": preview_short,
                "completed": bool(completed),
                "affection_applied": dict(affection_applied or {}),
                "applied_affection_ids": list(applied_affection_ids or []),
                "choice_history": dict(choice_history or {}),
                "branch_path": [dict(frame) for frame in (branch_path or []) if isinstance(frame, _ep_builtins.dict)],
                "updated_at": _ep_time.strftime("%Y-%m-%d %H:%M"),
                "ts": _ep_time.time(),
            }
            prog[ep_id] = rec
            persistent.ota_progress = prog
            persistent.ota_latest_checkpoint = None if completed else dict(rec)
            if flush_disk:
                renpy.save_persistent()
        except Exception:
            pass

    def _ota_locate_sub_pc(sub_steps, frame):
        """按子步骤 ID 或 sub_pc 定位分支内部续播位置。"""
        if not isinstance(frame, _ep_builtins.dict) or not isinstance(sub_steps, _ep_builtins.list):
            return 0
        sub_id = str(frame.get("sub_step_id") or "").strip()
        if sub_id:
            for idx, st in enumerate(sub_steps):
                if isinstance(st, _ep_builtins.dict) and str(st.get("id") or "").strip() == sub_id:
                    return idx
        try:
            sub_pc = int(frame.get("sub_pc", 0) or 0)
        except Exception:
            sub_pc = 0
        return max(0, min(sub_pc, len(sub_steps)))

    def _ota_collect_executed_prefix(steps, target_pc, choice_history=None, branch_path=None):
        """按真实走过的顶层与分支路径（含嵌套分支前缀）展开已执行步骤，供画面/历史/好感恢复统一复用。"""
        c_hist = choice_history if isinstance(choice_history, _ep_builtins.dict) else {}
        out = []

        def _expand_list(step_list, limit_pc, prefix_key=""):
            for idx in range(0, min(limit_pc, len(step_list))):
                st = step_list[idx]
                if not isinstance(st, _ep_builtins.dict):
                    continue
                out.append(st)
                if str(st.get("op") or "").strip().lower() == "choice":
                    sid = str(st.get("id") or "").strip()
                    ckey = sid or f"{prefix_key}choice@{idx}"
                    if ckey in c_hist:
                        opts = st.get("options") or []
                        try:
                            oidx = int(c_hist[ckey])
                        except Exception:
                            oidx = -1
                        if 0 <= oidx < len(opts):
                            sub_steps = opts[oidx].get("steps") or []
                            if sub_steps:
                                _expand_list(sub_steps, len(sub_steps), prefix_key=f"{ckey}:{oidx}/")

        _expand_list(steps, target_pc)

        # 若当前断点停在某个 choice 分支内部，继续展开该分支已执行到断点前的子步骤
        b_path = list(branch_path or []) if isinstance(branch_path, _ep_builtins.list) else []
        if b_path and 0 <= target_pc < len(steps):
            cur_step = steps[target_pc]
            cur_list = steps
            cur_idx = target_pc
            prefix_key = ""
            for depth, frame in enumerate(b_path):
                if not isinstance(frame, _ep_builtins.dict):
                    break
                if not isinstance(cur_step, _ep_builtins.dict) or str(cur_step.get("op") or "").strip().lower() != "choice":
                    break
                opts = cur_step.get("options") or []
                try:
                    oidx = int(frame.get("option_idx", -1))
                except Exception:
                    oidx = -1
                if not (0 <= oidx < len(opts)):
                    break
                sub_steps = opts[oidx].get("steps") or []
                sub_pc = _ota_locate_sub_pc(sub_steps, frame)
                ckey = str(frame.get("choice_key") or cur_step.get("id") or f"{prefix_key}choice@{cur_idx}")
                next_prefix = f"{ckey}:{oidx}/"
                _expand_list(sub_steps, sub_pc, prefix_key=next_prefix)
                if depth + 1 < len(b_path) and 0 <= sub_pc < len(sub_steps):
                    cur_list = sub_steps
                    cur_idx = sub_pc
                    cur_step = sub_steps[sub_pc]
                    prefix_key = next_prefix
                else:
                    break
        return out

    def _ota_locate_resume_pc(steps, saved_rec):
        """按稳定 step_id 精确定位续播位置，兼容无 id 的旧剧集按台词序号定位。"""
        if not isinstance(saved_rec, _ep_builtins.dict):
            return 0
        target_id = str(saved_rec.get("step_id") or "").strip()
        if target_id:
            for idx, st in enumerate(steps):
                if isinstance(st, _ep_builtins.dict) and str(st.get("id") or "").strip() == target_id:
                    return idx
        target_idx = int(saved_rec.get("idx", 0) or 0)
        if target_idx > 0:
            seen = 0
            for idx, st in enumerate(steps):
                if isinstance(st, _ep_builtins.dict) and str(st.get("op") or "").strip().lower() in ("say", "choice"):
                    seen += 1
                    if seen >= target_idx:
                        return idx
        return 0

    def _ota_restore_visual_state_until(ep_dir, steps, target_pc, choice_history=None, branch_path=None):
        """续播追更剧集断点时，静默重放已走顶层与分支中的状态类指令（bg/cg/show/hide/bgm/meta）。"""
        last_meta = None
        last_bg = None
        last_cg = None
        last_bgm = None
        active_sprites = {}

        executed = _ota_collect_executed_prefix(steps, target_pc, choice_history=choice_history, branch_path=branch_path)
        for st in executed:
            if not isinstance(st, _ep_builtins.dict):
                continue
            op = str(st.get("op") or "").strip().lower()
            if op == "meta":
                last_meta = st
            elif op == "bg":
                last_bg = st
                last_cg = None
                active_sprites.clear()
            elif op == "cg":
                last_cg = st
                last_bg = None
                active_sprites.clear()
            elif op == "show":
                who = str(st.get("who") or "").strip().lower()
                if who:
                    active_sprites[who] = st
            elif op == "hide":
                who = str(st.get("who") or "").strip().lower()
                active_sprites.pop(who, None)
            elif op == "bgm":
                last_bgm = st

        if last_meta:
            store.current_date_num = str(last_meta.get("date", "09.02"))
            store.current_location = str(last_meta.get("location", "汐见书阁"))
            w_zh = str(last_meta.get("weather", "晴"))
            store.current_weather = w_zh
            store.current_date = _WEATHER_MAP.get(w_zh, f"{w_zh} · 汐见海风")
            store.show_hud_ribbon = True
        if last_cg:
            kind, target = _ota_resolve_cg(ep_dir, last_cg.get("name"))
            renpy.scene()
            renpy.show("ota_cg", what=target) if kind == "local" else renpy.show(target)
            _ota_apply_particles(last_cg.get("particles"))
        elif last_bg:
            kind, target = _ota_resolve_bg(ep_dir, last_bg.get("name"))
            renpy.scene()
            renpy.show("ota_bg", what=target) if kind == "local" else renpy.show(target)
            _ota_apply_particles(last_bg.get("particles"))
        for who, st in active_sprites.items():
            resolved = _ota_resolve_sprite(ep_dir, who, st.get("expr", "neutral"))
            if resolved is not None:
                kind, target = resolved
                at_list = [_ota_get_pos_transform(st.get("pos", "center"))]
                if kind == "local":
                    renpy.show(who, what=target, at_list=at_list)
                else:
                    renpy.show(target, at_list=at_list)
        if last_bgm:
            name = str(last_bgm.get("name") or "").strip()
            if name and name != "stop":
                src = _ota_load_audio_source(ep_dir, "bgm", name)
                if src is not None:
                    renpy.music.play(src, channel="music", fadein=0.6, loop=True)

    def _ota_restore_affection_until(steps, target_pc, saved_rec, aff_state):
        """续播跳过前置步骤时，按快照还原已累计好感并补齐未记录的前置 affection 步骤，绝不漏算也不重复累加。"""
        saved_applied = {}
        saved_ids = []
        if isinstance(saved_rec, _ep_builtins.dict):
            if isinstance(saved_rec.get("affection_applied"), _ep_builtins.dict):
                for k, v in saved_rec["affection_applied"].items():
                    try:
                        saved_applied[str(k)] = int(v)
                    except Exception:
                        pass
            if isinstance(saved_rec.get("applied_affection_ids"), _ep_builtins.list):
                saved_ids = [str(x) for x in saved_rec["applied_affection_ids"] if x]

        # 1. 静默恢复快照中已累计的好感增量（含前置分支选择获得的好感）
        for hid, delta in saved_applied.items():
            if hid in store.affection:
                store.affection[hid] += delta
            aff_state["applied"][hid] = aff_state["applied"].get(hid, 0) + delta
        for aid in saved_ids:
            if aid not in aff_state["ids"]:
                aff_state["ids"].append(aid)

        # 2. 扫描 0..target_pc-1 中尚未记入 applied_affection_ids 的主线 affection 步骤并静默补齐
        for i in range(0, min(target_pc, len(steps))):
            st = steps[i]
            if not isinstance(st, _ep_builtins.dict):
                continue
            if str(st.get("op") or "").strip().lower() != "affection":
                continue
            aff_key = str(st.get("id") or f"aff@{i}")
            if aff_key in aff_state["ids"]:
                continue
            hid = str(st.get("who") or "shiori").strip().lower()
            try:
                delta = int(st.get("delta", 1))
            except Exception:
                delta = 1
            if hid in store.affection:
                store.affection[hid] += delta
            aff_state["applied"][hid] = aff_state["applied"].get(hid, 0) + delta
            aff_state["ids"].append(aff_key)

    def _ota_restore_history_until(steps, target_pc, choice_history=None, branch_path=None, force_replace=False):
        """续播追更剧集断点时，回填已走顶层与分支对白至 _history_list，确保阅读历史与退出前一致。"""
        if not getattr(store, "_history", True):
            return
        if not isinstance(getattr(store, "_history_list", None), _ep_builtins.list):
            store._history_list = []
        if force_replace:
            store._history_list = []
        elif len(store._history_list) > 0:
            return
        max_items = int(getattr(config, "history_length", 250) or 250)
        executed = _ota_collect_executed_prefix(steps, target_pc, choice_history=choice_history, branch_path=branch_path)
        say_steps = [
            st for st in executed
            if isinstance(st, _ep_builtins.dict)
            and str(st.get("op") or "").strip().lower() == "say"
            and str(st.get("text") or "").strip()
        ]
        if max_items > 0 and len(say_steps) > max_items:
            say_steps = say_steps[-max_items:]
        for st in say_steps:
            char_obj = _ota_get_character(st.get("who"))
            text = str(st.get("text") or "")
            if hasattr(char_obj, "add_history"):
                char_obj.add_history("adv", getattr(char_obj, "name", None), text)

    def _ota_execute_step_list(
        ep_dir,
        ep_data,
        steps,
        label_index=None,
        start_pc=0,
        track_root=True,
        saved_rec=None,
        aff_state=None,
        choice_history=None,
        branch_ctx=None,
        resume_branch_path=None,
    ):
        """在 Ren'Py 游戏上下文中逐条执行 episode.json 指令，完整跟踪顶层与分支内断点、选项路径与好感快照。"""
        ep_id = ep_data.get("id") or store.ota_active_ep_id
        total_says = max(1, sum(1 for s in steps if isinstance(s, _ep_builtins.dict) and str(s.get("op") or "").strip().lower() in ("say", "choice")))
        say_counter = 0
        pc = max(0, min(int(start_pc or 0), len(steps)))
        if aff_state is None:
            aff_state = {"applied": {}, "ids": []}
        if choice_history is None:
            if isinstance(saved_rec, _ep_builtins.dict) and isinstance(saved_rec.get("choice_history"), _ep_builtins.dict):
                choice_history = dict(saved_rec["choice_history"])
            else:
                choice_history = {}
        active_resume_branch = list(resume_branch_path or [])
        if track_root:
            store._history = True
            if isinstance(saved_rec, _ep_builtins.dict) and isinstance(saved_rec.get("branch_path"), _ep_builtins.list) and not active_resume_branch:
                active_resume_branch = [dict(f) for f in saved_rec["branch_path"] if isinstance(f, _ep_builtins.dict)]
        if track_root and (pc > 0 or active_resume_branch):
            say_counter = sum(1 for s in steps[:pc] if isinstance(s, _ep_builtins.dict) and str(s.get("op") or "").strip().lower() in ("say", "choice"))
            _ota_restore_visual_state_until(ep_dir, steps, pc, choice_history=choice_history, branch_path=active_resume_branch)
            _ota_restore_affection_until(steps, pc, saved_rec, aff_state)
            _ota_restore_history_until(steps, pc, choice_history=choice_history, branch_path=active_resume_branch, force_replace=True)
        endcard_info = None
        last_step_id = ""
        prefix_key = branch_ctx.get("prefix_key", "") if isinstance(branch_ctx, _ep_builtins.dict) else ""

        def _save_current_checkpoint(cur_step_id, cur_sub_pc, preview_text="", flush_disk=True):
            if track_root:
                _ota_save_episode_progress(
                    ep_id, ep_data, cur_step_id, max(1, say_counter), total_says, preview_text,
                    completed=False,
                    affection_applied=aff_state["applied"],
                    applied_affection_ids=aff_state["ids"],
                    choice_history=choice_history,
                    branch_path=[],
                    flush_disk=flush_disk,
                )
            elif isinstance(branch_ctx, _ep_builtins.dict):
                cur_frame = {
                    "choice_key": branch_ctx["choice_key"],
                    "option_idx": branch_ctx["option_idx"],
                    "sub_pc": int(cur_sub_pc),
                    "sub_step_id": str(cur_step_id or ""),
                }
                b_path = list(branch_ctx.get("parent_frames") or []) + [cur_frame]
                _ota_save_episode_progress(
                    ep_id, ep_data, branch_ctx["root_step_id"], branch_ctx["root_say_counter"], branch_ctx["root_total_says"], preview_text,
                    completed=False,
                    affection_applied=aff_state["applied"],
                    applied_affection_ids=aff_state["ids"],
                    choice_history=choice_history,
                    branch_path=b_path,
                    flush_disk=flush_disk,
                )

        while pc < len(steps):
            cur_idx = pc
            step = steps[pc]
            pc += 1
            if not isinstance(step, _ep_builtins.dict):
                continue
            op = str(step.get("op") or "").strip().lower()
            step_id = str(step.get("id") or "").strip()
            if step_id:
                last_step_id = step_id

            if op == "meta":
                store.current_date_num = str(step.get("date", "09.02"))
                store.current_location = str(step.get("location", "汐见书阁"))
                w_zh = str(step.get("weather", "晴"))
                store.current_weather = w_zh
                store.current_date = _WEATHER_MAP.get(w_zh, f"{w_zh} · 汐见海风")
                store.show_hud_ribbon = True

            elif op == "bg":
                kind, target = _ota_resolve_bg(ep_dir, step.get("name"))
                renpy.scene()
                if kind == "local":
                    renpy.show("ota_bg", what=target)
                else:
                    renpy.show(target)
                _ota_apply_particles(step.get("particles"))
                trans = _ota_get_transition(step.get("transition"))
                if trans is not None:
                    renpy.with_statement(trans)

            elif op == "cg":
                kind, target = _ota_resolve_cg(ep_dir, step.get("name"))
                renpy.scene()
                if kind == "local":
                    renpy.show("ota_cg", what=target)
                else:
                    renpy.show(target)
                if step.get("unlock"):
                    unlock_cg(step.get("unlock"))
                _ota_apply_particles(step.get("particles"))
                trans = _ota_get_transition(step.get("transition"))
                if trans is not None:
                    renpy.with_statement(trans)

            elif op == "show":
                who = str(step.get("who") or "").strip().lower()
                expr = str(step.get("expr") or "neutral").strip().lower()
                resolved = _ota_resolve_sprite(ep_dir, who, expr)
                if resolved is not None:
                    kind, target = resolved
                    at_list = [_ota_get_pos_transform(step.get("pos", "center"))]
                    anim_tf = _ota_get_anim_transform(step.get("anim"))
                    if anim_tf is not None:
                        at_list.append(anim_tf)
                    if kind == "local":
                        renpy.show(who, what=target, at_list=at_list)
                    else:
                        renpy.show(target, at_list=at_list)
                    trans = _ota_get_transition(step.get("transition", "dissolve"))
                    if trans is not None:
                        renpy.with_statement(trans)

            elif op == "hide":
                who = str(step.get("who") or "").strip().lower()
                if who:
                    renpy.hide(who)
                    trans = _ota_get_transition(step.get("transition", "dissolve"))
                    if trans is not None:
                        renpy.with_statement(trans)

            elif op == "bgm":
                name = str(step.get("name") or "").strip()
                fadein = float(step.get("fadein", 1.0))
                fadeout = float(step.get("fadeout", 0.8))
                if not name or name == "stop":
                    renpy.music.stop(channel="music", fadeout=fadeout)
                else:
                    src = _ota_load_audio_source(ep_dir, "bgm", name)
                    if src is not None:
                        renpy.music.play(src, channel="music", fadein=fadein, fadeout=fadeout, loop=True)

            elif op == "sfx":
                name = str(step.get("name") or "").strip()
                src = _ota_load_audio_source(ep_dir, "sfx", name)
                if src is not None:
                    renpy.sound.play(src)

            elif op == "voice":
                vfile = step.get("file")
                src = _ota_load_audio_source(ep_dir, "voice", vfile)
                if src is not None:
                    if isinstance(src, str):
                        store.voice(src)
                    else:
                        renpy.music.play(src, channel="voice", loop=False)

            elif op == "say":
                if step.get("voice"):
                    vsrc = _ota_load_audio_source(ep_dir, "voice", step.get("voice"))
                    if vsrc is not None:
                        if isinstance(vsrc, str):
                            store.voice(vsrc)
                        else:
                            renpy.music.play(vsrc, channel="voice", loop=False)
                char_obj = _ota_get_character(step.get("who"))
                text = str(step.get("text") or "")
                say_counter += 1
                # 每句实时落盘稳定断点，确保手机锁屏/切后台/系统杀后台后 0 丢步
                _save_current_checkpoint(
                    step_id,
                    cur_idx,
                    text,
                    flush_disk=True,
                )
                renpy.say(char_obj, text)

            elif op == "affection":
                aff_key = str(step_id or f"{prefix_key}aff@{cur_idx}")
                if aff_key not in aff_state["ids"]:
                    _awho = str(step.get("who", "shiori")).strip().lower()
                    _adelta = int(step.get("delta", 1))
                    add_affection(
                        _awho,
                        _adelta,
                        title=step.get("title"),
                        subtitle=step.get("subtitle") or step.get("desc"),
                    )
                    aff_state["applied"][_awho] = aff_state["applied"].get(_awho, 0) + _adelta
                    aff_state["ids"].append(aff_key)
                    _save_current_checkpoint(last_step_id or step_id, cur_idx, "", flush_disk=True)

            elif op == "choice":
                opts = step.get("options") or []
                if opts:
                    say_counter += 1
                    choice_key = str(step_id or f"{prefix_key}choice@{cur_idx}")
                    resuming_here = False
                    resume_sub_pc = 0
                    next_resume_tail = []

                    if active_resume_branch:
                        head = active_resume_branch[0]
                        head_ckey = str(head.get("choice_key") or "")
                        if not head_ckey or head_ckey == choice_key:
                            try:
                                picked_idx = int(head.get("option_idx", 0))
                            except Exception:
                                picked_idx = 0
                            if 0 <= picked_idx < len(opts):
                                resuming_here = True
                                chosen = opts[picked_idx]
                                resume_sub_pc = _ota_locate_sub_pc(chosen.get("steps") or [], head)
                                next_resume_tail = active_resume_branch[1:]
                            active_resume_branch = []

                    if not resuming_here:
                        # 每个 choice 步骤前强制落盘稳定 step_id 与好感快照
                        _save_current_checkpoint(step_id, cur_idx, "剧情分支选择", flush_disk=True)
                        menu_items = [(str(o.get("label", "继续")), idx) for idx, o in enumerate(opts)]
                        picked_idx = renpy.display_menu(menu_items)
                        chosen = opts[picked_idx] if 0 <= picked_idx < len(opts) else opts[0]
                        choice_history[choice_key] = picked_idx

                        aff = chosen.get("affection")
                        c_aff_key = f"choice_aff@{choice_key}:{picked_idx}"
                        if aff and c_aff_key not in aff_state["ids"]:
                            if isinstance(aff, _ep_builtins.list) and len(aff) >= 2:
                                _cwho = str(aff[0]).strip().lower()
                                _cdelta = int(aff[1])
                                add_affection(
                                    _cwho,
                                    _cdelta,
                                    title=(aff[2] if len(aff) > 2 else None),
                                    subtitle=(aff[3] if len(aff) > 3 else None),
                                )
                                aff_state["applied"][_cwho] = aff_state["applied"].get(_cwho, 0) + _cdelta
                                aff_state["ids"].append(c_aff_key)
                            elif isinstance(aff, _ep_builtins.dict):
                                _cwho = str(aff.get("who", "shiori")).strip().lower()
                                _cdelta = int(aff.get("delta", 1))
                                add_affection(
                                    _cwho,
                                    _cdelta,
                                    title=aff.get("title"),
                                    subtitle=aff.get("subtitle"),
                                )
                                aff_state["applied"][_cwho] = aff_state["applied"].get(_cwho, 0) + _cdelta
                                aff_state["ids"].append(c_aff_key)

                    if chosen.get("steps"):
                        parent_frames = []
                        root_sid = step_id or choice_key
                        root_sc = max(1, say_counter)
                        root_tot = total_says
                        if isinstance(branch_ctx, _ep_builtins.dict):
                            parent_frames = list(branch_ctx.get("parent_frames") or []) + [{
                                "choice_key": branch_ctx["choice_key"],
                                "option_idx": branch_ctx["option_idx"],
                                "sub_pc": cur_idx,
                                "sub_step_id": step_id,
                            }]
                            root_sid = branch_ctx["root_step_id"]
                            root_sc = branch_ctx["root_say_counter"]
                            root_tot = branch_ctx["root_total_says"]

                        child_ctx = {
                            "choice_key": choice_key,
                            "option_idx": picked_idx,
                            "parent_frames": parent_frames,
                            "root_step_id": root_sid,
                            "root_say_counter": root_sc,
                            "root_total_says": root_tot,
                            "prefix_key": f"{choice_key}:{picked_idx}/",
                        }
                        # 选完选项进入分支前立即持久化 choice_history + 已结算好感 + 子分支起点
                        if not resuming_here:
                            _ota_save_episode_progress(
                                ep_id, ep_data, root_sid, root_sc, root_tot,
                                str(chosen.get("label") or "剧情分支"),
                                completed=False,
                                affection_applied=aff_state["applied"],
                                applied_affection_ids=aff_state["ids"],
                                choice_history=choice_history,
                                branch_path=parent_frames + [{
                                    "choice_key": choice_key,
                                    "option_idx": picked_idx,
                                    "sub_pc": 0,
                                    "sub_step_id": str((chosen["steps"][0].get("id") if isinstance(chosen["steps"][0], _ep_builtins.dict) else "") or ""),
                                }],
                                flush_disk=True,
                            )
                        sub_end = _ota_execute_step_list(
                            ep_dir, ep_data, chosen["steps"],
                            label_index=label_index,
                            start_pc=resume_sub_pc,
                            track_root=False,
                            aff_state=aff_state,
                            choice_history=choice_history,
                            branch_ctx=child_ctx,
                            resume_branch_path=next_resume_tail,
                        )
                        if sub_end is not None:
                            endcard_info = sub_end
                            break
                    if chosen.get("goto") and label_index and chosen["goto"] in label_index:
                        pc = label_index[chosen["goto"]]

            elif op == "pause":
                renpy.pause(float(step.get("sec", 0.5)), hard=False)

            elif op == "label":
                continue

            elif op == "goto":
                target = step.get("target")
                if target and label_index and target in label_index:
                    pc = label_index[target]

            elif op == "ending":
                ota_mark_episode_watched(ep_id)
                _ota_save_episode_progress(
                    ep_id, ep_data, "ending", total_says, total_says, "本集完",
                    completed=True,
                    affection_applied=aff_state["applied"],
                    applied_affection_ids=aff_state["ids"],
                    choice_history=choice_history,
                    branch_path=[],
                )
                endcard_info = {
                    "ep_id": ep_id,
                    "code": ota_format_episode_badge(ep_data),
                    "title": step.get("title") or ep_data.get("title", "本集完"),
                    "subtitle": step.get("subtitle", ""),
                    "teaser": step.get("teaser", ""),
                }
                break

        return endcard_info

## ---------------------------------------------------------------------------
## 追更剧场专用片尾卡片界面（100% 纯中文 + 手机大字）
## ---------------------------------------------------------------------------
screen ota_episode_endcard(info):
    modal True
    zorder 180

    $ _ec_code = info.get("code", "第二季 · 特别篇")
    $ _ec_title = info.get("title", "本集完")
    $ _ec_sub = info.get("subtitle", "")
    $ _ec_teaser = info.get("teaser", "")

    add Solid("#091426D8")
    if persistent.fx_particles:
        add "shinkai_bokeh_field"

    frame:
        xalign 0.5
        yalign 0.5
        xsize 1120
        background Frame("gui/frame.png", 46, 46, 46, 46)
        padding (68, 56, 68, 52)

        vbox:
            xalign 0.5
            spacing 22

            text "[_ec_code]  ·  本集完" font gui.bold_text_font size 28 color "#9BD4FF" kerning 3 xalign 0.5
            text "[_ec_title]" font gui.title_text_font size 46 color "#FCEABC" xalign 0.5 outlines [(2, "#0B162CD8", 0, 2)]

            if _ec_sub:
                text "[_ec_sub]" font gui.bold_text_font size 30 color "#FFF8EE" xalign 0.5

            if _ec_teaser:
                frame:
                    background Solid("#0D1C36C8")
                    xsize 960
                    padding (32, 24, 32, 24)
                    xalign 0.5
                    text "[_ec_teaser]" font gui.text_font size 26 color "#D6EAFF" line_spacing 8

            null height 10

            $ _next_ep = ota_get_next_episode(info.get("ep_id")) if "ota_get_next_episode" in globals() else None
            if _next_ep is not None and _next_ep.get("is_installed"):
                $ _nxt_title = _next_ep.get("title") or _next_ep.get("id")
                textbutton _("▶ 立即连播下一集：[_nxt_title]"):
                    style "ota_watch_btn"
                    xsize 680
                    ysize 76
                    xalign 0.5
                    activate_sound gui.sfx_confirm
                    action Return(("next", _next_ep.get("id")))
                textbutton _("返回主界面"):
                    style "prefs_flat_tab"
                    xsize 320
                    ysize 58
                    xalign 0.5
                    activate_sound gui.sfx_cancel
                    action Return(("menu", None))
            elif _next_ep is not None:
                $ _nxt_title = _next_ep.get("title") or _next_ep.get("id")
                textbutton _("前往追更下载下一集：[_nxt_title]"):
                    style "confirm_btn"
                    xsize 680
                    ysize 74
                    xalign 0.5
                    activate_sound gui.sfx_confirm
                    action Return(("theater", _next_ep.get("id")))
                textbutton _("返回主界面"):
                    style "prefs_flat_tab"
                    xsize 320
                    ysize 58
                    xalign 0.5
                    activate_sound gui.sfx_cancel
                    action Return(("menu", None))
            else:
                textbutton _("返回主界面 · 期待下集更新"):
                    style "confirm_btn"
                    xsize 460
                    ysize 76
                    xalign 0.5
                    activate_sound gui.sfx_confirm
                    action Return(("menu", None))

## ---------------------------------------------------------------------------
## 连续剧剧场主播放入口 Label
## ---------------------------------------------------------------------------
label play_ota_episode:
    $ store.ota_in_episode = True
    stop music fadeout 0.9
    $ play_ui_sfx("magic")
    scene expression Solid("#FFF8EE") with sunlight_fade
    $ renpy.pause(0.2, hard=False)

    python:
        try:
            _ep_id = store.ota_active_ep_id
            _resume_flag = bool(getattr(store, "ota_resume_from_checkpoint", False))
            store.ota_resume_from_checkpoint = False
            if "ota_prefetch_next_episode" in globals():
                try:
                    ota_prefetch_next_episode(_ep_id)
                except Exception:
                    pass
            _ep_dir, _ep_data = ota_load_episode_data(_ep_id)
            _end_info = None
            if _ep_data and isinstance(_ep_data.get("script"), _ep_builtins.list):
                store.current_chapter = _ep_data.get("title", _ep_id)
                _recap_lines = _ep_data.get("recap_lines") if (not _resume_flag) else None
                if isinstance(_recap_lines, _ep_builtins.list) and len(_recap_lines) > 0:
                    renpy.call_screen("ota_recap_card", title=_ep_data.get("title", _ep_id), recap_lines=_recap_lines[:3])
                _steps = _ep_data["script"]
                _lbl_idx = {}
                for _i, _s in enumerate(_steps):
                    if isinstance(_s, _ep_builtins.dict) and _s.get("op") == "label" and _s.get("name"):
                        _lbl_idx[_s["name"]] = _i
                _start_pc = 0
                _cp = None
                if _resume_flag:
                    _cp = ota_get_episode_checkpoint(_ep_id)
                    if _cp:
                        _start_pc = _ota_locate_resume_pc(_steps, _cp)
                _end_info = _ota_execute_step_list(
                    _ep_dir, _ep_data, _steps,
                    label_index=_lbl_idx, start_pc=_start_pc, track_root=True, saved_rec=_cp,
                )
                if _end_info is None:
                    ota_mark_episode_watched(_ep_id)
                    _ota_save_episode_progress(_ep_id, _ep_data, "ending", 1, 1, "本集完", completed=True)
                    _end_info = {
                        "ep_id": _ep_id,
                        "code": ota_format_episode_badge(_ep_data),
                        "title": _ep_data.get("title", "本集完"),
                        "subtitle": "感谢观看汐见追更剧场",
                        "teaser": "更多新剧集将通过在线更新自动推送，无需重新安装软件。",
                    }
            else:
                renpy.notify("未找到本地剧集文件，请先在「追更更新」中下载该集。")
        finally:
            store.ota_in_episode = False

    if _end_info is not None:
        $ play_ui_sfx("chime")
        call screen ota_episode_endcard(_end_info)
        if isinstance(_return, tuple) and len(_return) == 2 and _return[0] == "next" and _return[1]:
            $ store.ota_active_ep_id = _return[1]
            $ store.ota_resume_from_checkpoint = False
            jump play_ota_episode
        elif isinstance(_return, tuple) and len(_return) == 2 and _return[0] == "theater":
            stop music fadeout 0.6
            $ store.ota_in_episode = False
            $ renpy.show_screen("ota_theater")
            return

    stop music fadeout 0.8
    $ store.ota_in_episode = False
    return
