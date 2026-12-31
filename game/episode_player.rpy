## ============================================================================
## 《汐见风铃与盛夏微光》 — 原生级「连续剧剧场播放器」(OTA Episode Player)
## 完全复用本体 v4 琉璃风铃对话框、无框渐变名签、3 档双语切换、站位/动效/转场、
## 20 背景 / 24 透明立绘 / 13 CG / 20 BGM / 24 SFX，并支持剧集包自带新增音画资产！
## ============================================================================

default ota_active_ep_id = ""
default ota_resume_from_checkpoint = False
# 原生存档与逐句回滚直接由 Revertable VM 状态 + Ren'Py 原生 AST 循环驱动。
default ota_slot_checkpoint = None
default _ota_vm = None
default _ota_vm_active = False
default _ota_ev = None
default _ota_picked = 0
default _ota_pre_recap = None
default _ota_end_info = None
default ota_in_episode = False

init python:
    import builtins as _ep_builtins
    import hashlib as _ep_hashlib
    import json
    import os
    import time as _ep_time
    from renpy.revertable import RevertableDict as _RDict, RevertableList as _RList

    _OTA_EP_DATA_CACHE = _ep_builtins.dict()
    _OTA_IMAGE_MEM_CACHE = _ep_builtins.dict()

    def ota_invalidate_episode_data_cache(ep_id=None):
        if ep_id is None:
            _OTA_EP_DATA_CACHE.clear()
        else:
            _OTA_EP_DATA_CACHE.pop(str(ep_id or ""), None)

    def _ota_get_cached_episode(ep_id):
        key = str(ep_id or "")
        ep_dir = ota_episode_dir(key)
        ep_json = os.path.join(ep_dir, "episode.json")
        if key in _reading.retired:
            return None, None
        info = ota_get_installed_info(key) or {}
        if _reading.shelf:
            if not info:
                return None, None
            cached = _OTA_EP_DATA_CACHE.get(key)
            if cached and cached[1] == info.get("script_sha256"):
                return ep_dir, cached[2]
            ep_dir, data = ota_load_episode_data(key)
            if data:
                _OTA_EP_DATA_CACHE[key] = (ep_dir, info.get("script_sha256"), data)
            return ep_dir, data
        if not os.path.isfile(ep_json):
            return None, None
        try:
            mtime = os.path.getmtime(ep_json)
        except Exception:
            mtime = 0
        cached = _OTA_EP_DATA_CACHE.get(key)
        if cached and cached[0] == ep_dir and cached[1] == mtime:
            return ep_dir, cached[2]
        ep_dir, data = ota_load_episode_data(key)
        if data is not None:
            _OTA_EP_DATA_CACHE[key] = (ep_dir, mtime, data)
        return ep_dir, data

    # 当前阅读只借用一份进程内剧本。失效通知影响下一次打开，不改玩家眼前的选项。
    _OTA_READING_DATA = _ep_builtins.dict()

    def _ota_reading_episode(ep_id, fresh=False, pin=""):
        if ep_id in _reading.retired:
            _OTA_READING_DATA.pop(ep_id, None)
            return None, None
        if fresh or ep_id not in _OTA_READING_DATA:
            _OTA_READING_DATA.clear()
            if pin and _reading.shelf and pin != reader_content_id(ep_id):
                ep_dir, data = ota_load_episode_data(ep_id, pin)
            else:
                ep_dir, data = _ota_get_cached_episode(ep_id)
            if data is not None:
                _OTA_READING_DATA[ep_id] = data
            return ep_dir, data
        return ota_episode_dir(ep_id), _OTA_READING_DATA[ep_id]

    def _ota_option_fingerprint(opt):
        if not isinstance(opt, _ep_builtins.dict):
            return ""
        oid = str(opt.get("id") or "").strip()
        if oid:
            return f"id:{oid}"
        lbl = str(opt.get("label") or opt.get("text") or "").strip()
        if not lbl:
            return ""
        return "lbl:" + _ep_hashlib.sha1(lbl.encode("utf-8")).hexdigest()[:12]

    def _ota_resolve_choice_option_idx(opts, raw_idx, saved_fp=""):
        if not isinstance(opts, _ep_builtins.list) or not opts:
            return -1
        fp_s = str(saved_fp or "").strip()
        if fp_s:
            for idx, opt in enumerate(opts):
                if _ota_option_fingerprint(opt) == fp_s:
                    return idx
        try:
            idx_val = int(raw_idx)
        except Exception:
            idx_val = -1
        return idx_val if 0 <= idx_val < len(opts) else -1

    def _ota_resolve_heroine_id(who_raw):
        w = str(who_raw or "shiori").strip()
        wl = w.lower()
        if wl in ("hina", "shiori", "honoka", "rion"):
            return wl
        sid = _resolve_speaker_id(w) if "_resolve_speaker_id" in globals() else None
        if sid in ("hina", "shiori", "honoka", "rion"):
            return sid
        return wl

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
            "ayano": ayano,
            "mei": mei,
            "yuzuki": yuzuki,
            "iroha": iroha,
            "reina": reina,
            "ren": ren,
            "sumiko": sumiko,
            "aoi": aoi,
            "suzuran": suzuran,
            "mashiro": mashiro,
            "yui": yui,
            "track_junior": track_junior,
            "photo_boy": photo_boy,
            "art_girl": art_girl,
            "cafe_staff": cafe_staff,
            "vendor": vendor,
            "lit_boy": lit_boy,
            "music_girl": music_girl,
            "office_clerk": office_clerk,
            "teacher_staff": teacher_staff,
            "track_boy": track_boy,
            "classmate_a": classmate_a,
            "classmate_b": classmate_b,
            "c_boy": c_boy,
            "neighbor_girl_a": neighbor_girl_a,
            "neighbor_girl_b": neighbor_girl_b,
            "referee": referee,
        }
        k = str(who_key).strip()
        kl = k.lower()
        if kl in mapping:
            return mapping[kl]
        sid = _resolve_speaker_id(k) if "_resolve_speaker_id" in globals() else None
        if sid and sid in mapping:
            return mapping[sid]
        # 允许新剧集引入临时客串角色（自动继承风铃 CTC）
        return Character(k, color="#E4F2FF", ctc="ctc_chime_anim", ctc_position="nestled")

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

    def _ota_get_cached_im_data(full_path):
        if full_path and full_path.startswith("reading_base/art/"):
            return renpy.displayable(full_path) if renpy.loadable(full_path) else None
        if not full_path or not os.path.isfile(full_path):
            return None
        try:
            st = os.stat(full_path)
            sig = (getattr(st, "st_mtime_ns", int(st.st_mtime * 1e9)), st.st_size)
        except Exception:
            sig = (0, 0)
        hit = _OTA_IMAGE_MEM_CACHE.get(full_path)
        if hit is not None and hit[0] == sig:
            return hit[1]
        with open(full_path, "rb") as f:
            raw = f.read()
        disp = renpy.display.im.Data(raw, os.path.basename(full_path))
        if len(_OTA_IMAGE_MEM_CACHE) >= 96:
            for _old_k in list(_OTA_IMAGE_MEM_CACHE.keys())[:48]:
                _OTA_IMAGE_MEM_CACHE.pop(_old_k, None)
        _OTA_IMAGE_MEM_CACHE[full_path] = (sig, disp)
        return disp

    class _OtaExternalImage(renpy.Displayable):
        """跨平台轻量可序列化外部图片代理：存档与回滚日志仅存 ~80 字节逻辑键，杜绝将数百 KB WebP 字节封入 .save。"""
        def __init__(self, source_kind, ep_id, rel_candidates, fallback_dir="", **properties):
            super(_OtaExternalImage, self).__init__(**properties)
            self.source_kind = str(source_kind or "shared")
            self.ep_id = str(ep_id or "")
            self.rel_candidates = tuple(str(c) for c in (rel_candidates or ()))
            self.fallback_dir = str(fallback_dir or "")

        def _resolve_child(self):
            full = None
            if self.source_kind == "ep":
                base_dir = ota_episode_dir(self.ep_id) if self.ep_id else ""
                for cand_dir in (base_dir, self.fallback_dir):
                    if not cand_dir:
                        continue
                    for rel in self.rel_candidates:
                        cand = os.path.join(cand_dir, rel)
                        if os.path.isfile(cand):
                            full = cand
                            break
                    if full:
                        break
            else:
                finder = getattr(store, "ota_find_shared_asset", None)
                if callable(finder):
                    full = finder(list(self.rel_candidates))
            disp = _ota_get_cached_im_data(full) if full else None
            return disp if disp is not None else Null(width=1, height=1)

        def render(self, width, height, st, at):
            return renpy.render(self._resolve_child(), width, height, st, at)

        def visit(self):
            return [self._resolve_child()]

    def _ota_infer_portable_ep_id(ep_dir):
        if not ep_dir:
            return ("", "")
        norm_dir = os.path.normpath(ep_dir)
        try:
            root_norm = os.path.normpath(ota_episodes_root())
            if os.path.dirname(norm_dir) == root_norm:
                return (os.path.basename(norm_dir), "")
        except Exception:
            pass
        return ("", norm_dir)

    def _ota_load_local_image(ep_dir, sub_candidates, scale_to_1080=False, sprite_zoom=None):
        if not ep_dir:
            return None
        matched_rel = None
        for rel in sub_candidates:
            full = os.path.join(ep_dir, rel)
            if os.path.isfile(full):
                matched_rel = rel
                break
        if matched_rel is None:
            return None
        ep_id, fb_dir = _ota_infer_portable_ep_id(ep_dir)
        disp = _OtaExternalImage("ep", ep_id, (matched_rel,), fallback_dir=fb_dir)
        if scale_to_1080:
            return Transform(disp, xsize=1920, ysize=1080)
        if sprite_zoom is not None:
            return Transform(disp, zoom=sprite_zoom)
        return disp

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
        """从共享季包 savedir/ota_assets/{pack_id}/ 加载换装/多表情/新角色或共享背景 CG（轻量代理零存档膨胀）。"""
        finder = getattr(store, "ota_find_shared_asset", None)
        if not callable(finder):
            return None
        full = finder(sub_candidates)
        if not full:
            return None
        disp = _OtaExternalImage("shared", "", tuple(sub_candidates))
        if scale_to_1080:
            return Transform(disp, fit="cover", xsize=1920, ysize=1080, xalign=0.5, yalign=0.5)
        if sprite_zoom is not None:
            return Transform(disp, zoom=sprite_zoom)
        return disp

    _OTA_BG_ALIASES = {}

    ## 手机端未下载扩展场景包（pack_campus_scenes_20）时的优雅降级映射，确保 0 黑屏 0 报错
    _OTA_BG_GRACEFUL_FALLBACK = {
        "flower_terrace": "flower_terrace_day",
        "slope_frost_morning": "slope_day",
        "library_sunbeam_1615": "library_dusk",
        "library_late_autumn_warm": "library_night_lamp",
        "station_first_snow": "station_platform_dusk",
        "library_winter_hearth": "library_night_lamp",
        "slope_snow_evening": "slope_dusk",
        "cafe_winter_cocoa": "cafe_dusk",
        "music_room_winter_sun": "music_room_dusk",
        "library_day": "conservatory_day",
        "library_dusk": "conservatory_dusk",
        "library_rain": "conservatory_day",
        "library_night_lamp": "conservatory_night",
        "classroom_dusk": "classroom_day",
        "tram_dusk": "tram_interior",
        "old_stairs_dusk": "corridor_dusk",
        "splash_windchime_dawn": "slope_day",
        "school_gate_morning": "slope_day",
        "school_gate_day": "slope_day",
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
        raw_clean = n[3:] if n.startswith("bg_") else n
        clean = _OTA_BG_ALIASES.get(raw_clean, raw_clean)
        cands = [
            n,
            os.path.join("bg", n),
            os.path.join("bg", f"{n}.webp"),
            os.path.join("bg", f"bg_{raw_clean}.webp"),
            os.path.join("bg", f"bg_{clean}.webp"),
            os.path.join("bg", f"{n}.png"),
            os.path.join("bg", f"bg_{raw_clean}.png"),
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
        "shy": "blush",
        "default": "neutral",
    }

    _OTA_SPRITE_PREFIX_FALLBACK = (
        ("smile", "smile"),
        ("happy", "happy"),
        ("cheer", "happy"),
        ("teasing", "happy"),
        ("blush", "blush"),
        ("shy", "blush"),
        ("pout", "blush"),
        ("surprised", "surprised"),
        ("sad", "sad"),
        ("sleepy", "neutral"),
        ("thinking", "neutral"),
        ("serious", "neutral"),
        ("deadpan", "neutral"),
        ("default", "neutral"),
    )

    _OTA_OPTIONAL_SPRITE_CHARS = frozenset((
        "saku", "saku_unknown", "nagisa", "misaki", "ayano", "mei",
        "yuzuki", "iroha", "reina", "ren", "sumiko", "aoi", "suzuran", "mashiro", "yui",
        "track_junior", "photo_boy", "art_girl", "cafe_staff", "vendor",
        "lit_boy", "music_girl", "office_clerk", "teacher_staff", "track_boy",
        "classmate_a", "classmate_b", "c_boy", "neighbor_girl_a", "neighbor_girl_b", "referee",
        "takumi", "kotoha", "sosuke", "ramune",
    ))

    _OTA_SIDE_CHAR_DEFAULT_EXPR = {
        "saku": "default_gentle",
        "misaki": "default_warm",
        "nagisa": "default_cool",
        "kotoha": "default_bright",
        "takumi": "default_grin",
        "sosuke": "default_gentle",
        "ramune": "default_cute",
        "ayano": "default_warm",
        "mei": "default_bright",
    }

    _OTA_SIDE_CHAR_EXPR_ALIAS = {
        ("kotoha", "happy"): "happy_scoop",
        ("ayano", "smile"): "smile_gentle",
        ("ayano", "happy"): "smile_gentle",
        ("takumi", "panicked"): "panicked_study",
        ("takumi", "surprised"): "panicked_study",
        ("sosuke", "smile"): "smile_nostalgic",
        ("ramune", "sleep"): "curled_sleep",
        ("ramune", "sleeping"): "curled_sleep",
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

    def ota_load_episode_data(ep_id, pin=""):
        if ep_id in _reading.retired:
            return None, None
        ep_dir = ota_episode_dir(ep_id)
        if _reading.shelf:
            info = _reading.installed(ep_id, pin)
            if not info:
                return None, None
            try:
                if info.get("builtin"):
                    with renpy.file("reading_base/episodes/" + ep_id + ".json") as stream:
                        return ep_dir, _reading.library.decode(info, stream.read())
                return ep_dir, _reading.shelf.load(info)
            except (ValueError, OSError):
                _reading.shelf.invalidate(ep_id)
                _reading.notice = "本集未通过校验，请检查更新或使用原版本。"
                return None, None
        ep_json = os.path.join(ep_dir, "episode.json")
        if not os.path.isfile(ep_json):
            return None, None
        with open(ep_json, "r", encoding="utf-8") as f:
            data = json.load(f)
        return ep_dir, data

    def ota_validate_episode_runtime(ep_id, candidate=None):
        """校验已安装剧集的所有指令与资产引用，确保运行时 0 异常（供真机冒烟自检调用）。"""
        ep_dir, data = (ota_episode_dir(ep_id), candidate) if candidate is not None else ota_load_episode_data(ep_id)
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
        choice_fps=None,
        branch_path=None,
        flush_disk=True,
    ):
        """将 OTA 剧集进度、已选分支路径、选项指纹、子步骤断点与累计好感快照写入 persistent.ota_progress。"""
        rec = None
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
                "choice_fps": dict(choice_fps or {}),
                "branch_path": [dict(frame) for frame in (branch_path or []) if isinstance(frame, _ep_builtins.dict)],
                "updated_at": _ep_time.strftime("%Y-%m-%d %H:%M"),
                "ts": _ep_time.time(),
            }
            if getattr(store, "ota_in_episode", False) and getattr(store, "ota_active_ep_id", "") == ep_id:
                rec["scene_date"] = getattr(store, "current_date_num", "")
                rec["scene_weather"] = getattr(store, "current_weather", "")
                rec["scene_location"] = getattr(store, "current_raw_location", "") or getattr(store, "current_location", "")
                store.ota_slot_checkpoint = None if completed else dict(rec)
            if reader_previewing() or _reading.blocked:
                return rec
            if _reading.db:
                if not reader_record_episode(rec):
                    return rec
                if not completed:
                    store.ota_slot_checkpoint = dict(rec)
                if completed:
                    renpy.save_persistent()
                return rec
            prog[ep_id] = rec
            persistent.ota_progress = prog
            persistent.ota_latest_checkpoint = None if completed else dict(rec)
            if flush_disk:
                renpy.save_persistent()
        except Exception:
            pass
        return rec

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

    def _ota_collect_executed_prefix(steps, target_pc, choice_history=None, branch_path=None, choice_fps=None):
        """按真实走过的顶层与分支路径（含嵌套分支前缀与跨版本选项指纹）展开已执行步骤，供画面/历史/好感恢复统一复用。"""
        c_hist = choice_history if isinstance(choice_history, _ep_builtins.dict) else {}
        c_fps = choice_fps if isinstance(choice_fps, _ep_builtins.dict) else {}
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
                    if ckey in c_hist or ckey in c_fps:
                        opts = st.get("options") or []
                        oidx = _ota_resolve_choice_option_idx(opts, c_hist.get(ckey), c_fps.get(ckey))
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
                ckey = str(frame.get("choice_key") or cur_step.get("id") or f"{prefix_key}choice@{cur_idx}")
                oidx = _ota_resolve_choice_option_idx(
                    opts,
                    frame.get("option_idx", -1),
                    frame.get("option_fp") or c_fps.get(ckey),
                )
                if not (0 <= oidx < len(opts)):
                    break
                sub_steps = opts[oidx].get("steps") or []
                sub_pc = _ota_locate_sub_pc(sub_steps, frame)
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

    import shiomi.stage as _ota_stage

    def _ota_compose_sprites(ep_dir, cast, before=None, changed="", anim=None):
        # 直播和续读共用相同的角色中心，避免右侧两张立绘争用一个位置。
        current = _ota_stage.layout(cast)
        for who, (x, scale) in current.items():
            if who != changed and before and before.get(who) == (x, scale):
                continue
            resolved = _ota_resolve_sprite(ep_dir, who, cast[who][1])
            if resolved is None:
                continue
            kind, target = resolved
            at_list = [Transform(xpos=x, xanchor=0.5, yalign=1.0, zoom=scale, subpixel=True)]
            if who == changed and anim:
                at_list.append(anim)
            if kind == "local":
                renpy.show(who, what=target, at_list=at_list)
            else:
                renpy.show(target, at_list=at_list)

    def _ota_restore_visual_state_until(ep_dir, steps, target_pc, choice_history=None, branch_path=None, choice_fps=None):
        """续播追更剧集断点时，静默重放已走顶层与分支中的状态类指令（bg/cg/show/hide/bgm/meta）。"""
        last_meta = None
        last_bg = None
        last_cg = None
        last_bgm = None
        last_place = None
        active_sprites = {}

        executed = _ota_collect_executed_prefix(steps, target_pc, choice_history=choice_history, branch_path=branch_path, choice_fps=choice_fps)
        for st in executed:
            if not isinstance(st, _ep_builtins.dict):
                continue
            op = str(st.get("op") or "").strip().lower()
            if op == "meta":
                last_meta = st
                last_place = st.get("location")
            elif op == "bg":
                last_bg = st
                last_place = st.get("location") or last_place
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
                if who == "all":
                    active_sprites.clear()
                else:
                    active_sprites.pop(who, None)
            elif op == "bgm":
                last_bgm = st

        if last_meta:
            store.current_date_num = str(last_meta.get("date", "09.02"))
            raw_loc = str(last_place or last_meta.get("location", "汐见书阁"))
            store.current_raw_location = raw_loc
            store.current_location = format_hud_location(raw_loc)
            w_zh = str(last_meta.get("weather", "晴"))
            store.current_weather = w_zh
            store.current_date = format_hud_weather(w_zh)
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
        cast = {who:(st.get("pos", "center"), st.get("expr", "neutral"))
                for who, st in active_sprites.items()
                if _ota_resolve_sprite(ep_dir, who, st.get("expr", "neutral")) is not None}
        _ota_compose_sprites(ep_dir, cast)
        if last_bgm:
            name = str(last_bgm.get("name") or "").strip()
            if name and name != "stop":
                src = _ota_load_audio_source(ep_dir, "bgm", name)
                if src is not None:
                    renpy.music.play(src, channel="music", fadein=0.6, loop=True)
            else:
                renpy.music.stop(channel="music", fadeout=0.2)
        return cast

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
            hid = _ota_resolve_heroine_id(st.get("who") or "shiori")
            try:
                delta = int(st.get("delta", 1))
            except Exception:
                delta = 1
            if hid in store.affection:
                store.affection[hid] += delta
            aff_state["applied"][hid] = aff_state["applied"].get(hid, 0) + delta
            aff_state["ids"].append(aff_key)

    def _ota_restore_history_until(steps, target_pc, choice_history=None, branch_path=None, force_replace=False, choice_fps=None):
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
        executed = _ota_collect_executed_prefix(steps, target_pc, choice_history=choice_history, branch_path=branch_path, choice_fps=choice_fps)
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

    def _ota_confirm_replay(actions):
        return Confirm("从头观看会替换本集的续看位置和选择记录，确定继续吗？", actions)

    def ota_next_episode_action(ep):
        action = Return(("next", ep["id"]))
        if ep["is_watched"] and not ep["has_checkpoint"]:
            return _ota_confirm_replay(action)
        return action

    def ota_play_action(ep_id, resume=False, restart=False):
        """所有菜单入口共用同一套存档保护和跳转规则。"""
        if _reading.db:
            play = Function(reader_confirm_play, ep_id, resume, restart, reader_content_id(ep_id))
            if not getattr(store, "main_menu", True):
                return Confirm("保留当前阅读位置并切换到所选剧集？", play)
            return play
        actions = [
            SetField(store, "ota_active_ep_id", ep_id),
            SetField(store, "ota_resume_from_checkpoint", resume),
            Start("play_ota_episode"),
        ]
        in_menu = getattr(store, "main_menu", True)
        if not in_menu:
            actions.insert(0, Function(save_latest_checkpoint))
        if restart:
            return _ota_confirm_replay(actions)
        if in_menu:
            return actions
        if getattr(store, "ota_in_episode", False):
            return Confirm("离开当前剧集并切换到所选剧集吗？", actions)
        return Confirm("将保存本篇检查点并进入追更剧场，确定继续吗？", actions)

    def _ota_begin_reading(ep_id):
        # 本篇、重看和连播可能共用同一个 store。只继承本季前序已读集各自的结算。
        store.active_route = None
        store._history = True
        store._history_list = []
        store.affection = ota_reading_affection(ota_get_catalog(), ep_id)

    def _ota_resolve_frame_steps(root_steps, path_specs):
        """根据路径规格列表 [(choice_pc, option_idx), ...] 从根 script 定位当前子分支 steps 列表。"""
        cur = root_steps
        for c_pc, o_idx in (path_specs or ()):
            if not isinstance(cur, _ep_builtins.list) or not (0 <= c_pc < len(cur)):
                return []
            st = cur[c_pc]
            opts = st.get("options") or [] if isinstance(st, _ep_builtins.dict) else []
            if not (0 <= o_idx < len(opts)):
                return []
            cur = opts[o_idx].get("steps") or []
        return cur

    def _ota_vm_create(ep_dir, ep_data, steps, label_index=None, start_pc=0, track_root=True, saved_rec=None):
        """初始化可回滚剧集状态机（仅存轻量可序列化纯数据，支持 Ren'Py 原生逐句/跨选项回滚与槽位存档）。"""
        ep_id = str(ep_data.get("id") or store.ota_active_ep_id or "")
        total_says = max(1, sum(1 for s in steps if isinstance(s, _ep_builtins.dict) and str(s.get("op") or "").strip().lower() in ("say", "choice")))
        pc = max(0, min(int(start_pc or 0), len(steps)))

        if label_index is None:
            label_index = {}
            for i, s in enumerate(steps):
                if isinstance(s, _ep_builtins.dict) and s.get("op") == "label" and s.get("name"):
                    label_index[str(s["name"])] = i

        aff_applied = _RDict()
        aff_ids = _RList()
        choice_history = _RDict()
        choice_fps = _RDict()
        if isinstance(saved_rec, _ep_builtins.dict):
            if isinstance(saved_rec.get("choice_history"), _ep_builtins.dict):
                for k, v in saved_rec["choice_history"].items():
                    choice_history[str(k)] = int(v)
            if isinstance(saved_rec.get("choice_fps"), _ep_builtins.dict):
                for k, v in saved_rec["choice_fps"].items():
                    choice_fps[str(k)] = str(v)

        active_resume_branch = []
        if track_root:
            _ota_begin_reading(ep_id)
            if isinstance(saved_rec, _ep_builtins.dict) and isinstance(saved_rec.get("branch_path"), _ep_builtins.list):
                active_resume_branch = [dict(f) for f in saved_rec["branch_path"] if isinstance(f, _ep_builtins.dict)]

        say_counter = 0
        cast = _RDict()
        if track_root and (pc > 0 or active_resume_branch):
            say_counter = sum(1 for s in steps[:pc] if isinstance(s, _ep_builtins.dict) and str(s.get("op") or "").strip().lower() in ("say", "choice"))
            tmp_aff = {"applied": {}, "ids": []}
            cast.update(_ota_restore_visual_state_until(ep_dir, steps, pc, choice_history=choice_history,
                                                       branch_path=active_resume_branch, choice_fps=choice_fps) or {})
            _ota_restore_affection_until(steps, pc, saved_rec, tmp_aff)
            _ota_restore_history_until(steps, pc, choice_history=choice_history, branch_path=active_resume_branch, force_replace=True, choice_fps=choice_fps)
            for k, v in tmp_aff["applied"].items():
                aff_applied[str(k)] = int(v)
            for aid in tmp_aff["ids"]:
                aff_ids.append(str(aid))

        frames = _RList()
        root_frame = _RDict({
            "path": _RList(),
            "pc": pc,
            "is_root": True,
            "prefix_key": "",
            "choice_key": "",
            "option_idx": 0,
            "option_fp": "",
            "parent_step_id": "",
        })
        frames.append(root_frame)

        # 若断点位于分支（或嵌套分支）内部，直接展开帧栈至对应子步骤位置
        if active_resume_branch and 0 <= pc < len(steps):
            cur_steps = steps
            cur_pc = pc
            cur_prefix = ""
            root_step = steps[pc]
            root_sid = str((root_step.get("id") if isinstance(root_step, _ep_builtins.dict) else "") or f"choice@{pc}")
            say_counter += 1
            root_frame["pc"] = pc + 1
            cur_path = []
            for frame_rec in active_resume_branch:
                if not isinstance(cur_steps, _ep_builtins.list) or not (0 <= cur_pc < len(cur_steps)):
                    break
                st = cur_steps[cur_pc]
                if not isinstance(st, _ep_builtins.dict) or str(st.get("op") or "").strip().lower() != "choice":
                    break
                opts = st.get("options") or []
                ckey = str(frame_rec.get("choice_key") or st.get("id") or f"{cur_prefix}choice@{cur_pc}")
                oidx = _ota_resolve_choice_option_idx(
                    opts,
                    frame_rec.get("option_idx", 0),
                    frame_rec.get("option_fp") or choice_fps.get(ckey),
                )
                if not (0 <= oidx < len(opts)):
                    break
                chosen = opts[oidx]
                chosen_fp = _ota_option_fingerprint(chosen)
                sub_steps = chosen.get("steps") or []
                sub_pc = _ota_locate_sub_pc(sub_steps, frame_rec)
                if chosen.get("goto") and chosen["goto"] in label_index and len(frames) == 1:
                    root_frame["pc"] = int(label_index[chosen["goto"]])
                cur_path = cur_path + [(cur_pc, oidx)]
                next_prefix = f"{ckey}:{oidx}/"
                child_frame = _RDict({
                    "path": _RList(cur_path),
                    "pc": sub_pc,
                    "is_root": False,
                    "prefix_key": next_prefix,
                    "choice_key": ckey,
                    "option_idx": oidx,
                    "option_fp": chosen_fp,
                    "cur_sub_pc": sub_pc,
                    "cur_sub_step_id": str(frame_rec.get("sub_step_id") or ""),
                    "root_step_id": root_sid,
                    "root_say_counter": max(1, say_counter),
                })
                frames.append(child_frame)
                cur_steps = sub_steps
                cur_pc = sub_pc
                cur_prefix = next_prefix

        vm = _RDict({
            "ep_id": ep_id,
            "track_root": bool(track_root),
            "cast": cast,
            "total_says": total_says,
            "say_counter": say_counter,
            "last_step_id": "",
            "label_index": _RDict(label_index),
            "aff_applied": aff_applied,
            "aff_ids": aff_ids,
            "choice_history": choice_history,
            "choice_fps": choice_fps,
            "frames": frames,
            "pending_choice": None,
            "endcard_info": None,
        })
        return vm

    def _ota_vm_build_branch_path(vm, leaf_sub_pc, leaf_step_id):
        frames = vm["frames"]
        out = []
        for idx in range(1, len(frames)):
            fr = frames[idx]
            is_leaf = (idx == len(frames) - 1)
            out.append({
                "choice_key": fr["choice_key"],
                "option_idx": fr["option_idx"],
                "option_fp": fr.get("option_fp", ""),
                "sub_pc": int(leaf_sub_pc if is_leaf else fr.get("cur_sub_pc", 0)),
                "sub_step_id": str(leaf_step_id if is_leaf else fr.get("cur_sub_step_id", "")),
            })
        return out

    def _ota_vm_save_checkpoint(vm, ep_data, cur_step_id, cur_idx, preview_text="", flush_disk=True):
        ep_id = vm["ep_id"]
        frames = vm["frames"]
        top = frames[-1]
        if top["is_root"]:
            _ota_save_episode_progress(
                ep_id, ep_data, cur_step_id, max(1, vm["say_counter"]), vm["total_says"], preview_text,
                completed=False,
                affection_applied=vm["aff_applied"],
                applied_affection_ids=vm["aff_ids"],
                choice_history=vm["choice_history"],
                choice_fps=vm["choice_fps"],
                branch_path=[],
                flush_disk=flush_disk,
            )
        else:
            b_path = _ota_vm_build_branch_path(vm, cur_idx, cur_step_id)
            _ota_save_episode_progress(
                ep_id, ep_data, top["root_step_id"], top["root_say_counter"], vm["total_says"], preview_text,
                completed=False,
                affection_applied=vm["aff_applied"],
                applied_affection_ids=vm["aff_ids"],
                choice_history=vm["choice_history"],
                choice_fps=vm["choice_fps"],
                branch_path=b_path,
                flush_disk=flush_disk,
            )

    def _ota_say_line(who, text):
        # 整季共用一条 Python 语句。按集、分支、句子和文本识别已读，换线或修订后仍停在新内容。
        cp = store.ota_slot_checkpoint or {}
        path = tuple((f.get("option_fp") or f.get("option_idx"), f.get("sub_step_id") or f.get("sub_pc"))
                     for f in cp.get("branch_path", ()))
        key = "ota_line:" + repr((store.ota_active_ep_id, cp.get("step_id") or cp.get("idx"), path, who, text))
        statement = renpy.game.context().current
        if reader_previewing():
            if not renpy.seen_label(key) and not renpy.game.preferences.skip_unseen:
                renpy.config.skipping = None
            renpy.say(_ota_get_character(who), text)
            return
        if renpy.seen_label(key):
            renpy.mark_label_seen(statement)
        else:
            renpy.mark_label_unseen(statement)
            if not renpy.game.preferences.skip_unseen:
                renpy.config.skipping = None
        renpy.say(_ota_get_character(who), text)
        # 读完才标记。中途回退、读档或离开时，此行不会执行。
        renpy.mark_label_seen(key)

    def _ota_vm_next_interaction(vm=None, ep_dir_override=None, ep_data_override=None, root_steps_override=None):
        """推进状态机至下一个交互事件（say / choice / pause / done），返回纯可序列化元组。"""
        if vm is None:
            vm = store._ota_vm
        if vm is None:
            return ("done", None)
        ep_id = vm["ep_id"]
        if ep_data_override is not None and root_steps_override is not None:
            ep_dir, ep_data, root_steps = ep_dir_override, ep_data_override, root_steps_override
        else:
            ep_dir, ep_data = _ota_reading_episode(ep_id)
            if not ep_data or not isinstance(ep_data.get("script"), _ep_builtins.list):
                renpy.notify("本集暂不可用，原进度已保留。请点「追更更新」检查最新内容。")
                return ("done", None)
            root_steps = ep_data["script"]

        frames = vm["frames"]
        label_index = vm["label_index"]
        in_rb = bool(getattr(renpy.game, "after_rollback", False))

        while len(frames) > 0:
            top = frames[-1]
            cur_steps = root_steps if top["is_root"] else _ota_resolve_frame_steps(root_steps, top["path"])
            pc = int(top["pc"])
            if pc >= len(cur_steps):
                frames.pop()
                continue

            cur_idx = pc
            step = cur_steps[pc]
            top["pc"] = pc + 1
            if not isinstance(step, _ep_builtins.dict):
                continue

            op = str(step.get("op") or "").strip().lower()
            step_id = str(step.get("id") or "").strip()
            if step_id:
                vm["last_step_id"] = step_id
            if not top["is_root"]:
                top["cur_sub_pc"] = cur_idx
                top["cur_sub_step_id"] = step_id

            if op == "meta":
                store.current_date_num = str(step.get("date", "09.02"))
                raw_loc = str(step.get("location", "汐见书阁"))
                store.current_raw_location = raw_loc
                store.current_location = format_hud_location(raw_loc)
                w_zh = str(step.get("weather", "晴"))
                store.current_weather = w_zh
                store.current_date = format_hud_weather(w_zh)
                store.show_hud_ribbon = True

            elif op == "bg":
                if step.get("location"):
                    store.current_raw_location = str(step["location"])
                    store.current_location = format_hud_location(store.current_raw_location)
                vm.setdefault("cast", _RDict()).clear()
                kind, target = _ota_resolve_bg(ep_dir, step.get("name"))
                renpy.scene()
                if kind == "local":
                    renpy.show("ota_bg", what=target)
                else:
                    renpy.show(target)
                _ota_apply_particles(step.get("particles"))
                trans = _ota_get_transition(step.get("transition"))
                if trans is not None and not in_rb:
                    renpy.with_statement(trans)

            elif op == "cg":
                vm.setdefault("cast", _RDict()).clear()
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
                if trans is not None and not in_rb:
                    renpy.with_statement(trans)

            elif op == "show":
                who = str(step.get("who") or "").strip().lower()
                expr = str(step.get("expr") or "neutral").strip().lower()
                resolved = _ota_resolve_sprite(ep_dir, who, expr)
                if resolved is not None:
                    cast = vm.setdefault("cast", _RDict())
                    before = _ota_stage.layout(cast)
                    cast[who] = (step.get("pos", "center"), expr)
                    _ota_compose_sprites(ep_dir, cast, before, who, _ota_get_anim_transform(step.get("anim")))
                    trans = _ota_get_transition(step.get("transition", "dissolve"))
                    if trans is not None and not in_rb:
                        renpy.with_statement(trans)

            elif op == "hide":
                who = str(step.get("who") or "").strip().lower()
                cast = vm.setdefault("cast", _RDict())
                if who == "all":
                    cast.clear()
                    for _htag in list(renpy.get_showing_tags(layer="master")):
                        if _htag not in ("bg", "cg", "ota_bg", "ota_cg", "shinkai_bokeh_field", "summer_petals_drift", "glass_shimmer_dust"):
                            renpy.hide(_htag)
                    trans = _ota_get_transition(step.get("transition", "dissolve"))
                    if trans is not None and not in_rb:
                        renpy.with_statement(trans)
                elif who:
                    before = _ota_stage.layout(cast)
                    cast.pop(who, None)
                    renpy.hide(who)
                    _ota_compose_sprites(ep_dir, cast, before)
                    trans = _ota_get_transition(step.get("transition", "dissolve"))
                    if trans is not None and not in_rb:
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
                if not in_rb:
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
                who_raw = step.get("who")
                text = str(step.get("text") or "")
                if top["is_root"]:
                    vm["say_counter"] = int(vm["say_counter"]) + 1
                _ota_vm_save_checkpoint(vm, ep_data, step_id, cur_idx, text, flush_disk=True)
                return ("say", who_raw, text)

            elif op == "affection":
                prefix_key = top["prefix_key"]
                aff_key = str(step_id or f"{prefix_key}aff@{cur_idx}")
                if aff_key not in vm["aff_ids"]:
                    _awho = _ota_resolve_heroine_id(step.get("who", "shiori"))
                    _adelta = int(step.get("delta", 1))
                    if not in_rb:
                        add_affection(
                            _awho,
                            _adelta,
                            title=step.get("title"),
                            subtitle=step.get("subtitle") or step.get("desc"),
                        )
                    elif _awho in store.affection:
                        store.affection[_awho] += _adelta
                    vm["aff_applied"][_awho] = int(vm["aff_applied"].get(_awho, 0)) + _adelta
                    vm["aff_ids"].append(aff_key)
                    _ota_vm_save_checkpoint(vm, ep_data, vm["last_step_id"] or step_id, cur_idx, "", flush_disk=True)

            elif op == "choice":
                opts = step.get("options") or []
                if opts:
                    if top["is_root"]:
                        vm["say_counter"] = int(vm["say_counter"]) + 1
                    prefix_key = top["prefix_key"]
                    choice_key = str(step_id or f"{prefix_key}choice@{cur_idx}")
                    _ota_vm_save_checkpoint(vm, ep_data, step_id, cur_idx, "剧情分支选择", flush_disk=True)
                    menu_items = [(str(o.get("label", "继续")), idx) for idx, o in enumerate(opts)]
                    vm["pending_choice"] = _RDict({
                        "frame_depth": len(frames) - 1,
                        "cur_idx": cur_idx,
                        "step_id": step_id,
                        "choice_key": choice_key,
                        "option_fps": tuple(_ota_option_fingerprint(o) for o in opts),
                    })
                    return ("choice", menu_items)

            elif op == "pause":
                return ("pause", float(step.get("sec", 0.5)))

            elif op == "label":
                continue

            elif op == "goto":
                target = step.get("target")
                if target and target in label_index and top["is_root"]:
                    top["pc"] = int(label_index[target])

            elif op == "ending":
                end_info = {
                    "ep_id": ep_id,
                    "code": ota_format_episode_badge(ep_data),
                    "title": step.get("title") or ep_data.get("title", "本集完"),
                    "subtitle": step.get("subtitle", ""),
                    "teaser": step.get("teaser", ""),
                }
                vm["endcard_info"] = end_info
                frames.clear()
                break

        endcard_info = vm.get("endcard_info")
        if vm["track_root"]:
            _ota_save_episode_progress(
                ep_id, ep_data, "ending", vm["total_says"], vm["total_says"], "本集完",
                completed=True,
                affection_applied=vm["aff_applied"],
                applied_affection_ids=vm["aff_ids"],
                choice_history=vm["choice_history"],
                choice_fps=vm["choice_fps"],
            )
            ota_mark_episode_watched(ep_id)
            if endcard_info is None:
                endcard_info = {
                    "ep_id": ep_id,
                    "code": ota_format_episode_badge(ep_data),
                    "title": ep_data.get("title", ep_id),
                    "subtitle": "",
                    "teaser": "",
                }
        return ("done", endcard_info)

    def _ota_vm_complete_choice(picked_idx, vm=None, ep_data_override=None, root_steps_override=None):
        """处理玩家在 choice 菜单的选择：结算选项好感、记录跨版指纹并压入子分支帧。"""
        if vm is None:
            vm = store._ota_vm
        if vm is None or not vm.get("pending_choice"):
            return
        pend = vm["pending_choice"]
        vm["pending_choice"] = None
        ep_id = vm["ep_id"]
        if ep_data_override is not None and root_steps_override is not None:
            ep_data, root_steps = ep_data_override, root_steps_override
        else:
            _ep_dir, ep_data = _ota_reading_episode(ep_id)
            if not ep_data:
                return
            root_steps = ep_data.get("script") or []

        frames = vm["frames"]
        depth = int(pend["frame_depth"])
        if not (0 <= depth < len(frames)):
            return
        parent_fr = frames[depth]
        cur_steps = root_steps if parent_fr["is_root"] else _ota_resolve_frame_steps(root_steps, parent_fr["path"])
        cur_idx = int(pend["cur_idx"])
        if not (0 <= cur_idx < len(cur_steps)):
            return
        step = cur_steps[cur_idx]
        opts = step.get("options") or []
        # 从原生槽位恢复时，菜单可能仍是旧顺序，按当时展示的选项定位。
        shown = pend.get("option_fps") or ()
        fp = shown[picked_idx] if isinstance(picked_idx, int) and 0 <= picked_idx < len(shown) else ""
        p_idx = _ota_resolve_choice_option_idx(opts, picked_idx, fp)
        if p_idx < 0:
            return
        chosen = opts[p_idx]
        chosen_fp = _ota_option_fingerprint(chosen)
        choice_key = pend["choice_key"]
        step_id = pend["step_id"]

        vm["choice_history"][choice_key] = p_idx
        if chosen_fp:
            vm["choice_fps"][choice_key] = chosen_fp

        in_rb = bool(getattr(renpy.game, "after_rollback", False))
        aff = chosen.get("affection")
        stable_option = chosen.get("id") or p_idx
        c_aff_key = f"choice_aff@{choice_key}:{stable_option}"
        if aff and c_aff_key not in vm["aff_ids"]:
            _cwho = None
            _cdelta = 0
            _ctitle = None
            _csub = None
            if isinstance(aff, _ep_builtins.list) and len(aff) >= 2:
                _cwho = _ota_resolve_heroine_id(aff[0])
                _cdelta = int(aff[1])
                _ctitle = aff[2] if len(aff) > 2 else None
                _csub = aff[3] if len(aff) > 3 else None
            elif isinstance(aff, _ep_builtins.dict):
                _cwho = _ota_resolve_heroine_id(aff.get("who", "shiori"))
                _cdelta = int(aff.get("delta", 1))
                _ctitle = aff.get("title")
                _csub = aff.get("subtitle")
            if _cwho:
                if not in_rb:
                    add_affection(_cwho, _cdelta, title=_ctitle, subtitle=_csub)
                elif _cwho in store.affection:
                    store.affection[_cwho] += _cdelta
                vm["aff_applied"][_cwho] = int(vm["aff_applied"].get(_cwho, 0)) + _cdelta
                vm["aff_ids"].append(c_aff_key)

        if chosen.get("goto") and chosen["goto"] in vm["label_index"] and parent_fr["is_root"]:
            parent_fr["pc"] = int(vm["label_index"][chosen["goto"]])

        sub_steps = chosen.get("steps") or []
        # 哪怕选项直接汇合也先落盘。恢复时空分支会自然出栈，不会退回菜单。
        root_sid = (step_id or choice_key) if parent_fr["is_root"] else parent_fr["root_step_id"]
        root_sc = max(1, int(vm["say_counter"])) if parent_fr["is_root"] else parent_fr["root_say_counter"]
        new_path = _RList(list(parent_fr["path"]) + [(cur_idx, p_idx)])
        first_sub_id = str(sub_steps[0].get("id") or "") if sub_steps else ""
        child_fr = _RDict({
            "path": new_path,
            "pc": 0,
            "is_root": False,
            "prefix_key": f"{choice_key}:{p_idx}/",
            "choice_key": choice_key,
            "option_idx": p_idx,
            "option_fp": chosen_fp,
            "cur_sub_pc": 0,
            "cur_sub_step_id": first_sub_id,
            "root_step_id": root_sid,
            "root_say_counter": root_sc,
        })
        frames.append(child_fr)
        _ota_vm_save_checkpoint(vm, ep_data, first_sub_id, 0, str(chosen.get("label") or "剧情分支"), flush_disk=True)

    def _ota_lookup_manifest_recap_lines(ep_id):
        try:
            for item in ota_get_catalog():
                if isinstance(item, _ep_builtins.dict) and item.get("id") == ep_id:
                    rl = item.get("recap_lines")
                    if isinstance(rl, _ep_builtins.list) and rl:
                        return list(rl)
            inst = (persistent.installed_episodes or {}).get(ep_id)
            if isinstance(inst, _ep_builtins.dict) and isinstance(inst.get("recap_lines"), _ep_builtins.list):
                return list(inst["recap_lines"])
        except Exception:
            pass
        return []

    def reader_resolve_resume(eid, saved):
        current = reader_content_id(eid)
        _, data = _ota_get_cached_episode(eid)
        if not data or eid in _reading.retired:
            return "", saved, "本集暂不可用，阅读位置已为你保留。"
        mapped, reason = _reader_content.rebind(saved, data)
        previous = saved.get("content_revision")
        if not reason or not previous or not _reading.shelf:
            return current, mapped, reason
        if previous != current and _reading.installed(eid, previous):
            _, old = ota_load_episode_data(eid, previous)
            if old:
                original, issue = _reader_content.rebind(saved, old)
                if not issue:
                    return previous, original, "本集已调整，继续使用你上次阅读的版本。"
        return "", saved, "新版暂时无法对应原选择，位置已保留。请检查后续更新。"

    def _ota_init_active_episode_session():
        """初始化当前追更集运行态（不向 store 写入整份剧本字典或设备绝对路径，杜绝存档膨胀与跨设备失效）。"""
        ep_id = str(getattr(store, "ota_active_ep_id", "") or "")
        init_resume = bool(getattr(store, "ota_resume_from_checkpoint", False))
        store.ota_resume_from_checkpoint = False
        if _reading.shelf:
            _reading.active_media = {k: _reading.media_index(k) for k in ("art", "voice")}
        if "ota_prefetch_next_episode" in globals() and not reader_previewing():
            try:
                ota_prefetch_next_episode(ep_id)
            except Exception:
                pass
        cp = None
        if init_resume:
            if reader_previewing() and _reading.db:
                cp = _reading.db.data["episodes"].get(ep_id, {}).get("legacy_replay")
            elif not reader_previewing():
                cp = ota_get_episode_checkpoint(ep_id)
        version = reader_content_id(ep_id)
        if cp and _reading.db:
            version, cp, reason = reader_resolve_resume(ep_id, cp)
            if reason:
                _reading.notice = reason
                renpy.notify(reason)
            if not version:
                store._ota_vm_active = False
                return None
        ep_dir, ep_data = _ota_reading_episode(ep_id, fresh=True, pin=version)
        pre_recap_args = None
        if ep_data and isinstance(ep_data.get("script"), _ep_builtins.list):
            store.current_chapter = ep_data.get("title", ep_id)
            steps = ep_data["script"]
            store.reader_episode_sha = version
            start_pc = _ota_locate_resume_pc(steps, cp) if cp else 0
            if not cp:
                rl = ep_data.get("recap_lines")
                if not (isinstance(rl, _ep_builtins.list) and len(rl) > 0):
                    rl = _ota_lookup_manifest_recap_lines(ep_id)
                if isinstance(rl, _ep_builtins.list) and len(rl) > 0:
                    pre_recap_args = (ep_data.get("title", ep_id), rl[:3])
            store._ota_vm = _ota_vm_create(
                ep_dir, ep_data, steps,
                start_pc=start_pc, track_root=True, saved_rec=cp,
            )
            store._ota_vm_active = True
        else:
            renpy.notify("未找到本地剧集文件，请先在「追更更新」中下载该集。")
        return pre_recap_args

    def _ota_sync_persistent_from_runtime_slot(is_after_load=False):
        """在逐句回退（rollback）或读档（after_load）后，将回滚恢复的槽位断点同步回 persistent.ota_progress，
        确保回退/读档后直接返回主菜单再点「继续」时精确停在回退后的那一句。"""
        try:
            if is_after_load:
                for _legacy_k in ("_ep_dir", "_ep_data", "_steps", "_pre_recap_args"):
                    if hasattr(store, _legacy_k):
                        try:
                            setattr(store, _legacy_k, None)
                        except Exception:
                            pass
            if not getattr(store, "ota_in_episode", False) or reader_previewing() or _reading.blocked:
                return
            ep_id = str(getattr(store, "ota_active_ep_id", "") or "")
            cp = getattr(store, "ota_slot_checkpoint", None)
            if not ep_id or not isinstance(cp, _ep_builtins.dict) or cp.get("id") != ep_id:
                return
            prog = dict(persistent.ota_progress or {})
            prev = prog.get(ep_id)
            if is_after_load and isinstance(prev, _ep_builtins.dict) and prev.get("completed"):
                # 已看完的剧集仅在玩家加载旧手动槽位并实际继续推进时再覆写进度，避免仅读档看一眼就冲掉已通关状态
                return
            if isinstance(prev, _ep_builtins.dict):
                same = (
                    prev.get("step_id") == cp.get("step_id")
                    and prev.get("idx") == cp.get("idx")
                    and prev.get("choice_history") == cp.get("choice_history")
                    and prev.get("branch_path") == cp.get("branch_path")
                    and prev.get("affection_applied") == cp.get("affection_applied")
                )
                if same:
                    return
            synced = dict(cp)
            synced["completed"] = False
            synced["updated_at"] = _ep_time.strftime("%Y-%m-%d %H:%M")
            synced["ts"] = _ep_time.time()
            if _reading.db:
                reader_record_episode(synced)
                return
            prog[ep_id] = synced
            persistent.ota_progress = prog
            persistent.ota_latest_checkpoint = dict(synced)
        except Exception:
            pass

    def _ota_rebind_saved_branches(vm):
        # 原生读档从上一条交互之后续行，不经过按集续播的路径展开。新版选项可能已换序。
        _, data = _ota_reading_episode(vm["ep_id"], fresh=True, pin=store.reader_episode_sha)
        steps = (data or {}).get("script") or []
        path = []
        for frame in vm["frames"][1:]:
            choice_pc, old_index = frame["path"][-1]
            if not 0 <= choice_pc < len(steps):
                break
            options = steps[choice_pc].get("options") or []
            index = _ota_resolve_choice_option_idx(options, old_index, frame.get("option_fp"))
            if index < 0:
                break
            path.append((choice_pc, index))
            frame["path"] = _RList(path)
            frame["option_idx"] = index
            vm["choice_history"][frame["choice_key"]] = index
            steps = options[index].get("steps") or []

    def _ota_on_after_load():
        if _reading.db:
            reader_set_mode(bool(getattr(store, "reader_preview", False)))
            source, _reading.load_info = _reading.load_info, None
            if not store.ota_in_episode:
                reader_loaded_main(source)
                _reading.restoring_main = True
            elif _reading.db.data["episodes"].get(store.ota_active_ep_id, {}).get("completed"):
                reader_set_mode(True)
        if store.ota_in_episode and store._ota_vm_active and store._ota_vm:
            _ota_rebind_saved_branches(store._ota_vm)
        _ota_sync_persistent_from_runtime_slot(is_after_load=True)

    def _ota_on_interact_rollback_check():
        if getattr(renpy.game, "after_rollback", False):
            _ota_sync_persistent_from_runtime_slot(is_after_load=False)

    if _ota_on_after_load not in config.after_load_callbacks:
        config.after_load_callbacks.append(_ota_on_after_load)
    if _ota_on_interact_rollback_check not in config.interact_callbacks:
        config.interact_callbacks.append(_ota_on_interact_rollback_check)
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
        choice_fps=None,
        branch_ctx=None,
        resume_branch_path=None,
    ):
        """同步执行接口（与原生 AST 循环共用同一套 _ota_vm 状态机，保持 100% 单元回归兼容）。"""
        vm = _ota_vm_create(
            ep_dir, ep_data, steps,
            label_index=label_index,
            start_pc=start_pc,
            track_root=track_root,
            saved_rec=saved_rec,
        )
        while True:
            ev = _ota_vm_next_interaction(
                vm=vm,
                ep_dir_override=ep_dir,
                ep_data_override=ep_data,
                root_steps_override=steps,
            )
            kind = ev[0]
            if kind == "say":
                renpy.say(_ota_get_character(ev[1]), ev[2])
            elif kind == "choice":
                picked = renpy.display_menu(ev[1])
                _ota_vm_complete_choice(
                    picked,
                    vm=vm,
                    ep_data_override=ep_data,
                    root_steps_override=steps,
                )
            elif kind == "pause":
                renpy.pause(ev[1], hard=False)
            else:
                return ev[1]

