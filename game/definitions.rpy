## ============================================================================
## 《汐见风铃与盛夏微光》 — 双语解析、全阵容角色、图像安全注册与契约辅助函数
## 100% 严格对齐 docs/ENGINE_CONTRACT.md
## ============================================================================

init -1 python:
    import builtins as _def_builtins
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
        "saku": ("霧島 朔", "雾岛 朔"),
        "saku_unknown": ("青年", "青年"),
        "nagisa": ("神崎 凪紗", "神崎 凪纱"),
        "misaki": ("日向 美咲", "日向 美咲"),
        "ayano": ("望月 綾乃", "望月 绫乃"),
        "mei": ("黒川 芽衣", "黑川 芽衣"),
        "yuzuki": ("朝倉 柚希", "朝仓 柚希"),
        "iroha": ("白川 彩葉", "白川 彩叶"),
        "reina": ("相沢 玲奈", "相泽 玲奈"),
        "ren": ("黒木 蓮", "黑木 莲"),
        "sumiko": ("朝霧 澄子", "朝雾 澄子"),
        "aoi": ("水瀬 葵", "水濑 葵"),
        "suzuran": ("風見 鈴蘭", "风见 铃兰"),
        "mashiro": ("月島 真白", "月岛 真白"),
        "yui": ("桜庭 結衣", "樱庭 结衣"),
        "track_junior": ("陸上部の後輩女子", "田径部学妹"),
        "photo_boy": ("写真部の男子", "摄影部男生"),
        "art_girl": ("美術部の女子", "美术部女生"),
        "cafe_staff": ("カフェ店員", "咖啡店店员"),
        "vendor": ("商店街の店主", "商店街摊主"),
        "lit_boy": ("文芸部の男子", "文学社男生"),
        "music_girl": ("吹奏楽部の女子", "吹奏乐部女生"),
        "office_clerk": ("窓口の事務員", "窗口职员"),
        "teacher_staff": ("教務室の先生", "教务处老师"),
        "track_boy": ("陸上部の男子", "田径部男生"),
        "classmate_a": ("隣の席の男子", "邻座男生"),
        "classmate_b": ("隣クラスの女子", "隔壁班女生"),
        "c_boy": ("C組バレー部男子", "C班排球男生"),
        "neighbor_girl_a": ("隣クラスの女子A", "隔壁班女生甲"),
        "neighbor_girl_b": ("隣クラスの女子B", "隔壁班女生乙"),
        "referee": ("体育教師", "体育老师裁判"),
    }

    SPEAKER_ID_LOOKUP = {
        "日向 阳菜": "hina", "日向 陽菜": "hina", "日向阳菜": "hina", "日向陽菜": "hina",
        "白露 栞": "shiori", "白露栞": "shiori",
        "浅羽 穗花": "honoka", "浅羽 穂花": "honoka", "浅羽穗花": "honoka", "浅羽穂花": "honoka",
        "星野 凛音": "rion", "星野凛音": "rion",
        "夏川 晴真": "haruma", "夏川晴真": "haruma",
        "藤堂 拓海": "takumi", "藤堂拓海": "takumi",
        "橘 琴叶": "kotoha", "橘 琴葉": "kotoha", "橘琴叶": "kotoha", "橘琴葉": "kotoha",
        "海原 宗介": "sosuke", "海原宗介": "sosuke",
        "波子（白猫）": "ramune", "波子": "ramune", "ラムネ": "ramune",
        "雾岛朔": "saku", "雾岛 朔": "saku", "霧島朔": "saku", "霧島 朔": "saku",
        "青年": "saku_unknown",
        "神崎凪纱": "nagisa", "神崎 凪纱": "nagisa", "神崎凪紗": "nagisa", "神崎 凪紗": "nagisa",
        "日向美咲": "misaki", "日向 美咲": "misaki",
        "望月绫乃": "ayano", "望月 绫乃": "ayano", "望月綾乃": "ayano", "望月 綾乃": "ayano",
        "黑川芽衣": "mei", "黑川 芽衣": "mei", "黒川芽衣": "mei", "黒川 芽衣": "mei",
        "朝仓柚希": "yuzuki", "朝仓 柚希": "yuzuki", "朝倉柚希": "yuzuki", "朝倉 柚希": "yuzuki",
        "白川彩叶": "iroha", "白川 彩叶": "iroha", "白川彩葉": "iroha", "白川 彩葉": "iroha",
        "相泽玲奈": "reina", "相泽 玲奈": "reina", "相沢玲奈": "reina", "相沢 玲奈": "reina",
        "黑木莲": "ren", "黑木 莲": "ren", "黒木蓮": "ren", "黒木 蓮": "ren",
        "朝雾澄子": "sumiko", "朝雾 澄子": "sumiko", "朝霧澄子": "sumiko", "朝霧 澄子": "sumiko",
        "水濑葵": "aoi", "水濑 葵": "aoi", "水瀬葵": "aoi", "水瀬 葵": "aoi",
        "风见铃兰": "suzuran", "风见 铃兰": "suzuran", "風見鈴蘭": "suzuran", "風見 鈴蘭": "suzuran",
        "月岛真白": "mashiro", "月岛 真白": "mashiro", "月島真白": "mashiro", "月島 真白": "mashiro",
        "樱庭结衣": "yui", "樱庭 结衣": "yui", "桜庭結衣": "yui", "桜庭 結衣": "yui",
        "田径部学妹": "track_junior", "陸上部の後輩女子": "track_junior",
        "摄影部男生": "photo_boy", "写真部の男子": "photo_boy",
        "美术部女生": "art_girl", "美術部の女子": "art_girl",
        "咖啡店店员": "cafe_staff", "カフェ店員": "cafe_staff",
        "商店街摊主": "vendor", "商店街の店主": "vendor",
        "文学社男生": "lit_boy", "文芸部の男子": "lit_boy",
        "吹奏乐部女生": "music_girl", "吹奏楽部の女子": "music_girl",
        "窗口职员": "office_clerk", "窓口の事務員": "office_clerk",
        "教务处老师": "teacher_staff", "教務室の先生": "teacher_staff",
        "田径部男生": "track_boy", "陸上部の男子": "track_boy",
        "邻座男生": "classmate_a", "隣の席の男子": "classmate_a",
        "隔壁班女生": "classmate_b", "隣クラスの女子": "classmate_b",
        "C班排球男生": "c_boy", "C組バレー部男子": "c_boy", "Ｃ組バレー部男子": "c_boy",
        "隔壁班女生甲": "neighbor_girl_a", "隣クラスの女子A": "neighbor_girl_a", "隣クラスの女子Ａ": "neighbor_girl_a",
        "隔壁班女生乙": "neighbor_girl_b", "隣クラスの女子B": "neighbor_girl_b", "隣クラスの女子Ｂ": "neighbor_girl_b",
        "体育老师裁判": "referee", "体育教師": "referee",
    }
    for _sid_k, (_sja_v, _szh_v) in SPEAKER_BILINGUAL_TEXT.items():
        SPEAKER_ID_LOOKUP.setdefault(_sid_k, _sid_k)
        SPEAKER_ID_LOOKUP.setdefault(_sja_v, _sid_k)
        SPEAKER_ID_LOOKUP.setdefault(_szh_v, _sid_k)
        SPEAKER_ID_LOOKUP.setdefault(_sja_v.replace(" ", ""), _sid_k)
        SPEAKER_ID_LOOKUP.setdefault(_szh_v.replace(" ", ""), _sid_k)

    def _resolve_speaker_id(who):
        if not who:
            return None
        w = str(who).strip()
        if w in SPEAKER_ID_LOOKUP:
            return SPEAKER_ID_LOOKUP[w]
        wl = w.lower()
        if wl in SPEAKER_ID_LOOKUP:
            return SPEAKER_ID_LOOKUP[wl]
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
        "takumi": "#7CC49E",  # 清爽薄荷绿
        "kotoha": "#F5B971",  # 暖杏琥珀
        "sosuke": "#C8B89E",  # 亚麻茶褐
        "ramune": "#E8F4FF",  # 雪白冰蓝
        "saku": "#6B8E78",    # 橄榄书卷绿
        "saku_unknown": "#6B8E78",  # 橄榄书卷绿
        "nagisa": "#5B7399",  # 冷靛蓝
        "misaki": "#F2B880",  # 暖栗蜜柑色
        "ayano": "#D99B66",   # 烘焙焦糖暖棕
        "mei": "#6FB7D6",     # 水族馆海蓝
        "yuzuki": "#F4C27A",  # 蜜茶浅金
        "iroha": "#B8A4E3",   # 薰衣草淡紫
        "reina": "#E3A87B",   # 水彩杏棕
        "ren": "#88A4BE",     # 银黑旁轴灰蓝
        "sumiko": "#A8C6DF",  # 初代浅蓝墨色
        "aoi": "#5CA4D6",     # 晴海运动蓝
        "suzuran": "#9CC8E8", # 清透风铃银蓝
        "mashiro": "#E8C396", # 奶油热可可金
        "yui": "#F2B6C6",     # 茶道淡樱粉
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

    def format_hud_weather(weather):
        w_zh = str(weather or "晴").strip() or "晴"
        if w_zh in _WEATHER_MAP:
            return _WEATHER_MAP[w_zh]
        if "·" in w_zh or len(w_zh) >= 8:
            return w_zh
        return f"{w_zh} · 汐见海风"

    def format_hud_location(location):
        loc = str(location or "汐见町").strip() or "汐见町"
        if len(loc) <= 15:
            return loc
        for sep in ("→", "·"):
            if sep in loc:
                parts = [p.strip() for p in loc.split(sep) if p.strip()]
                if len(parts) >= 2:
                    two = f"{parts[0]} · {parts[1]}"
                    if len(two) <= 15:
                        return two
                    return parts[0][:15]
        return loc[:15] + "…"

    def set_scene_meta(date_num, location, weather="晴"):
        store.current_date_num = str(date_num)
        raw_loc = str(location)
        store.current_raw_location = raw_loc
        store.current_location = format_hud_location(raw_loc)
        w_zh = str(weather)
        store.current_weather = w_zh
        store.current_date = format_hud_weather(w_zh)
        store.show_hud_ribbon = True
        if "save_latest_checkpoint" in globals():
            save_latest_checkpoint(f"{store.current_date_num} · {store.current_location}")

    def add_affection(heroine_id, delta=1, title=None, subtitle=None):
        # 旧档和引擎初始化阶段可能尚未执行 default，不能把缺失字段视为已结算。
        credited = getattr(store, "reader_credited_chapter", "")
        if (credited and not getattr(store, "ota_in_episode", False)
                and credited == getattr(store, "reader_anchor_id", "")):
            return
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
        if reader_previewing() or _reading.blocked:
            return
        if persistent.unlocked_cgs is None:
            persistent.unlocked_cgs = set()
        persistent.unlocked_cgs.add(cg_id)

    def unlock_bgm(bgm_id):
        if reader_previewing() or _reading.blocked:
            return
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

    def _shiomi_save_metadata(data):
        # 引擎的自动档和快存会在本篇、追更间轮换。归属写在槽位自身，换机后也能识别。
        episode = bool(getattr(store, "ota_in_episode", False))
        data["shiomi_kind"] = "episode" if episode else "main"
        if _reading.db:
            data.update(reader_slot_metadata())
        if data.get("_save_name"):
            return
        if episode:
            eid = getattr(store, "ota_active_ep_id", "")
            name = ota_format_episode_badge({"id": eid})
            cp = getattr(store, "ota_slot_checkpoint", None) or {}
            if cp.get("id") == eid and cp.get("total"):
                name += f"  {cp.get('idx', 1)}/{cp['total']}"
        else:
            chapter = str(getattr(store, "current_chapter", "") or "本篇").split("·", 1)[0].strip()
            name = f"{chapter[:12]} · {getattr(store, 'current_date_num', '')}".strip(" ·")
        data["_save_name"] = name

    if _shiomi_save_metadata not in config.save_json_callbacks:
        config.save_json_callbacks.append(_shiomi_save_metadata)

    def get_main_menu_continue_action():
        """比较本篇检查点、带归属的引擎自动档和快存，以及可播放的追更断点。"""
        if _reading.db or _reading.blocked:
            plan = reader_home()
            # 原版车票只写“续写夏风”。只有确实能接着读时才直达，重看或下载前先显示去向。
            if plan["action"] == "start":
                return None
            if plan["action"] in ("main", "play"):
                return reader_action(plan)
            return Show("reading_records")
        main_slot = "1-1" if renpy.can_load("1-1") else None
        main_ts = float(persistent.main_checkpoint_time or 0) if main_slot else 0
        for slot in renpy.list_slots(r"^(?:auto|quick)-[0-9]+$"):
            data = renpy.slot_json(slot) or {}
            if data.get("shiomi_kind") != "main":
                continue
            ts = float(data.get("_ctime") or 0)
            if ts > main_ts and renpy.can_load(slot):
                main_slot, main_ts = slot, ts
        latest_ota = ota_latest_playable_checkpoint()
        if latest_ota and (not main_slot or float(latest_ota.get("ts") or 0) >= main_ts):
            return ota_play_action(latest_ota["id"], resume=True)
        if main_slot:
            page, index = main_slot.split("-", 1)
            return FileLoad(int(index), page=page, confirm=False)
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
        """由主线程定时轮询：到点后自动淡出音乐并清零定时器，返回 None。"""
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
            if isinstance(rec, _def_builtins.dict) and rec.get("raw") == raw and rec.get("who") == who_s:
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
            if isinstance(fallback, _def_builtins.str):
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
        if fallback and isinstance(fallback, _def_builtins.str) and not fallback.endswith((".webp", ".png", ".jpg", ".jpeg")):
            for ext in (".webp", ".png"):
                cand = fallback + ext
                resolved = hp_resolve_asset(cand)
                if resolved:
                    return resolved
            return hp_resolve_asset("gui/main_menu_bg.png") or Solid("#000000")
        if fallback and isinstance(fallback, _def_builtins.str):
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
        ("school_gate_day", "images/bg/bg_school_gate_day", "images/bg/bg_school_gate_morning"),
        ("flower_terrace", "images/bg/bg_flower_terrace", "images/bg/bg_flower_terrace_day"),
        ("slope_frost_morning", "images/bg/bg_slope_frost_morning", "images/bg/bg_slope_day"),
        ("library_sunbeam_1615", "images/bg/bg_library_sunbeam_1615", "images/bg/bg_library_dusk"),
        ("library_late_autumn_warm", "images/bg/bg_library_late_autumn_warm", "images/bg/bg_library_night_lamp"),
        ("station_first_snow", "images/bg/bg_station_first_snow", "images/bg/bg_station_platform_dusk"),
        ("library_winter_hearth", "images/bg/bg_library_winter_hearth", "images/bg/bg_library_late_autumn_warm"),
        ("slope_snow_evening", "images/bg/bg_slope_snow_evening", "images/bg/bg_slope_dusk"),
        ("cafe_winter_cocoa", "images/bg/bg_cafe_winter_cocoa", "images/bg/bg_cafe_dusk"),
        ("music_room_winter_sun", "images/bg/bg_music_room_winter_sun", "images/bg/bg_music_room_dusk"),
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
default persistent.reader_last_sync = ""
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
default ui_ota_show_installed = True

