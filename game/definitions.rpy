## ============================================================================
## 《汐见风铃与盛夏微光》 — 双语解析、全阵容角色、图像安全注册与契约辅助函数
## 100% 严格对齐 docs/ENGINE_CONTRACT.md
## ============================================================================

init -1 python:
    ## -----------------------------------------------------------------------
    ## 1. 双语显示核心解析引擎（按 "||" 拆分：前日文、后中文，无分隔符安全回退）
    ## -----------------------------------------------------------------------
    def split_bilingual(text):
        if text is None:
            return ("", "")
        s = str(text)
        if "||" in s:
            ja, zh = s.split("||", 1)
            return (ja.strip(), zh.strip())
        return (s, s)

    def get_text_by_mode(text, mode=None):
        m = mode or persistent.text_mode or "bilingual"
        ja, zh = split_bilingual(text)
        if m == "zh":
            return zh
        if m == "ja":
            return ja
        return (ja, zh)

    ## -----------------------------------------------------------------------
    ## 1.5 手机端护眼字体缩放引擎（支持 4 档实时调节，严格防超框）
    ## -----------------------------------------------------------------------
    FONT_SCALE_PRESETS = [
        ("偏小", 0.95),
        ("标准", 1.10),
        ("偏大", 1.25),
        ("超大", 1.40),
    ]

    def scaled_font(base_px, min_px=18, max_px=64):
        try:
            sc = float(persistent.font_scale or 1.15)
        except Exception:
            sc = 1.15
        sc = max(0.85, min(1.50, sc))
        return max(min_px, min(max_px, int(round(base_px * sc))))

    def fs(base_px, min_px=18, max_px=64):
        return scaled_font(base_px, min_px=min_px, max_px=max_px)

    def get_say_text_metrics():
        """返回 screen say 在当前 font_scale 下的双语/单语字号与行距（确保 1.40x 超大档在 256px 安全区内 0 裁切）。"""
        try:
            sc = float(persistent.font_scale or 1.15)
        except Exception:
            sc = 1.15
        bi_ja_sz = scaled_font(30, 22, 40)
        bi_zh_sz = scaled_font(25, 19, 33)
        mono_sz = scaled_font(33, 24, 46)
        bi_gap = 8 if sc < 1.30 else 3
        bi_ls = 6 if sc < 1.30 else 2
        mono_ls = 10 if sc < 1.30 else 6
        return (bi_ja_sz, bi_zh_sz, mono_sz, bi_gap, bi_ls, mono_ls)

    def get_font_scale_label():
        try:
            sc = float(persistent.font_scale or 1.15)
        except Exception:
            sc = 1.15
        pct = int(round(sc * 100))
        if sc <= 1.00:
            tier = "偏小"
        elif sc <= 1.16:
            tier = "标准"
        elif sc <= 1.32:
            tier = "偏大"
        else:
            tier = "超大"
        return f"{tier} · {pct}%"

    def is_font_preset_selected(val):
        try:
            sc = float(persistent.font_scale or 1.15)
        except Exception:
            sc = 1.15
        # 默认 1.15 高亮归入「标准」(1.10) 或最接近档位
        nearest = min(FONT_SCALE_PRESETS, key=lambda item: abs(item[1] - sc))[1]
        return abs(nearest - float(val)) < 0.01

    ## -----------------------------------------------------------------------
    ## 2. 全角色元数据（4 女主 + 男主 + 4 配角，完全对齐 ENGINE_CONTRACT 第 2 节）
    ## -----------------------------------------------------------------------
    HEROINE_META = {
        "hina": {
            "ja": "日向 陽菜",
            "zh": "日向 阳菜",
            "name": "日向 阳菜",
            "color": "#FF9F45",
            "badge": "gui/textbox/badge_hina.png",
        },
        "shiori": {
            "ja": "白露 栞",
            "zh": "白露 栞",
            "name": "白露 栞",
            "color": "#5CC8FF",
            "badge": "gui/textbox/badge_shiori.png",
        },
        "honoka": {
            "ja": "浅羽 穂花",
            "zh": "浅羽 穗花",
            "name": "浅羽 穗花",
            "color": "#FFB3C6",
            "badge": "gui/textbox/badge_honoka.png",
        },
        "rion": {
            "ja": "星野 凛音",
            "zh": "星野 凛音",
            "name": "星野 凛音",
            "color": "#8E9BFF",
            "badge": "gui/textbox/badge_rion.png",
        },
    }

    SPEAKER_ID_LOOKUP = {
        "日向 阳菜": "hina", "日向 陽菜": "hina", "日向阳菜": "hina", "日向陽菜": "hina",
        "白露 栞": "shiori", "白露栞": "shiori",
        "浅羽 穗花": "honoka", "浅羽 穂花": "honoka", "浅羽穗花": "honoka", "浅羽穂花": "honoka",
        "星野 凛音": "rion", "星野凛音": "rion",
        "夏川 晴真": "haruma", "夏川晴真": "haruma",
        "藤堂 拓海": "takumi",
        "橘 琴叶": "kotoha", "橘 琴葉": "kotoha",
        "海原 宗介": "sosuke",
        "波子（白猫）": "ramune", "ラムネ": "ramune",
        "雾岛朔": "saku", "雾岛 朔": "saku", "霧島朔": "saku", "霧島 朔": "saku",
        "青年": "saku_unknown",
        "神崎凪纱": "nagisa", "神崎 凪纱": "nagisa", "神崎凪紗": "nagisa", "神崎 凪紗": "nagisa",
        "日向美咲": "misaki", "日向 美咲": "misaki",
        "邻座男生": "classmate_a", "隣の席の男子": "classmate_a",
        "隔壁班女生": "classmate_b", "隣クラスの女子": "classmate_b",
        "C班排球男生": "c_boy", "C組バレー部男子": "c_boy", "Ｃ組バレー部男子": "c_boy",
        "隔壁班女生甲": "neighbor_girl_a", "隣クラスの女子A": "neighbor_girl_a", "隣クラスの女子Ａ": "neighbor_girl_a",
        "隔壁班女生乙": "neighbor_girl_b", "隣クラスの女子B": "neighbor_girl_b", "隣クラスの女子Ｂ": "neighbor_girl_b",
        "体育老师裁判": "referee", "体育教師": "referee",
    }

    SPEAKER_BILINGUAL_TEXT = {
        "hina": ("日向 陽菜", "日向 阳菜"),
        "shiori": ("白露 栞", "白露 栞"),
        "honoka": ("浅羽 穂花", "浅羽 穗花"),
        "rion": ("星野 凛音", "星野 凛音"),
        "haruma": ("夏川 晴真", "夏川 晴真"),
        "takumi": ("藤堂 拓海", "藤堂 拓海"),
        "kotoha": ("橘 琴葉", "橘 琴叶"),
        "sosuke": ("海原 宗介", "海原 宗介"),
        "ramune": ("ラムネ", "波子（白猫）"),
        "saku": ("霧島 朔", "雾岛朔"),
        "saku_unknown": ("青年", "青年"),
        "nagisa": ("神崎凪紗", "神崎凪纱"),
        "misaki": ("日向美咲", "日向美咲"),
        "classmate_a": ("隣の席の男子", "邻座男生"),
        "classmate_b": ("隣クラスの女子", "隔壁班女生"),
        "c_boy": ("C組バレー部男子", "C班排球男生"),
        "neighbor_girl_a": ("隣クラスの女子A", "隔壁班女生甲"),
        "neighbor_girl_b": ("隣クラスの女子B", "隔壁班女生乙"),
        "referee": ("体育教師", "体育老师裁判"),
    }

    def _resolve_speaker_id(who):
        if not who:
            return None
        w = str(who).strip()
        if w in SPEAKER_ID_LOOKUP:
            return SPEAKER_ID_LOOKUP[w]
        if "||" in w:
            ja, zh = split_bilingual(w)
            return SPEAKER_ID_LOOKUP.get(ja) or SPEAKER_ID_LOOKUP.get(zh)
        return None

    def get_speaker_badge(who):
        sid = _resolve_speaker_id(who)
        if sid in ("hina", "shiori", "honoka", "rion"):
            return f"gui/textbox/badge_{sid}.png"
        return "gui/textbox/badge_default.png"

    def get_speaker_name_image(who, mode=None):
        sid = _resolve_speaker_id(who)
        if sid not in ("hina", "shiori", "honoka", "rion", "haruma"):
            return None
        m = mode or persistent.text_mode or "bilingual"
        prefix = "bi" if m == "bilingual" else ("ja" if m == "ja" else "zh")
        path = f"gui/textbox/name_{prefix}_{sid}.png"
        if renpy.loadable(path):
            return path
        return None

    def get_speaker_display_name(who, mode=None):
        if not who:
            return ""
        m = mode or persistent.text_mode or "bilingual"
        sid = _resolve_speaker_id(who)
        if sid and sid in SPEAKER_BILINGUAL_TEXT:
            ja, zh = SPEAKER_BILINGUAL_TEXT[sid]
            if m == "ja":
                return ja
            if m == "zh":
                return zh
            return f"{ja} / {zh}" if ja != zh else ja
        ja, zh = split_bilingual(who)
        if m == "ja":
            return ja
        if m == "zh":
            return zh
        return f"{ja} / {zh}" if ja != zh else ja

    SPEAKER_ACCENT_COLORS = {
        "hina": "#FF9F45",    # 暖橘向日葵
        "shiori": "#5CC8FF",  # 琉璃冰蓝
        "honoka": "#FFB3C6",  # 温柔樱粉
        "rion": "#8E9BFF",    # 银蓝星紫
        "haruma": "#7ED6DF",  # 海风晴青
        "saku": "#6B8E78",    # 橄榄书卷绿
        "saku_unknown": "#6B8E78",  # 橄榄书卷绿
        "nagisa": "#5B7399",  # 冷靛蓝
        "misaki": "#F2B880",  # 暖栗蜜柑色
    }

    def get_speaker_accent_color(who):
        """根据角色 ID 或中/日文显示名返回专属主题色（未知/配角回退暖香槟金）。"""
        if not who:
            return "#FCEABC"
        sid = _resolve_speaker_id(who)
        if sid in SPEAKER_ACCENT_COLORS:
            return SPEAKER_ACCENT_COLORS[sid]
        w = str(who).strip()
        wl = w.lower()
        if "misaki" in wl or "美咲" in w:
            return "#F2B880"
        if "hina" in wl or "日向" in w or "阳菜" in w or "陽菜" in w:
            return "#FF9F45"
        if "shiori" in wl or "白露" in w or "栞" in w:
            return "#5CC8FF"
        if "honoka" in wl or "浅羽" in w or "穗花" in w or "穂花" in w:
            return "#FFB3C6"
        if "rion" in wl or "星野" in w or "凛音" in w or "凜音" in w:
            return "#8E9BFF"
        if "haruma" in wl or "夏川" in w or "晴真" in w:
            return "#7ED6DF"
        if "saku" in wl or "雾岛" in w or "霧島" in w:
            return "#6B8E78"
        if "nagisa" in wl or "神崎" in w or "凪纱" in w or "凪紗" in w:
            return "#5B7399"
        return "#FCEABC"

    def _has_leading_quote(s):
        """检测对话文本去首空白后是否以日系/中文左引号开头，用于光学悬挂排版。"""
        if not s:
            return False
        t = str(s).lstrip()
        return bool(t) and t[0] in ("「", "『", "（", "“")

    ## -----------------------------------------------------------------------
    ## 3. ENGINE_CONTRACT 第 6 节标准全局辅助函数（100% 纯中文 + 自动检查点）
    ## -----------------------------------------------------------------------
    _WEATHER_MAP = {
        "晴": "晴 · 海风微暖",
        "多云": "多云 · 夏云轻卷",
        "黄昏": "黄昏 · 橘海微光",
        "夕阳": "夕阳 · 晚风温柔",
        "骤雨": "骤雨 · 檐下听雨",
        "雨": "雨 · 玻璃水珠",
        "雨后": "雨后 · 晴空虹影",
        "星夜": "星夜 · 银河微明",
        "夏夜": "夏夜 · 祭典灯火",
    }

    def set_scene_meta(date_num, location, weather="晴"):
        store.current_date_num = str(date_num)
        store.current_location = str(location)
        w_zh = str(weather)
        store.current_weather = w_zh
        store.current_date = _WEATHER_MAP.get(w_zh, f"{w_zh} · 汐见海风")
        store.show_hud_ribbon = True
        if "save_latest_checkpoint" in globals():
            save_latest_checkpoint(f"{store.current_date_num} · {store.current_location}")

    def add_affection(heroine_id, delta=1, title=None, subtitle=None):
        if heroine_id in store.affection:
            store.affection[heroine_id] += delta
        meta = HEROINE_META.get(heroine_id, {})
        who_zh = meta.get("zh", "心意")
        sign = "+" if delta >= 0 else ""
        if title is None:
            store._toast_title = f"风铃轻响 · {who_zh} {sign}{delta}"
        else:
            store._toast_title = str(title)
        if subtitle is None:
            store._toast_sub = "「好像听见了盛夏里，只属于两个人的清音。」"
        else:
            store._toast_sub = str(subtitle)
        store._toast_badge = meta.get("badge", "gui/textbox/badge_shiori.png")
        play_ui_sfx("notify")
        renpy.show_screen("affection_toast")
        if "save_latest_checkpoint" in globals():
            save_latest_checkpoint(store._toast_title)

    def unlock_cg(cg_id):
        if persistent.unlocked_cgs is None:
            persistent.unlocked_cgs = set()
        persistent.unlocked_cgs.add(cg_id)

    def unlock_bgm(bgm_id):
        if persistent.unlocked_bgm is None:
            persistent.unlocked_bgm = set()
        persistent.unlocked_bgm.add(bgm_id)

    def all_routes_cleared():
        return bool(
            persistent.clear_hina
            and persistent.clear_shiori
            and persistent.clear_honoka
            and persistent.clear_rion
        )

    ## -----------------------------------------------------------------------
    ## 4. 设置页双语实时打字预览器（置于 init python 块，遵循 galgame 规范）
    ## -----------------------------------------------------------------------
    store.preview_pos = 0
    store.preview_sample_raw = (
        "「潮風が坂道を吹き抜けるたび、ガラス風鈴が想いを鳴らしてくれるの。」"
        "||「每当海风吹过汐见坡道，檐下的琉璃风铃就会替心愿轻轻作响哦。」"
    )

    def update_preview_pos():
        cps = preferences.text_cps
        ja, zh = split_bilingual(store.preview_sample_raw)
        max_len = max(len(ja), len(zh))
        if cps <= 0:
            store.preview_pos = max_len
        else:
            step = max(1, int(cps * 0.08))
            store.preview_pos += step
            if store.preview_pos > max_len + 14:
                store.preview_pos = 0

    def reset_preview_pos():
        store.preview_pos = 0

    store._audition_idx = 0
    _AUDITION_CYCLE = [
        ("audio/sfx/sfx_windchime_soft.ogg", "轻柔琉璃风铃"),
        ("audio/sfx/sfx_windchime_magic.ogg", "心响琉璃共鸣"),
        ("audio/sfx/sfx_ui_notify.ogg", "好感微光轻响"),
        ("audio/sfx/sfx_door_chime.ogg", "花房玻璃门铃"),
    ]

    def audition_ui_or_voice():
        path, label = _AUDITION_CYCLE[store._audition_idx % len(_AUDITION_CYCLE)]
        store._audition_idx = (store._audition_idx + 1) % len(_AUDITION_CYCLE)
        if renpy.loadable(path):
            renpy.sound.play(path)
            renpy.notify(f"♪ 正在试听：{label}")
            return
        renpy.notify("风铃试听音将在音频资产入库后自动生效")

    def get_main_menu_continue_action():
        """续写夏风：优先直达最新自动检查点（1-1 槽位或更近的追更剧集断点），兜底回退官方 Continue()。"""
        latest_ota = persistent.ota_latest_checkpoint if isinstance(persistent.ota_latest_checkpoint, dict) else None
        ota_ts = float(latest_ota.get("ts", 0.0)) if latest_ota else 0.0
        main_ts = float(persistent.main_checkpoint_time or 0.0)
        if latest_ota and latest_ota.get("id") and not latest_ota.get("completed"):
            ep_id = latest_ota["id"]
            if "ota_get_installed_info" in globals() and ota_get_installed_info(ep_id):
                if ota_ts >= main_ts or not renpy.can_load("1-1"):
                    return [
                        SetField(store, "ota_active_ep_id", ep_id),
                        SetField(store, "ota_resume_from_checkpoint", True),
                        Start("play_ota_episode"),
                    ]
        if renpy.can_load("1-1"):
            return FileLoad(1, page="1", confirm=False)
        return Continue()

    def get_now_playing_bgm_title():
        playing = renpy.music.get_playing(channel="music")
        if not playing:
            return "当前未播放音乐"
        for tid, tname, tdesc, tfile in MUSIC_ROOM_TRACKS:
            if tfile and (playing == tfile or playing.endswith(tfile)):
                return f"{tname}  ·  {tdesc}"
        return "盛夏原声播放中"

    def set_night_eye_care(level):
        """切换睡前柔光护眼遮罩（0=关闭 / 1=暖光护眼 / 2=深夜降亮），返回 None。"""
        lvl = int(level) if level in (0, 1, 2) else 0
        persistent.night_eye_care = lvl
        try:
            renpy.save_persistent()
        except Exception:
            pass
        labels = {0: "已关闭睡前护眼遮罩", 1: "已开启「暖光护眼」柔和滤镜", 2: "已开启「深夜降亮」低亮度护眼"}
        renpy.notify(labels.get(lvl, "已更新护眼模式"))
        renpy.restart_interaction()
        return None

    def set_music_sleep_timer(minutes):
        """设置风铃音盒睡眠定时（0=关闭 / 15 / 30 分钟），保存截止时间戳由全局常驻叠层触发，切页不失效。"""
        import time as _mst_time
        mins = int(minutes) if int(minutes or 0) in (0, 15, 30) else 0
        store.music_sleep_minutes = mins
        if mins > 0:
            store.music_sleep_deadline = _mst_time.time() + (mins * 60.0)
            renpy.notify(f"已设定音乐盒睡眠定时：{mins} 分钟后温柔淡出停止（切换页面仍有效）")
        else:
            store.music_sleep_deadline = 0.0
            renpy.notify("已关闭音乐盒睡眠定时")
        renpy.restart_interaction()
        return None

    def get_music_sleep_remaining_minutes():
        """返回距离睡眠定时淡出的剩余分钟数（向上取整，未开启返回 0）。"""
        import time as _mst_time
        deadline = float(getattr(store, "music_sleep_deadline", 0.0) or 0.0)
        if deadline <= 0.0:
            return 0
        rem_sec = deadline - _mst_time.time()
        if rem_sec <= 0.0:
            return 0
        return max(1, int((rem_sec + 59.999) // 60))

    def check_music_sleep_timer():
        """由全局常驻叠层定时轮询：到点后自动淡出音乐并清零定时器，返回 None。"""
        import time as _mst_time
        deadline = float(getattr(store, "music_sleep_deadline", 0.0) or 0.0)
        if deadline > 0.0 and _mst_time.time() >= deadline:
            trigger_music_sleep_fadeout()
        return None

    def trigger_music_sleep_fadeout():
        """睡眠定时到点自动淡出音乐并清零定时器，返回 None。"""
        store.music_sleep_minutes = 0
        store.music_sleep_deadline = 0.0
        renpy.music.stop(channel="music", fadeout=4.0)
        renpy.notify("睡眠定时已到，风铃旋律正在温柔淡出，晚安～")
        renpy.restart_interaction()
        return None

    def save_favorite_quote(who_name, text_raw):
        """收藏当前双语/纯中文心动台词至「汐见手账 · 心动摘录」（去重，最多 200 条），返回 None。"""
        raw = str(text_raw or "").strip()
        if not raw:
            renpy.notify("当前暂无可摘录的对白")
            return None
        who_s = str(who_name or "").strip() or "旁白"
        ja_part, zh_part = split_bilingual(raw)
        items = list(persistent.favorite_quotes or [])
        for rec in items:
            if isinstance(rec, dict) and rec.get("raw") == raw and rec.get("who") == who_s:
                renpy.notify("这句心动台词已在「汐见手账 · 心动摘录」里啦")
                return None
        import time as _fq_time
        items.insert(0, {
            "who": who_s,
            "raw": raw,
            "ja": ja_part,
            "zh": zh_part,
            "saved_at": _fq_time.strftime("%Y-%m-%d %H:%M"),
            "chapter": str(getattr(store, "current_chapter", "") or "汐见时光"),
        })
        if len(items) > 200:
            items = items[:200]
        persistent.favorite_quotes = items
        try:
            renpy.save_persistent()
        except Exception:
            pass
        play_ui_sfx("page")
        renpy.notify("已收进汐见手账 · 心动摘录")
        return None

    def delete_favorite_quote(idx):
        """从「汐见手账 · 心动摘录」删除指定索引的摘录，返回 None。"""
        items = list(persistent.favorite_quotes or [])
        try:
            i = int(idx)
            if 0 <= i < len(items):
                items.pop(i)
                persistent.favorite_quotes = items
                try:
                    renpy.save_persistent()
                except Exception:
                    pass
                renpy.notify("已移除该条心动摘录")
                renpy.restart_interaction()
        except Exception:
            pass
        return None

## ---------------------------------------------------------------------------
## 5. 全资产优雅自动注册（109 张美术：40 背景 + 56 透明立绘 + 13 CG）
##    真图落盘即无缝启用，未到位前安全降级至最相近场景不崩溃
## ---------------------------------------------------------------------------
init 2 python:
    def hp_resolve_asset(rel_path, fallback=None):
        """确保热补丁覆盖目录已挂载至 searchpath，并通过 renpy.loadable 返回安全可加载的相对路径（绝不返回不可加载的 OS 绝对路径）。"""
        norm_rel = str(rel_path or "").replace("\\", "/").lstrip("/")
        if not norm_rel:
            return fallback
        try:
            mounter = globals().get("ota_mount_hotpatch_searchpath")
            if callable(mounter):
                mounter()
        except Exception:
            pass
        if renpy.loadable(norm_rel):
            return norm_rel
        if fallback:
            if isinstance(fallback, _mig_builtins.str):
                norm_fb = fallback.replace("\\", "/").lstrip("/")
                if renpy.loadable(norm_fb):
                    return norm_fb
                return None
            return fallback
        return None

    def _resolve_image_asset(base_no_ext, fallback=None):
        """优先加载轻量高画质 .webp（含热补丁目录覆写），并保留 .png 自动回退与安全兜底，彻底杜绝缺图报错。"""
        for ext in (".webp", ".png"):
            cand = base_no_ext + ext
            resolved = hp_resolve_asset(cand)
            if resolved:
                return resolved
        if fallback and not fallback.endswith((".webp", ".png", ".jpg", ".jpeg")):
            for ext in (".webp", ".png"):
                cand = fallback + ext
                resolved = hp_resolve_asset(cand)
                if resolved:
                    return resolved
            return hp_resolve_asset("gui/main_menu_bg.png") or Solid("#000000")
        if fallback and isinstance(fallback, _mig_builtins.str):
            return hp_resolve_asset(fallback) or Solid("#000000")
        return fallback or Solid("#000000")

    _BG_CONTRACT = [
        ("title_seabreeze", "images/bg/bg_title_seabreeze", "gui/main_menu_bg.png"),
        ("slope_day", "images/bg/bg_slope_day", "gui/main_menu_bg.png"),
        ("slope_dusk", "images/bg/bg_slope_dusk", "gui/main_menu_bg.png"),
        ("conservatory_day", "images/bg/bg_conservatory_day", "gui/main_menu_bg.png"),
        ("conservatory_dusk", "images/bg/bg_conservatory_dusk", "gui/main_menu_bg.png"),
        ("conservatory_night", "images/bg/bg_conservatory_night", "gui/game_menu_bg.png"),
        ("classroom_day", "images/bg/bg_classroom_day", "gui/main_menu_bg.png"),
        ("rooftop_day", "images/bg/bg_rooftop_day", "gui/main_menu_bg.png"),
        ("shopping_street_day", "images/bg/bg_shopping_street_day", "gui/main_menu_bg.png"),
        ("flower_terrace_day", "images/bg/bg_flower_terrace_day", "gui/main_menu_bg.png"),
        ("station_rain", "images/bg/bg_station_rain", "gui/game_menu_bg.png"),
        ("festival_night", "images/bg/bg_festival_night", "gui/game_menu_bg.png"),
        ("lighthouse_dusk", "images/bg/bg_lighthouse_dusk", "gui/main_menu_bg.png"),
        ("tram_interior", "images/bg/bg_tram_interior", "gui/main_menu_bg.png"),
        ("cafe_day", "images/bg/bg_cafe_day", "gui/main_menu_bg.png"),
        ("cafe_dusk", "images/bg/bg_cafe_dusk", "gui/main_menu_bg.png"),
        ("beach_day", "images/bg/bg_beach_day", "gui/main_menu_bg.png"),
        ("beach_night", "images/bg/bg_beach_night", "gui/game_menu_bg.png"),
        ("corridor_dusk", "images/bg/bg_corridor_dusk", "gui/main_menu_bg.png"),
        ("workshop_night", "images/bg/bg_workshop_night", "gui/game_menu_bg.png"),
        ## 20 张日系校园扩展场景（含专属开机空镜，未下载扩展包时自动平滑降级至最相近本体场景）
        ("library_day", "images/bg/bg_library_day", "images/bg/bg_conservatory_day"),
        ("library_dusk", "images/bg/bg_library_dusk", "images/bg/bg_conservatory_dusk"),
        ("library_rain", "images/bg/bg_library_rain", "images/bg/bg_conservatory_day"),
        ("library_night_lamp", "images/bg/bg_library_night_lamp", "images/bg/bg_conservatory_night"),
        ("classroom_dusk", "images/bg/bg_classroom_dusk", "images/bg/bg_classroom_day"),
        ("tram_dusk", "images/bg/bg_tram_dusk", "images/bg/bg_tram_interior"),
        ("old_stairs_dusk", "images/bg/bg_old_stairs_dusk", "images/bg/bg_corridor_dusk"),
        ("splash_windchime_dawn", "images/bg/bg_splash_windchime_dawn", "images/bg/bg_slope_day"),
        ("school_gate_morning", "images/bg/bg_school_gate_morning", "images/bg/bg_slope_day"),
        ("corridor_sea_day", "images/bg/bg_corridor_sea_day", "images/bg/bg_corridor_dusk"),
        ("courtyard_fountain", "images/bg/bg_courtyard_fountain", "images/bg/bg_flower_terrace_day"),
        ("music_room_dusk", "images/bg/bg_music_room_dusk", "images/bg/bg_classroom_day"),
        ("infirmary_afternoon", "images/bg/bg_infirmary_afternoon", "images/bg/bg_classroom_day"),
        ("track_field_dusk", "images/bg/bg_track_field_dusk", "images/bg/bg_slope_dusk"),
        ("rooftop_dusk", "images/bg/bg_rooftop_dusk", "images/bg/bg_rooftop_day"),
        ("cafe_reading_booth", "images/bg/bg_cafe_reading_booth", "images/bg/bg_cafe_dusk"),
        ("old_bookstore_day", "images/bg/bg_old_bookstore_day", "images/bg/bg_conservatory_day"),
        ("cosmos_path_dusk", "images/bg/bg_cosmos_path_dusk", "images/bg/bg_slope_dusk"),
        ("shrine_autumn_dusk", "images/bg/bg_shrine_autumn_dusk", "images/bg/bg_slope_dusk"),
        ("station_platform_dusk", "images/bg/bg_station_platform_dusk", "images/bg/bg_station_rain"),
        ("gymnasium_day", "images/bg/bg_gymnasium_day", "images/bg/bg_classroom_day"),
    ]
    for tag, base_p, fb_p in _BG_CONTRACT:
        src = _resolve_image_asset(base_p, fb_p)
        renpy.image(("bg", tag), Transform(src, fit="cover", xsize=1920, ysize=1080, xalign=0.5, yalign=0.5))

    _CG_CONTRACT = [
        ("common_opening", "images/cg/cg_common_opening"),
        ("common_tram", "images/cg/cg_common_tram"),
        ("common_rain", "images/cg/cg_common_rain"),
        ("common_festival", "images/cg/cg_common_festival"),
        ("hina_sunflower", "images/cg/cg_hina_sunflower"),
        ("hina_confession", "images/cg/cg_hina_confession"),
        ("shiori_repair", "images/cg/cg_shiori_repair"),
        ("shiori_resonance", "images/cg/cg_shiori_resonance"),
        ("honoka_dessert", "images/cg/cg_honoka_dessert"),
        ("honoka_flowers", "images/cg/cg_honoka_flowers"),
        ("rion_flute", "images/cg/cg_rion_flute"),
        ("rion_starlight", "images/cg/cg_rion_starlight"),
        ("true_epilogue", "images/cg/cg_true_epilogue"),
    ]
    for tag, base_p in _CG_CONTRACT:
        src = _resolve_image_asset(base_p, "gui/main_menu_bg.png")
        renpy.image(("cg", tag), Transform(src, fit="cover", xsize=1920, ysize=1080, xalign=0.5, yalign=0.5))

    for cid in ("hina", "shiori", "honoka", "rion"):
        for expr in ("neutral", "smile", "happy", "blush", "surprised", "sad"):
            real_p = _resolve_image_asset(f"images/sprites/{cid}_{expr}", None)
            if real_p:
                renpy.image((cid, expr), Transform(real_p, zoom=0.68))
            else:
                renpy.image((cid, expr), Null(width=696, height=1044))

    ## 32 张四女主角色专属多版本微表情透明立绘（未下载扩展包/未落盘时平滑回退到对应基础表情）
    _SPRITE_EXPANSION_CONTRACT = {
        "hina": [
            ("smile_soft", "smile"),
            ("happy_wink", "happy"),
            ("blush_fluster", "blush"),
            ("blush_pout", "blush"),
            ("surprised_sparkle", "surprised"),
            ("sleepy_yawn", "neutral"),
            ("serious_focus", "neutral"),
            ("teasing_grin", "happy"),
        ],
        "shiori": [
            ("smile_closed", "smile"),
            ("happy_gentle", "happy"),
            ("blush_whisper", "blush"),
            ("blush_avert", "blush"),
            ("surprised_blink", "surprised"),
            ("sleepy_doze", "neutral"),
            ("thinking_read", "neutral"),
            ("deadpan_tease", "neutral"),
        ],
        "honoka": [
            ("smile_sweet", "smile"),
            ("happy_beam", "happy"),
            ("blush_shy", "blush"),
            ("blush_cover", "blush"),
            ("surprised_fluster", "surprised"),
            ("sad_teary", "sad"),
            ("thinking_note", "neutral"),
            ("cheer_encourage", "happy"),
        ],
        "rion": [
            ("smile_dere", "smile"),
            ("happy_proud", "happy"),
            ("blush_tsun", "blush"),
            ("blush_melting", "blush"),
            ("surprised_stiff", "surprised"),
            ("pout_strict", "blush"),
            ("thinking_focus", "neutral"),
            ("sleepy_soft", "neutral"),
        ],
    }
    for cid, expr_pairs in _SPRITE_EXPANSION_CONTRACT.items():
        for expr, fb_expr in expr_pairs:
            real_p = _resolve_image_asset(f"images/sprites/{cid}_{expr}", None)
            if not real_p:
                real_p = _resolve_image_asset(f"images/sprites/{cid}_{fb_expr}", None)
            if not real_p:
                real_p = _resolve_image_asset(f"images/sprites/{cid}_neutral", None)
            if real_p:
                renpy.image((cid, expr), Transform(real_p, zoom=0.68))
            else:
                renpy.image((cid, expr), Null(width=696, height=1044))

    ## 自动注册本体已落盘的配角透明立绘（雾岛朔 / 神崎凪纱 / 日向美咲 / 橘琴叶 / 藤堂拓海 / 海原宗介 / 白猫波子）
    _SIDE_SPRITE_CONTRACT = {
        "saku": ("default_gentle", ["default_gentle", "smile_warm", "surprised_mild", "thinking_glasses"]),
        "nagisa": ("default_cool", ["default_cool", "off_glasses_fluster", "slight_nod", "strict_data", "surprised_blink"]),
        "misaki": ("default_warm", ["default_warm", "teasing_smile", "thankful_gentle"]),
        "kotoha": ("default_bright", ["default_bright", "happy_scoop"]),
        "takumi": ("default_grin", ["default_grin"]),
        "sosuke": ("default_gentle", ["default_gentle"]),
        "ramune": ("default_cute", ["default_cute"]),
    }
    for _scid, (_sdef, _sexprs) in _SIDE_SPRITE_CONTRACT.items():
        _sdef_p = _resolve_image_asset(f"images/sprites/{_scid}_{_sdef}", None)
        for _sexpr in _sexprs:
            _sp = _resolve_image_asset(f"images/sprites/{_scid}_{_sexpr}", None) or _sdef_p
            if _sp:
                renpy.image((_scid, _sexpr), Transform(_sp, zoom=0.68))
        if _sdef_p and not renpy.has_image((_scid, "neutral"), exact=True):
            renpy.image((_scid, "neutral"), Transform(_sdef_p, zoom=0.68))
    if renpy.has_image(("nagisa", "off_glasses_fluster"), exact=True):
        renpy.image(("nagisa", "off_glasses_reading"), "nagisa off_glasses_fluster")

## ---------------------------------------------------------------------------
## 6. 持久化偏好、通关旗标、好感度与场景状态变量
## ---------------------------------------------------------------------------

default persistent.save_schema = 0
define CURRENT_SAVE_SCHEMA = 4

default persistent.text_mode = "bilingual"
default persistent.font_scale = 1.15
default persistent.mobile_fill_screen = False
default persistent.mobile_pillarbox_style = "ocean"
default persistent.fx_particles = True

default persistent.hotpatch_version = ""
default persistent.hotpatch_pending_verify = False
default persistent.hotpatch_boot_attempts = 0
default persistent.hotpatch_installed_files = []

default persistent.clear_hina = False
default persistent.clear_shiori = False
default persistent.clear_honoka = False
default persistent.clear_rion = False
default persistent.seen_true_epilogue = False

default persistent.unlocked_cgs = set()
default persistent.unlocked_bgm = set()

## 追更剧场在线更新状态、自动检查点与考研陪伴日签偏好
default persistent.installed_episodes = {}
default persistent.ota_progress = {}
default persistent.ota_checkpoints = {}
default persistent.ota_latest_checkpoint = None
default persistent.main_checkpoint_time = 0.0
default persistent.main_checkpoint_label = ""
default persistent.show_kaoyan_note = True
default persistent.ota_last_check = ""
default persistent.ota_latest_manifest = None
default persistent.ota_route_mode = "auto"
default persistent.ota_auto_download_episodes = True
default persistent.ota_wifi_only = True
default persistent.installed_voice_packs = {}
default persistent.installed_asset_packs = {}
default persistent.night_eye_care = 0
default persistent.favorite_quotes = []
default persistent.unlocked_journal_stamps = None
default persistent.unlocked_journal_bookmarks = None

default music_sleep_minutes = 0
default music_sleep_deadline = 0.0
default shiomi_last_say_who = ""
default shiomi_last_say_what = ""
default ui_pref_tab = "text"
default ui_journal_tab = "stamps"
default ui_ota_tab = "episodes"
default ui_ota_month = "all"
default ui_ota_show_installed = False

default affection = {
    "hina": 0,
    "shiori": 0,
    "honoka": 0,
    "rion": 0,
}

default active_route = None
default current_chapter = "序章 · 汐见海风"
default current_location = "汐见町 · 临海电车坡道"
default current_date_num = "08.15"
default current_weather = "晴"
default current_date = "晴 · 海风微暖"
default show_hud_ribbon = True

default _toast_title = "风铃轻响 · 心意微光 +1"
default _toast_sub = "「好像听见了盛夏里，只属于两个人的清音。」"
default _toast_badge = "gui/textbox/badge_shiori.png"

## 鉴赏室（完整 13 张核心事件 CG；优先 WebP 自动回退 PNG）
define GALLERY_SLOTS = [
    ("cg_common_opening", "古风铃无风自鸣", "images/cg/cg_common_opening"),
    ("cg_common_tram", "薄荷电车与碧海晨风", "images/cg/cg_common_tram"),
    ("cg_common_rain", "玻璃花房骤雨同檐", "images/cg/cg_common_rain"),
    ("cg_common_festival", "汐见花火夏祭夜", "images/cg/cg_common_festival"),
    ("cg_hina_sunflower", "向日葵坡道与柠檬汽水", "images/cg/cg_hina_sunflower"),
    ("cg_hina_confession", "碧海坡道向日葵告白", "images/cg/cg_hina_confession"),
    ("cg_shiori_repair", "汐砂琉璃与指尖修复", "images/cg/cg_shiori_repair"),
    ("cg_shiori_resonance", "星夜百枚琉璃风铃齐鸣", "images/cg/cg_shiori_resonance"),
    ("cg_honoka_dessert", "阶梯花圃与白桃甜点午后", "images/cg/cg_honoka_dessert"),
    ("cg_honoka_flowers", "阶梯花圃樱瓣书签告白", "images/cg/cg_honoka_flowers"),
    ("cg_rion_flute", "海风竖笛与傲娇合奏", "images/cg/cg_rion_flute"),
    ("cg_rion_starlight", "白灯塔星空下的相拥", "images/cg/cg_rion_starlight"),
    ("cg_true_epilogue", "盛夏微光 · 终章彩蛋", "images/cg/cg_true_epilogue"),
]

## 风铃音乐盒（完整 20 首 FlowMusic 原创治愈 BGM）
define MUSIC_ROOM_TRACKS = [
    ("bgm_title", "汐见风铃与盛夏微光", "主界面主题曲 · 清澈钢琴与风铃泛音", "audio/bgm/bgm_title.ogg"),
    ("bgm_summer_daily", "碧海坡道与弹珠汽水", "晴海日常 · 木吉他与轻快钢琴", "audio/bgm/bgm_summer_daily.ogg"),
    ("bgm_conservatory", "玻璃花房的日光折射", "花房主题 · 八音盒与竖琴", "audio/bgm/bgm_conservatory.ogg"),
    ("bgm_comedy", "复兴委员会的吵闹午后", "轻松喜剧 · 拨弦与木琴", "audio/bgm/bgm_comedy.ogg"),
    ("bgm_dusk_tender", "橘色电车与未寄出的信", "黄昏心动 · 独奏钢琴与大提琴", "audio/bgm/bgm_dusk_tender.ogg"),
    ("bgm_rain_hope", "雨声、檐下与彩虹", "骤雨与温柔 · 电钢琴与弦乐", "audio/bgm/bgm_rain_hope.ogg"),
    ("bgm_festival", "汐见花火夜", "夏祭烟火 · 和风笛韵与治愈钢琴", "audio/bgm/bgm_festival.ogg"),
    ("bgm_miracle_epilogue", "盛夏微光的约定", "终章奇迹 · 剧场版钢琴弦乐合奏", "audio/bgm/bgm_miracle_epilogue.ogg"),
    ("bgm_hina_theme", "向日葵与柠檬气泡", "日向阳菜主题 · 明亮木吉他与轻铃", "audio/bgm/bgm_hina_theme.ogg"),
    ("bgm_shiori_theme", "潮汐琉璃与透明回响", "白露栞主题 · 水晶风铃与空灵钢琴", "audio/bgm/bgm_shiori_theme.ogg"),
    ("bgm_honoka_theme", "白桃押花与初恋微风", "浅羽穗花主题 · 暖阳木笛与温柔弦乐", "audio/bgm/bgm_honoka_theme.ogg"),
    ("bgm_rion_theme", "星海竖笛与傲娇节拍", "星野凛音主题 · 清亮长笛与跃动节拍", "audio/bgm/bgm_rion_theme.ogg"),
    ("bgm_morning_tram", "薄荷电车与海风清晨", "晨间通勤 · 轻快铁路律动与阳光钢琴", "audio/bgm/bgm_morning_tram.ogg"),
    ("bgm_classroom_noon", "白纱窗帘与懒洋洋的蝉鸣", "学园午后 · 慵懒电钢与夏日风声", "audio/bgm/bgm_classroom_noon.ogg"),
    ("bgm_shopping_fun", "刨冰、弹珠汽水与吵闹午后", "商店街日常 · 活泼尤克里里与木琴", "audio/bgm/bgm_shopping_fun.ogg"),
    ("bgm_flower_terrace", "海风与野花漫坡", "阶梯花圃 · 清新竖琴与柔和风铃", "audio/bgm/bgm_flower_terrace.ogg"),
    ("bgm_sunset_confession", "橘色海平面上的心跳", "告白时刻 · 渐强抒情钢琴与弦乐", "audio/bgm/bgm_sunset_confession.ogg"),
    ("bgm_starry_promise", "白灯塔与夏夜星河", "星夜誓言 · 宁静夜曲与星光泛音", "audio/bgm/bgm_starry_promise.ogg"),
    ("bgm_storm_resolve", "骤雨穹顶与紧握的手", "心结突破 · 紧迫雨声弦乐与坚定主题", "audio/bgm/bgm_storm_resolve.ogg"),
    ("bgm_warm_memory", "三十年前的汐砂风铃", "往昔追忆 · 温暖怀旧八音盒与大提琴", "audio/bgm/bgm_warm_memory.ogg"),
]

## ---------------------------------------------------------------------------
## 7. 全部 9 位角色定义（100% 匹配 ENGINE_CONTRACT.md 第 2 节）
## ---------------------------------------------------------------------------

define narrator = Character(None, ctc="ctc_chime_anim", ctc_position="nestled")
define haruma = Character("夏川 晴真", color="#7BA7D9", ctc="ctc_chime_anim", ctc_position="nestled")
define hina = Character("日向 阳菜", color="#FF9F45", ctc="ctc_chime_anim", ctc_position="nestled")
define shiori = Character("白露 栞", color="#5CC8FF", ctc="ctc_chime_anim", ctc_position="nestled")
define honoka = Character("浅羽 穗花", color="#FFB3C6", ctc="ctc_chime_anim", ctc_position="nestled")
define rion = Character("星野 凛音", color="#8E9BFF", ctc="ctc_chime_anim", ctc_position="nestled")
define takumi = Character("藤堂 拓海", color="#7CC49E", ctc="ctc_chime_anim", ctc_position="nestled")
define kotoha = Character("橘 琴叶", color="#F5B971", ctc="ctc_chime_anim", ctc_position="nestled")
define sosuke = Character("海原 宗介", color="#C8B89E", ctc="ctc_chime_anim", ctc_position="nestled")
define ramune = Character("波子（白猫）", color="#E8F4FF", ctc="ctc_chime_anim", ctc_position="nestled")
define saku = Character("雾岛朔", color="#6B8E78", ctc="ctc_chime_anim", ctc_position="nestled")
define saku_unknown = Character("青年", color="#6B8E78", ctc="ctc_chime_anim", ctc_position="nestled")
define nagisa = Character("神崎凪纱", color="#5B7399", ctc="ctc_chime_anim", ctc_position="nestled")
define misaki = Character("日向美咲", color="#F2B880", ctc="ctc_chime_anim", ctc_position="nestled")
define classmate_a = Character("邻座男生", color="#B8C9DB", ctc="ctc_chime_anim", ctc_position="nestled")
define classmate_b = Character("隔壁班女生", color="#D8B8C8", ctc="ctc_chime_anim", ctc_position="nestled")
define c_boy = Character("C班排球男生", color="#A8C6DC", ctc="ctc_chime_anim", ctc_position="nestled")
define neighbor_girl_a = Character("隔壁班女生甲", color="#D8B8C8", ctc="ctc_chime_anim", ctc_position="nestled")
define neighbor_girl_b = Character("隔壁班女生乙", color="#CBBCE0", ctc="ctc_chime_anim", ctc_position="nestled")
define referee = Character("体育老师裁判", color="#C6CFBF", ctc="ctc_chime_anim", ctc_position="nestled")

## ---------------------------------------------------------------------------
## 8. 存档 Schema 版本幂等迁移引擎（平滑兼容 v0/v1/v2/v3 老存档，绝不丢进度）
## ---------------------------------------------------------------------------
init 10 python:
    def migrate_persistent_schema():
        """幂等迁移 persistent 字段至 CURRENT_SAVE_SCHEMA，兼容历史版本老存档。"""
        import builtins as _mig_builtins
        changed = False
        try:
            ver = int(getattr(persistent, "save_schema", 0) or 0)
        except Exception:
            ver = 0

        # v0 -> v1: 基础偏好、解锁集合与字号边界校验
        if ver < 1:
            if not isinstance(persistent.unlocked_cgs, _mig_builtins.set):
                persistent.unlocked_cgs = set(persistent.unlocked_cgs or [])
            if not isinstance(persistent.unlocked_bgm, _mig_builtins.set):
                persistent.unlocked_bgm = set(persistent.unlocked_bgm or [])
            if persistent.text_mode not in ("bilingual", "zh", "ja"):
                persistent.text_mode = "bilingual"
            try:
                sc = float(persistent.font_scale or 1.15)
            except Exception:
                sc = 1.15
            persistent.font_scale = max(0.85, min(1.50, sc))
            ver = 1
            changed = True

        # v1 -> v2: OTA 已安装记录、旧版 ota_checkpoints 平滑迁入 ota_progress
        if ver < 2:
            if not isinstance(persistent.installed_episodes, _mig_builtins.dict):
                persistent.installed_episodes = {}
            if not isinstance(persistent.ota_progress, _mig_builtins.dict):
                persistent.ota_progress = {}
            if not isinstance(persistent.ota_checkpoints, _mig_builtins.dict):
                persistent.ota_checkpoints = {}
            for _eid, _old_cp in list(persistent.ota_checkpoints.items()):
                if _eid not in persistent.ota_progress and isinstance(_old_cp, _mig_builtins.dict):
                    persistent.ota_progress[_eid] = dict(_old_cp)
            ver = 2
            changed = True

        # v2 -> v3: 线路偏好、考研日签与主检查点时间戳类型规整
        if ver < 3:
            if persistent.ota_route_mode not in ("auto", "mirror1", "mirror2", "direct"):
                persistent.ota_route_mode = "auto"
            persistent.show_kaoyan_note = bool(True if persistent.show_kaoyan_note is None else persistent.show_kaoyan_note)
            try:
                persistent.main_checkpoint_time = float(persistent.main_checkpoint_time or 0.0)
            except Exception:
                persistent.main_checkpoint_time = 0.0
            if persistent.main_checkpoint_label is None:
                persistent.main_checkpoint_label = ""
            ver = 3
            changed = True

        # v3 -> v4: 废除全面屏拉伸、补齐 OTA 好感快照字段、初始化热补丁状态字段
        if ver < 4:
            persistent.mobile_fill_screen = False
            if getattr(persistent, "mobile_pillarbox_style", None) not in ("ocean", "cinema"):
                persistent.mobile_pillarbox_style = "ocean"
            if isinstance(persistent.ota_progress, _mig_builtins.dict):
                migrated_prog = {}
                for _eid, _rec in persistent.ota_progress.items():
                    if isinstance(_rec, _mig_builtins.dict):
                        r = dict(_rec)
                        if not isinstance(r.get("affection_applied"), _mig_builtins.dict):
                            r["affection_applied"] = {}
                        if not isinstance(r.get("applied_affection_ids"), _mig_builtins.list):
                            r["applied_affection_ids"] = []
                        migrated_prog[_eid] = r
                persistent.ota_progress = migrated_prog
            if getattr(persistent, "hotpatch_version", None) is None:
                persistent.hotpatch_version = ""
            if getattr(persistent, "hotpatch_pending_verify", None) is None:
                persistent.hotpatch_pending_verify = False
            if getattr(persistent, "hotpatch_boot_attempts", None) is None:
                persistent.hotpatch_boot_attempts = 0
            if not isinstance(getattr(persistent, "hotpatch_installed_files", None), _mig_builtins.list):
                persistent.hotpatch_installed_files = []
            ver = 4
            changed = True

        if int(getattr(persistent, "save_schema", 0) or 0) != CURRENT_SAVE_SCHEMA:
            persistent.save_schema = CURRENT_SAVE_SCHEMA
            changed = True

        # 全版本幂等兜底：确保收藏台词、扩展包映射、护眼档位与通关标记在任何 OTA 更新后绝不被清空或置 None
        for _clr_k in ("clear_hina", "clear_shiori", "clear_honoka", "clear_rion", "seen_true_epilogue"):
            _clr_v = bool(getattr(persistent, _clr_k, False))
            if getattr(persistent, _clr_k, None) is not _clr_v:
                setattr(persistent, _clr_k, _clr_v)
                changed = True
        if not isinstance(getattr(persistent, "favorite_quotes", None), _mig_builtins.list):
            persistent.favorite_quotes = []
            changed = True
        if not isinstance(getattr(persistent, "installed_voice_packs", None), _mig_builtins.dict):
            persistent.installed_voice_packs = {}
            changed = True
        if not isinstance(getattr(persistent, "installed_asset_packs", None), _mig_builtins.dict):
            persistent.installed_asset_packs = {}
            changed = True
        try:
            _nec = int(getattr(persistent, "night_eye_care", 0) or 0)
        except Exception:
            _nec = 0
        if _nec not in (0, 1, 2):
            _nec = 0
        if getattr(persistent, "night_eye_care", None) != _nec:
            persistent.night_eye_care = _nec
            changed = True

        if changed:
            try:
                renpy.save_persistent()
            except Exception:
                pass
        return CURRENT_SAVE_SCHEMA

    migrate_persistent_schema()