## ---------------------------------------------------------------------------
## 追更剧场专用片尾卡片界面（100% 纯中文 + 手机大字）
## ---------------------------------------------------------------------------
init python:
    import time as _reader_clock

    def reader_end_title(value):
        import re
        # 旧稿用周内集号。片尾统一由阅读目录显示总集号，不重复叠印周内标题。
        value = re.sub(r"^(?:第\s*\d+\s*集|W\d+\s*·\s*EP\.\d+)\s*[：:]\s*", "", value)
        return re.sub(r"\s*·\s*完\s*$", "", value)

    def reader_teaser_title(value):
        import re
        return re.sub(r"^下集预告\s*[｜|]\s*W\d+\s*·\s*EP\.\d+\s*", "下集预告  ", value)

    def reader_pause_card(details=None):
        renpy.set_screen_variable("_auto_allowed", False, screen="ota_episode_endcard")
        if details is None:
            persistent.reader_autoplay = False
        else:
            renpy.set_screen_variable("_details", details, screen="ota_episode_endcard")

    def reader_next_tick(eid):
        # 休眠、切后台或 UI 卡顿以后不能把过去的秒数折算成阅读时间。
        card = "ota_episode_endcard"
        if not renpy.get_screen(card):
            return
        def get(key):
            return renpy.get_screen_variable(key, screen=card)
        def put(key, value):
            renpy.set_screen_variable(key, value, screen=card)
        if not get("_auto_allowed") or not persistent.reader_autoplay:
            return
        now = _reader_clock.monotonic()
        target = reader_playlist_next(store.ota_active_ep_id)
        if (now - get("_tick") > 2.4 or not _reader_engine.game.interface.keyboard_focused
                or not target or target.get("id") != eid or not target["is_installed"]
                or target.get("missing_assets") or _reading.blocked or _reading.pending):
            put("_auto_allowed", False)
            return
        put("_tick", now)
        count = get("_seconds") - 1
        if count <= 0:
            put("_auto_allowed", False)
            return renpy.run(ota_next_episode_action(target))
        put("_seconds", count)

