#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""老存档兼容性与 Schema 迁移一键回归测试工具（Ren'Py 8.5.3 真实运行时验证）。

功能：
1. 在 `tests/fixtures/` 中封存标准 `v1.0.4` 基线二进制 `persistent` 夹具及迁移测试用例集；
2. 零侵入：将 `game/*.rpy` 复制到纯 ASCII 临时沙箱目录并注入测试命令（绝不修改 `game/`！）；
3. 启动纯净 Ren'Py 8.5.3 运行时，真实执行 `game/definitions.rpy` 中的 `migrate_persistent_schema()`：
   - 模拟 v0 / v1 / v2 / v3 老存档升级至 `CURRENT_SAVE_SCHEMA`；
   - 校验 0 报错，且通关标记、CG/BGM 解锁、好感快照、剧集书签与断点 100% 完整保留；
   - 反序列化 `tests/fixtures/v1.0.4_baseline.persistent` 二进制基线并做双次幂等迁移校验。

用法：
  python tools/test_save_compat.py                     # 运行全部老存档兼容回归测试
  python tools/test_save_compat.py --generate-baseline # 重新生成并封存 v1.0.4 基线夹具后执行全量测试
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

PROJECT_ROOT = Path(__file__).resolve().parent.parent
GAME_DIR = PROJECT_ROOT / "game"
FIXTURES_DIR = PROJECT_ROOT / "tests" / "fixtures"

def _resolve_intact_sdk(candidate_str: str | None = None) -> Path:
    candidates: list[Path] = []
    if candidate_str:
        candidates.append(Path(candidate_str))
    if os.environ.get("RENPY_SDK"):
        candidates.append(Path(os.environ["RENPY_SDK"]))
    candidates.extend([
        Path(r"C:\Users\Seven\.gemini\antigravity\brain\ed72ecd7-1bc2-4409-a103-5dad68cb8250\scratch\renpy_clean\renpy-8.5.3-sdk"),
        Path(r"D:\Project Software\Renpy_SDK\renpy-8.5.3-sdk"),
    ])
    for c in candidates:
        enc = c / "lib" / "python3.12" / "encodings"
        if (c / "renpy.exe").is_file() and (not enc.exists() or (enc / "utf_8.pyc").is_file() or (enc / "__init__.py").is_file()):
            return c
    return Path(candidate_str or candidates[0])


DEFAULT_RENPY_SDK = _resolve_intact_sdk()