default affection = {
    "hina": 0,
    "shiori": 0,
    "honoka": 0,
    "rion": 0,
}

default active_route = None
default current_chapter = "序章 · 汐见海风"
default current_raw_location = "汐见町 · 临海电车坡道"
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
define saku = Character("雾岛 朔", color="#6B8E78", ctc="ctc_chime_anim", ctc_position="nestled")
define saku_unknown = Character("青年", color="#6B8E78", ctc="ctc_chime_anim", ctc_position="nestled")
define nagisa = Character("神崎 凪纱", color="#5B7399", ctc="ctc_chime_anim", ctc_position="nestled")
define misaki = Character("日向 美咲", color="#F2B880", ctc="ctc_chime_anim", ctc_position="nestled")
define ayano = Character("望月 绫乃", color="#D99B66", ctc="ctc_chime_anim", ctc_position="nestled")
define mei = Character("黑川 芽衣", color="#6FB7D6", ctc="ctc_chime_anim", ctc_position="nestled")
define yuzuki = Character("朝仓 柚希", color="#F4C27A", ctc="ctc_chime_anim", ctc_position="nestled")
define iroha = Character("白川 彩叶", color="#B8A4E3", ctc="ctc_chime_anim", ctc_position="nestled")
define reina = Character("相泽 玲奈", color="#E3A87B", ctc="ctc_chime_anim", ctc_position="nestled")
define ren = Character("黑木 莲", color="#88A4BE", ctc="ctc_chime_anim", ctc_position="nestled")
define sumiko = Character("朝雾 澄子", color="#A8C6DF", ctc="ctc_chime_anim", ctc_position="nestled")
define aoi = Character("水濑 葵", color="#5CA4D6", ctc="ctc_chime_anim", ctc_position="nestled")
define suzuran = Character("风见 铃兰", color="#9CC8E8", ctc="ctc_chime_anim", ctc_position="nestled")
define mashiro = Character("月岛 真白", color="#E8C396", ctc="ctc_chime_anim", ctc_position="nestled")
define yui = Character("樱庭 结衣", color="#F2B6C6", ctc="ctc_chime_anim", ctc_position="nestled")
define track_junior = Character("田径部学妹", color="#C4D8B8", ctc="ctc_chime_anim", ctc_position="nestled")
define photo_boy = Character("摄影部男生", color="#B8C9DB", ctc="ctc_chime_anim", ctc_position="nestled")
define art_girl = Character("美术部女生", color="#E2C2B0", ctc="ctc_chime_anim", ctc_position="nestled")
define cafe_staff = Character("咖啡店店员", color="#D8C3A8", ctc="ctc_chime_anim", ctc_position="nestled")
define vendor = Character("商店街摊主", color="#CEBFA8", ctc="ctc_chime_anim", ctc_position="nestled")
define lit_boy = Character("文学社男生", color="#B8C8D8", ctc="ctc_chime_anim", ctc_position="nestled")
define music_girl = Character("吹奏乐部女生", color="#C6C0E2", ctc="ctc_chime_anim", ctc_position="nestled")
define office_clerk = Character("窗口职员", color="#C4CCD4", ctc="ctc_chime_anim", ctc_position="nestled")
define teacher_staff = Character("教务处老师", color="#BFCBD2", ctc="ctc_chime_anim", ctc_position="nestled")
define track_boy = Character("田径部男生", color="#B4CCE0", ctc="ctc_chime_anim", ctc_position="nestled")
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

        if ver > CURRENT_SAVE_SCHEMA or _reading.blocked:
            return ver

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