screen ota_episode_endcard(info):
    modal True
    zorder 180
    default _seconds = 6
    default _details = False
    default _auto_allowed = True
    default _tick = _reader_clock.monotonic()
    $ _ec_code = info.get("code") or (reader_number(info.get("ep_id")) if _reading.catalog else "第二季 · 特别篇")
    $ _ec_title = reader_end_title(info.get("title") or "本集完")
    $ _ec_preview = reader_previewing()
    $ _ec_status = (reader_preview_name()[:-1] + "结束") if _ec_preview else "本集完"
    $ _ec_plan = reader_home(True) if _reading.db else {}
    $ _ec_note = "试选的答案没有写进正式记录。" if _ec_preview else (reader_endnote(_ec_plan) if _ec_plan else "")
    $ _ec_sub = reader_teaser_title(info.get("subtitle") or "")
    $ _ec_teaser = info.get("teaser", "")
    $ _next_ep = reader_playlist_next(info.get("ep_id"))
    $ _can_play = bool(_next_ep and _next_ep.get("is_installed") and not _next_ep.get("missing_assets"))
    $ _counting = _auto_allowed and persistent.reader_autoplay and _can_play
    $ _height = 132 if renpy.mobile else 88
    if _counting:
        timer 1.0 repeat True modal True action Function(reader_next_tick, _next_ep["id"])
    add Solid("#091426D8")
    if persistent.fx_particles:
        add "shinkai_bokeh_field"

    frame:
        xalign 0.5
        yalign 0.5
        xsize 1160
        background Frame("gui/frame.png", 46, 46, 46, 46)
        padding (64, 54, 64, 50)

        vbox:
            xalign 0.5
            spacing 22

            text "[_ec_code]  ·  [_ec_status]" font gui.bold_text_font size 28 color "#9BD4FF" kerning 3 xalign 0.5
            text _ec_title substitute False font gui.title_text_font size 44 color "#FCEABC" xalign 0.5 xmaximum 1020 text_align 0.5 outlines [(2, "#0B162CD8", 0, 2)]

            if _ec_sub and not _counting:
                text _ec_sub substitute False font gui.bold_text_font size 28 color "#FFF8EE" xalign 0.5 xmaximum 1020 text_align 0.5


            if _ec_teaser and not _counting:
                frame:
                    background Solid("#0D1C36C8")
                    xsize 980
                    padding (32, 24, 32, 24)
                    xalign 0.5
                    if len(_ec_teaser) > 132 or _ec_teaser.count("\n") > 2:
                        viewport:
                            xsize 916
                            ysize 238
                            mousewheel True
                            draggable True
                            scrollbars "vertical"
                            text _ec_teaser font gui.text_font size 26 color "#D6EAFF" line_spacing 8 xmaximum 866 substitute False
                    else:
                        text _ec_teaser font gui.text_font size 26 color "#D6EAFF" line_spacing 8 xmaximum 916 substitute False

            if _ec_preview or (_ec_plan and not _next_ep):
                text _ec_note font gui.text_font size 26 color "#D6EAFF" xalign 0.5 xmaximum 980 text_align 0.5 substitute False
            null height 10
            if _ec_preview:
                textbutton reader_replay_back() style "ota_watch_btn" xsize 460 ysize _height xalign 0.5 action reader_go_back()
            elif _next_ep:
                $ _nxt_title = _next_ep.get("title") or _next_ep["id"]
                $ _nxt_label = "▶ 续看下一集" if _next_ep.get("has_checkpoint") else "▶ 立即连播下一集"
                if not _can_play:
                    $ _nxt_label = "↓ 下载美术后继续" if _next_ep.get("missing_assets") else "↓ 前往追更下载下一集"
                button:
                    style ("ota_watch_btn" if _can_play else "confirm_btn")
                    xsize 980
                    yminimum 88
                    ymaximum None
                    padding (32, 14, 32, 14)
                    xalign 0.5
                    activate_sound gui.sfx_confirm
                    if _can_play:
                        action ota_next_episode_action(_next_ep)
                    else:
                        action [SetVariable("ui_ota_tab", "assets" if _next_ep.get("missing_assets") else "episodes"),
                                SetVariable("ui_ota_month", ota_get_episode_month(_next_ep)[0]),
                                SetVariable("ui_ota_show_installed", True), ShowMenu("ota_theater")]
                    vbox:
                        xalign 0.5
                        yalign 0.5
                        spacing 4
                        text (_nxt_label + ("    ·    %d 秒后连播" % _seconds if _counting else "")) font gui.bold_text_font size 21 color ("#FCEABC" if _can_play else "#9ED6FF") xalign 0.5
                        text ("《" + _nxt_title + "》") font gui.bold_text_font size 27 color "#FFFDF8" xalign 0.5 text_align 0.5 xmaximum 910 substitute False
                hbox:
                    xalign 0.5
                    spacing 22
                    if _counting:
                        if _ec_sub or _ec_teaser:
                            button:
                                id "reader_read_teaser"
                                style "prefs_flat_tab"
                                xsize 292
                                ysize (92 if renpy.mobile else 58)
                                action Function(reader_pause_card, True)
                                text "查看下集预告" style "prefs_flat_tab_text" align (0.5, 0.5)
                        button:
                            id "reader_stop_autoplay"
                            style "prefs_flat_tab"
                            xsize 292
                            ysize (92 if renpy.mobile else 58)
                            action Function(reader_pause_card)
                            text "停止连播" style "prefs_flat_tab_text" align (0.5, 0.5)
                    textbutton _("返回主界面"):
                        style "prefs_flat_tab"
                        xsize 320
                        ysize (92 if renpy.mobile else 58)
                        activate_sound gui.sfx_cancel
                        action Return(("menu", None))
            else:
                $ _need_update = _ec_plan.get("action") in ("upgrade", "revoked", "missing")
                if _need_update:
                    textbutton "查看更新" style "ota_watch_btn" xalign 0.5 xsize 460 ysize _height action [SetVariable("ui_ota_tab", "system"), ShowMenu("ota_theater")]
                textbutton ("返回主界面" if _need_update else "返回主界面 · 期待下集更新"):
                    style "confirm_btn"
                    xsize 460
                    ysize (92 if renpy.mobile else 76)
                    xalign 0.5
                    activate_sound gui.sfx_cancel
                    action Return(("menu", None))