HARNESS_RPY = r'''
init 999 python:
    import json as _sc_json
    import os as _sc_os
    import builtins as _sc_builtins

    def _sc_build_v104_baseline_dict():
        return {
            "save_schema": 4,
            "text_mode": "bilingual",
            "font_scale": 1.15,
            "mobile_fill_screen": False,
            "mobile_pillarbox_style": "ocean",
            "fx_particles": True,
            "hotpatch_version": "",
            "hotpatch_pending_verify": False,
            "hotpatch_boot_attempts": 0,
            "hotpatch_installed_files": [],
            "clear_hina": True,
            "clear_shiori": True,
            "clear_honoka": False,
            "clear_rion": False,
            "seen_true_epilogue": False,
            "unlocked_cgs": [
                "cg_common_opening",
                "cg_hina_sunflower",
                "cg_shiori_repair",
            ],
            "unlocked_bgm": [
                "bgm_title",
                "bgm_summer_daily",
                "bgm_conservatory",
            ],
            "installed_episodes": {
                "s2_ep01": {"version": "1.0.0", "sha256": "8213562defb06622efbcf762256789edfa7158d16b1b318bb539d6aebd9db9b7"},
                "s2_ep02": {"version": "1.0.0", "sha256": "16ce9aea1478c634f6432fec2ed6b9de4107f320dbc42a7e3aa06735853422a9"},
            },
            "ota_progress": {
                "s2_ep01": {
                    "step_id": "s065",
                    "completed": True,
                    "bookmark": "海风旧书阁 · 1/7 借书卡苏醒",
                    "affection_applied": {"hina": 1, "shiori": 1, "honoka": 1, "rion": 1},
                    "applied_affection_ids": ["s2_ep01_aff_01"],
                },
                "s2_ep02": {
                    "step_id": "s120",
                    "completed": False,
                    "bookmark": "海景走廊 · 草莓白桃奶冻",
                    "affection_applied": {"honoka": 2, "rion": 1},
                    "applied_affection_ids": ["s2_ep02_aff_01", "s2_ep02_aff_02"],
                },
            },
            "ota_checkpoints": {},
            "ota_latest_checkpoint": {
                "ep_id": "s2_ep02",
                "step_id": "s120",
                "title": "斜阳自习室与偷渡的草莓奶冻",
            },
            "main_checkpoint_time": 1733702400.0,
            "main_checkpoint_label": "act2_conservatory_afternoon",
            "show_kaoyan_note": True,
            "ota_last_check": "2026-12-09 08:30",
            "ota_route_mode": "auto",
            "installed_voice_packs": {},
        }

    def _sc_apply_state(state_dict):
        # Reset tracked persistent attributes before applying test fixture
        tracked_keys = list(_sc_build_v104_baseline_dict().keys())
        for k in tracked_keys:
            try:
                setattr(persistent, k, None)
            except Exception:
                pass
        for k, v in state_dict.items():
            if k in ("unlocked_cgs", "unlocked_bgm") and isinstance(v, _sc_builtins.list):
                setattr(persistent, k, list(v))
            elif isinstance(v, _sc_builtins.dict):
                setattr(persistent, k, _sc_json.loads(_sc_json.dumps(v)))
            elif isinstance(v, _sc_builtins.list):
                setattr(persistent, k, _sc_json.loads(_sc_json.dumps(v)))
            else:
                setattr(persistent, k, v)

    def _sc_assert(cond, msg):
        if not cond:
            raise AssertionError(msg)

    def _sc_cmd_save_compat_test():
        ap = renpy.arguments.ArgumentParser()
        ap.add_argument("--fixtures-dir", required=True)
        ap.add_argument("--result-json", required=True)
        ap.add_argument("--generate-baseline", action="store_true")
        args = ap.parse_args()

        fixtures_dir = args.fixtures_dir
        _sc_os.makedirs(fixtures_dir, exist_ok=True)
        baseline_bin = _sc_os.path.join(fixtures_dir, "v1.0.4_baseline.persistent")
        baseline_json = _sc_os.path.join(fixtures_dir, "v1.0.4_baseline_persistent.json")
        cases_json = _sc_os.path.join(fixtures_dir, "legacy_migration_cases.json")

        baseline_dict = _sc_build_v104_baseline_dict()

        legacy_cases = {
            "v0_legacy": {
                "save_schema": 0,
                "text_mode": "invalid_mode",
                "font_scale": 2.5,
                "clear_hina": True,
                "clear_shiori": True,
                "clear_honoka": False,
                "clear_rion": False,
                "unlocked_cgs": ["cg_common_opening", "cg_hina_sunflower"],
                "unlocked_bgm": ["bgm_title", "bgm_summer_daily"],
                "installed_episodes": {"s2_ep01": {"version": "1.0.0"}},
                "ota_checkpoints": {
                    "s2_ep01": {"step_id": "s042", "bookmark": "书阁初开 · 借书卡"}
                },
                "ota_progress": {},
                "mobile_fill_screen": True,
            },
            "v1_legacy": {
                "save_schema": 1,
                "text_mode": "zh",
                "font_scale": 1.0,
                "clear_honoka": True,
                "unlocked_cgs": ["cg_honoka_dessert"],
                "unlocked_bgm": ["bgm_honoka_theme"],
                "installed_episodes": {"s2_ep01": {"version": "1.0.0"}},
                "ota_checkpoints": {
                    "s2_ep01": {"step_id": "s038", "line_idx": 38, "bookmark": "木梯押花"}
                },
                "ota_progress": {},
                "ota_route_mode": "invalid_route",
                "main_checkpoint_time": "1733600000",
                "main_checkpoint_label": "act1_tram_morning",
                "mobile_fill_screen": True,
            },
            "v2_legacy": {
                "save_schema": 2,
                "text_mode": "bilingual",
                "font_scale": 1.25,
                "clear_rion": True,
                "unlocked_cgs": ["cg_rion_flute", "cg_rion_starlight"],
                "unlocked_bgm": ["bgm_rion_theme"],
                "installed_episodes": {
                    "s2_ep01": {"version": "1.0.0"},
                    "s2_ep02": {"version": "1.0.0"},
                },
                "ota_checkpoints": {},
                "ota_progress": {
                    "s2_ep01": {"step_id": "s065", "completed": True, "bookmark": "第一集通关"},
                    "s2_ep02": {"step_id": "s088", "completed": False, "bookmark": "斜阳自习中段"},
                },
                "ota_route_mode": "mirror1",
                "show_kaoyan_note": None,
                "main_checkpoint_time": 1733650000.5,
                "main_checkpoint_label": "act2_flower_terrace",
                "mobile_fill_screen": True,
                "mobile_pillarbox_style": "invalid_style",
            },
            "v3_legacy": {
                "save_schema": 3,
                "text_mode": "bilingual",
                "font_scale": 1.15,
                "clear_hina": True,
                "clear_honoka": True,
                "unlocked_cgs": ["cg_common_festival"],
                "unlocked_bgm": ["bgm_festival"],
                "installed_episodes": {"s2_ep02": {"version": "1.0.0"}},
                "ota_checkpoints": {},
                "ota_progress": {
                    "s2_ep02": {
                        "step_id": "s120",
                        "completed": False,
                        "bookmark": "走廊奶冻名场面",
                        "affection_applied": {"honoka": 2, "rion": 1},
                        "applied_affection_ids": ["aff_01", "aff_02"],
                    }
                },
                "ota_route_mode": "auto",
                "show_kaoyan_note": True,
                "main_checkpoint_time": 1733700000.0,
                "main_checkpoint_label": "act3_windchime_expo",
                "mobile_fill_screen": True,
                "mobile_pillarbox_style": "cinema",
                "hotpatch_version": None,
                "hotpatch_pending_verify": None,
                "hotpatch_boot_attempts": None,
                "hotpatch_installed_files": None,
            },
        }

        if args.generate_baseline or not _sc_os.path.isfile(baseline_bin):
            p_base = renpy.persistent.Persistent()
            for k, v in baseline_dict.items():
                if k in ("unlocked_cgs", "unlocked_bgm"):
                    setattr(p_base, k, set(v))
                else:
                    setattr(p_base, k, v)
            raw_blob = renpy.persistent.dumps(p_base)
            with open(baseline_bin, "wb") as bf:
                bf.write(raw_blob)
            with open(baseline_json, "w", encoding="utf-8") as jf:
                _sc_json.dump(baseline_dict, jf, ensure_ascii=False, indent=2)
                jf.write("\n")
            with open(cases_json, "w", encoding="utf-8") as cf:
                _sc_json.dump(legacy_cases, cf, ensure_ascii=False, indent=2)
                cf.write("\n")

        results = {
            "renpy_version": str(renpy.version_only),
            "current_save_schema": int(CURRENT_SAVE_SCHEMA),
            "cases": [],
            "passed": 0,
            "failed": 0,
        }

        def _run_case(name, fn):
            try:
                detail = fn()
                results["cases"].append({"name": name, "status": "PASS", "detail": detail})
                results["passed"] += 1
            except Exception as exc:
                results["cases"].append({"name": name, "status": "FAIL", "error": str(exc)})
                results["failed"] += 1

        # Case 1: v0 -> CURRENT_SAVE_SCHEMA
        def _test_v0():
            _sc_apply_state(legacy_cases["v0_legacy"])
            ret = migrate_persistent_schema()
            _sc_assert(ret == CURRENT_SAVE_SCHEMA, f"返回值应为 {CURRENT_SAVE_SCHEMA}, 实得 {ret}")
            _sc_assert(persistent.save_schema == CURRENT_SAVE_SCHEMA, "save_schema 未升至最新")
            _sc_assert(isinstance(persistent.unlocked_cgs, _sc_builtins.set), "unlocked_cgs 应转为 set")
            _sc_assert(persistent.unlocked_cgs == {"cg_common_opening", "cg_hina_sunflower"}, "unlocked_cgs 丢失")
            _sc_assert(persistent.unlocked_bgm == {"bgm_title", "bgm_summer_daily"}, "unlocked_bgm 丢失")
            _sc_assert(persistent.text_mode == "bilingual", "非法 text_mode 未兜底")
            _sc_assert(abs(persistent.font_scale - 1.50) < 1e-6, f"font_scale 未钳位至 1.50: {persistent.font_scale}")
            _sc_assert(persistent.clear_hina is True and persistent.clear_shiori is True, "通关标记丢失")
            _sc_assert("s2_ep01" in persistent.ota_progress, "旧 ota_checkpoints 未迁入 ota_progress")
            rec = persistent.ota_progress["s2_ep01"]
            _sc_assert(rec.get("step_id") == "s042", "剧集断点 step_id 丢失")
            _sc_assert(rec.get("bookmark") == "书阁初开 · 借书卡", "剧集书签丢失")
            _sc_assert(rec.get("affection_applied") == {}, "未补齐 affection_applied")
            _sc_assert(rec.get("applied_affection_ids") == [], "未补齐 applied_affection_ids")
            _sc_assert(persistent.mobile_fill_screen is False, "mobile_fill_screen 未归零")
            return "v0->v4 迁移通过（CG/BGM转set、旧断点迁入ota_progress、越界字号钳位）"

        # Case 2: v1 -> CURRENT_SAVE_SCHEMA
        def _test_v1():
            _sc_apply_state(legacy_cases["v1_legacy"])
            persistent.unlocked_cgs = set(legacy_cases["v1_legacy"]["unlocked_cgs"])
            persistent.unlocked_bgm = set(legacy_cases["v1_legacy"]["unlocked_bgm"])
            migrate_persistent_schema()
            _sc_assert(persistent.save_schema == CURRENT_SAVE_SCHEMA, "v1 save_schema 未升至最新")
            _sc_assert(persistent.clear_honoka is True, "穗花通关标记丢失")
            _sc_assert(persistent.ota_progress["s2_ep01"]["step_id"] == "s038", "v1 断点 step_id 丢失")
            _sc_assert(persistent.ota_progress["s2_ep01"]["bookmark"] == "木梯押花", "v1 书签丢失")
            _sc_assert(persistent.ota_route_mode == "auto", "非法 ota_route_mode 未重置 auto")
            _sc_assert(abs(persistent.main_checkpoint_time - 1733600000.0) < 1e-6, "主线检查点时间戳未转 float")
            _sc_assert(persistent.main_checkpoint_label == "act1_tram_morning", "主线检查点标签丢失")
            return "v1->v4 迁移通过（断点迁入、线路模式兜底、主线检查点保留）"

        # Case 3: v2 -> CURRENT_SAVE_SCHEMA
        def _test_v2():
            _sc_apply_state(legacy_cases["v2_legacy"])
            persistent.unlocked_cgs = set(legacy_cases["v2_legacy"]["unlocked_cgs"])
            persistent.unlocked_bgm = set(legacy_cases["v2_legacy"]["unlocked_bgm"])
            migrate_persistent_schema()
            _sc_assert(persistent.save_schema == CURRENT_SAVE_SCHEMA, "v2 save_schema 未升至最新")
            _sc_assert(persistent.clear_rion is True, "凛音通关标记丢失")
            _sc_assert(persistent.show_kaoyan_note is True, "show_kaoyan_note None 未兜底 True")
            _sc_assert(persistent.mobile_fill_screen is False, "v2 mobile_fill_screen 未强制关闭")
            _sc_assert(persistent.mobile_pillarbox_style == "ocean", "非法 pillarbox 样式未兜底 ocean")
            _sc_assert(persistent.ota_progress["s2_ep01"]["completed"] is True, "s2_ep01 通关状态丢失")
            _sc_assert(persistent.ota_progress["s2_ep02"]["step_id"] == "s088", "s2_ep02 断点丢失")
            _sc_assert(persistent.ota_progress["s2_ep02"]["affection_applied"] == {}, "s2_ep02 未补齐好感快照")
            return "v2->v4 迁移通过（多集断点保留、好感快照补齐、全面屏策略归正）"

        # Case 4: v3 -> CURRENT_SAVE_SCHEMA
        def _test_v3():
            _sc_apply_state(legacy_cases["v3_legacy"])
            persistent.unlocked_cgs = set(legacy_cases["v3_legacy"]["unlocked_cgs"])
            persistent.unlocked_bgm = set(legacy_cases["v3_legacy"]["unlocked_bgm"])
            migrate_persistent_schema()
            _sc_assert(persistent.save_schema == CURRENT_SAVE_SCHEMA, "v3 save_schema 未升至最新")
            _sc_assert(persistent.mobile_fill_screen is False, "v3 mobile_fill_screen 未强制关闭")
            _sc_assert(persistent.mobile_pillarbox_style == "cinema", "合法 cinema 样式被误改")
            rec = persistent.ota_progress["s2_ep02"]
            _sc_assert(rec["step_id"] == "s120", "v3 断点 step_id 丢失")
            _sc_assert(rec["affection_applied"] == {"honoka": 2, "rion": 1}, "已有好感快照被破坏")
            _sc_assert(rec["applied_affection_ids"] == ["aff_01", "aff_02"], "已应用好感 ID 列表被破坏")
            _sc_assert(persistent.hotpatch_version == "", "hotpatch_version 未初始化为空串")
            _sc_assert(persistent.hotpatch_installed_files == [], "hotpatch_installed_files 未初始化为空列表")
            return "v3->v4 迁移通过（既有好感快照与断点 100% 完整、热补丁状态安全初始化）"

        # Case 5: Sealed v1.0.4 binary fixture load + double-idempotency + re-dump
        def _test_v104_baseline():
            with open(baseline_bin, "rb") as bf:
                loaded_p = renpy.persistent.loads(bf.read())
            with open(baseline_json, "r", encoding="utf-8") as jf:
                expected = _sc_json.load(jf)
            for k in expected.keys():
                setattr(persistent, k, getattr(loaded_p, k))
            migrate_persistent_schema()
            migrate_persistent_schema()
            _sc_assert(persistent.save_schema == CURRENT_SAVE_SCHEMA, "基线 schema 异常")
            _sc_assert(persistent.clear_hina is True and persistent.clear_shiori is True, "基线通关标记异常")
            _sc_assert(persistent.unlocked_cgs == set(expected["unlocked_cgs"]), "基线 CG 解锁异常")
            _sc_assert(persistent.unlocked_bgm == set(expected["unlocked_bgm"]), "基线 BGM 解锁异常")
            _sc_assert(persistent.ota_progress == expected["ota_progress"], "基线剧集进度/书签/好感快照异常")
            _sc_assert(persistent.ota_latest_checkpoint == expected["ota_latest_checkpoint"], "基线最新检查点异常")
            _sc_assert(persistent.main_checkpoint_label == expected["main_checkpoint_label"], "基线主线检查点异常")
            re_blob = renpy.persistent.dumps(loaded_p)
            _sc_assert(len(re_blob) > 100, "基线重新序列化异常")
            return f"v1.0.4 二进制基线加载 + 双次幂等迁移通过（{len(re_blob)} B）"

        # Case 6: OTA 跨版本存档目录契约 + 收藏摘录/扩展包保留 + OTA 续播阅读历史恢复
        def _test_ota_history_retention():
            _sc_assert(
                config.save_directory == "ShiomiWindchime-1768001",
                f"config.save_directory 发生漂移: {config.save_directory}",
            )
            sample_quote = {"who": "白露 栞", "raw": "風鈴の音。||风铃的声音。", "ja": "風鈴の音。", "zh": "风铃的声音。"}
            persistent.favorite_quotes = [sample_quote]
            persistent.installed_voice_packs = {"vp_s2_01": {"version": "1.0.0"}}
            persistent.installed_asset_packs = {"ap_s2_01": {"version": "1.0.0"}}
            persistent.night_eye_care = 2
            migrate_persistent_schema()
            _sc_assert(persistent.favorite_quotes == [sample_quote], "favorite_quotes 在迁移后丢失")
            _sc_assert("vp_s2_01" in persistent.installed_voice_packs, "installed_voice_packs 在迁移后丢失")
            _sc_assert("ap_s2_01" in persistent.installed_asset_packs, "installed_asset_packs 在迁移后丢失")
            _sc_assert(persistent.night_eye_care == 2, "night_eye_care 在迁移后被重置")

            store._history = True
            store._history_list = []
            sample_steps = [
                {"id": "s001", "op": "bg", "name": "bg slope_day"},
                {"id": "s002", "op": "say", "who": "shiori", "text": "第一句对白。||First line."},
                {"id": "s003", "op": "say", "who": "narrator", "text": "第二句旁白。||Second line."},
                {"id": "s004", "op": "say", "who": "hina", "text": "第三句断点处。||Resume line."},
            ]
            _ota_restore_history_until(sample_steps, 3)
            _sc_assert(len(store._history_list) == 2, f"续播未恢复前 2 句阅读历史，实得 {len(store._history_list)}")
            _sc_assert("第一句对白" in store._history_list[0].what, "第 1 句历史内容不匹配")
            _sc_assert("第二句旁白" in store._history_list[1].what, "第 2 句历史内容不匹配")
            store._history_list = []
            return "save_directory 契约锁定 + 摘录/扩展包保留 + OTA 续播 _history_list 恢复通过"

        _run_case("v0 -> CURRENT_SAVE_SCHEMA", _test_v0)
        _run_case("v1 -> CURRENT_SAVE_SCHEMA", _test_v1)
        _run_case("v2 -> CURRENT_SAVE_SCHEMA", _test_v2)
        _run_case("v3 -> CURRENT_SAVE_SCHEMA", _test_v3)
        _run_case("v1.0.4 基线二进制反序列化与双次幂等迁移", _test_v104_baseline)
        _run_case("OTA 跨版本存档目录契约与阅读历史恢复", _test_ota_history_retention)

        with open(args.result_json, "w", encoding="utf-8") as rf:
            _sc_json.dump(results, rf, ensure_ascii=False, indent=2)
            rf.write("\n")

        return False

    renpy.arguments.register_command("save_compat_test", _sc_cmd_save_compat_test)
'''