## ---------------------------------------------------------------------------
## 连续剧剧场主播放入口 Label
## ---------------------------------------------------------------------------
label play_ota_episode:
    $ store.ota_in_episode = True
    $ store.ota_slot_checkpoint = None
    $ store._ota_vm = None
    $ store._ota_vm_active = False
    $ store._ota_ev = None
    $ store._ota_pre_recap = None
    $ store._ota_end_info = None
    stop music fadeout 0.9
    $ play_ui_sfx("magic")
    scene expression Solid("#FFF8EE") with sunlight_fade
    $ renpy.pause(0.2, hard=False)

    $ store._ota_pre_recap = _ota_init_active_episode_session()

    if store._ota_pre_recap is not None:
        call screen ota_recap_card(title=store._ota_pre_recap[0], recap_lines=store._ota_pre_recap[1])
        $ store._ota_pre_recap = None

    ## 在进入剧集正文 AST 循环前建立硬回滚屏障，杜绝首句向上回滚重新弹出前情提要卡或闪白
    $ renpy.block_rollback()

    ## 原生 Ren'Py AST 循环：每句对白与每次选项均拥有独立 AST 检查点，100% 原生支持逐句/跨选项回滚、前滚与原生存档
    while store._ota_vm_active:
        $ store._ota_ev = _ota_vm_next_interaction()
        $ reader_guard_pause()
        if store._ota_ev[0] == "say":
            $ _ota_say_line(store._ota_ev[1], store._ota_ev[2])
        elif store._ota_ev[0] == "choice":
            $ store._ota_picked = renpy.display_menu(store._ota_ev[1])
            $ _ota_vm_complete_choice(store._ota_picked)
            $ reader_guard_pause()
        elif store._ota_ev[0] == "pause":
            $ renpy.pause(store._ota_ev[1], hard=False)
        else:
            $ store._ota_end_info = store._ota_ev[1]
            $ store._ota_vm_active = False

    $ store.ota_in_episode = store._ota_end_info is not None

    if store._ota_end_info is not None:
        $ renpy.block_rollback()
        $ play_ui_sfx("chime")
        call screen ota_episode_endcard(store._ota_end_info)
        if isinstance(_return, tuple) and len(_return) == 2 and _return[0] == "next" and _return[1]:
            if _reading.db and (reader_previewing() or reader_home(True).get("id") != _return[1] or reader_home(True)["action"] != "play"):
                $ store.ota_in_episode = False
                return
            $ reader_set_mode(False)
            $ store.ota_active_ep_id = _return[1]
            $ store.ota_resume_from_checkpoint = ota_get_episode_checkpoint(store.ota_active_ep_id) is not None
            jump play_ota_episode

    stop music fadeout 0.8
    $ store.ota_in_episode = False
    return