def main() -> int:
    ap = argparse.ArgumentParser(description="Ren'Py 8.5.3 老存档兼容性与 Schema 迁移回归测试")
    ap.add_argument("--renpy-sdk", default=str(DEFAULT_RENPY_SDK), help="纯净 Ren'Py 8.5.3 SDK 目录路径")
    ap.add_argument("--generate-baseline", action="store_true", help="重新生成并封存 tests/fixtures/v1.0.4_baseline.persistent")
    args = ap.parse_args()

    renpy_sdk = _resolve_intact_sdk(args.renpy_sdk)
    renpy_exe = renpy_sdk / "renpy.exe"
    if not renpy_exe.is_file():
        raise SystemExit(f"[ERROR] 找不到 Ren'Py 8.5.3 可执行文件：{renpy_exe}")

    FIXTURES_DIR.mkdir(parents=True, exist_ok=True)
    tmp_root = Path(tempfile.mkdtemp(prefix="seabreeze_save_compat_"))
    try:
        stage_proj = tmp_root / "proj"
        stage_game = stage_proj / "game"
        stage_game.mkdir(parents=True, exist_ok=True)

        # 仅复制只读 .rpy 源码至纯 ASCII 沙箱，绝不修改工作区 game/
        copied = 0
        for rpy in sorted(GAME_DIR.glob("*.rpy")):
            shutil.copy2(rpy, stage_game / rpy.name)
            copied += 1

        shutil.copytree(GAME_DIR / "python-packages", stage_game / "python-packages")
        (stage_game / "zz_save_compat_harness.rpy").write_text(HARNESS_RPY, encoding="utf-8")
        result_json = tmp_root / "result.json"

        cmd = [
            str(renpy_exe),
            str(stage_proj),
            "save_compat_test",
            "--fixtures-dir",
            str(FIXTURES_DIR),
            "--result-json",
            str(result_json),
        ]
        if args.generate_baseline:
            cmd.append("--generate-baseline")

        print("=" * 72)
        print("  《汐见风铃与盛夏微光》老存档 Schema 迁移回归测试（Ren'Py 8.5.3）")
        print("=" * 72)
        print(f"  SDK 路径   : {renpy_sdk}")
        print(f"  沙箱脚本数 : {copied} 份 .rpy（只读隔离，零触碰 game/）")
        print(f"  夹具目录   : {FIXTURES_DIR.relative_to(PROJECT_ROOT)}")

        proc = subprocess.run(
            cmd,
            cwd=str(renpy_sdk),
            env=dict(os.environ, RENPY_PATH_TO_SAVES=str(tmp_root / "saves"), SHIOMI_SKIP_AUTO_OTA="1"),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=120,
        )
        if proc.returncode != 0 or not result_json.is_file():
            print("\n[FAIL] Ren'Py 8.5.3 测试进程异常退出！")
            if proc.stdout:
                print("--- STDOUT ---\n" + proc.stdout[-2000:])
            if proc.stderr:
                print("--- STDERR ---\n" + proc.stderr[-2000:])
            return 1

        report = json.loads(result_json.read_text(encoding="utf-8"))
        print(f"  运行时版本 : Ren'Py {report.get('renpy_version')} ｜ CURRENT_SAVE_SCHEMA = {report.get('current_save_schema')}")
        print("-" * 72)
        for case in report.get("cases", []):
            if case["status"] == "PASS":
                print(f"  ✅ PASS | {case['name']} — {case.get('detail', '')}")
            else:
                print(f"  ❌ FAIL | {case['name']} — {case.get('error', '')}")
        print("=" * 72)
        passed = int(report.get("passed", 0))
        failed = int(report.get("failed", 0))
        print(f"  回归结果：{passed} PASS / {failed} FAIL")
        print("=" * 72)
        return 0 if failed == 0 else 1
    finally:
        shutil.rmtree(tmp_root, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
