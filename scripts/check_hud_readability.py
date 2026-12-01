#!/usr/bin/env python3
"""Static smoke for phone-readable match HUD + audio stub wiring."""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GODOT = ROOT / "godot"

REQUIRED = [
    GODOT / "ui" / "hud" / "hud_style.gd",
    GODOT / "ui" / "hud" / "damage_pop.gd",
    GODOT / "ui" / "hud" / "match_hud.gd",
    GODOT / "ui" / "hud" / "match_hud.tscn",
    GODOT / "audio" / "combat_sfx.gd",
]


def must_contain(path: Path, patterns: list[str]) -> list[str]:
    text = path.read_text(encoding="utf-8")
    missing = []
    for pat in patterns:
        if re.search(pat, text, re.MULTILINE) is None:
            missing.append(f"{path.relative_to(ROOT)}: missing /{pat}/")
    return missing


def main() -> int:
    errors: list[str] = []
    for path in REQUIRED:
        if not path.is_file():
            errors.append(f"missing file: {path.relative_to(ROOT)}")
    if errors:
        for e in errors:
            print(e, file=sys.stderr)
        return 1

    errors += must_contain(
        GODOT / "ui" / "hud" / "hud_style.gd",
        [
            r"class_name HudStyle",
            r"apply_outlined_label",
            r"apply_health_bar",
            r"apply_banner",
            r"apply_name_label",
            r"apply_timer_label",
            r"apply_round_label",
            r"apply_health_plate",
            r"apply_timer_plate",
            r"BANNER_SIZE",
            r"BANNER_KO",
            r"BAR_HEIGHT",
            r"TIMER_SIZE",
            r"NAME_SIZE",
            r"outline_size",
            r"SELECT_CELL_MIN",
            r"apply_select_cell",
            r"BUTTON_SIZE",
            r"BUTTON_BORDER",
            r"BUTTON_BORDER_WIDTH",
            r"PLATE_BORDER_WIDTH",
            r"apply_button",
            r"STAGE_OUTLINE",
            r"FREEZE_FLASH_FOV_MAX",
        ],
    )
    hud_style = (GODOT / "ui" / "hud" / "hud_style.gd").read_text(encoding="utf-8")
    m = re.search(r"BANNER_SIZE\s*:=\s*(\d+)", hud_style)
    if m is None or int(m.group(1)) < 64:
        errors.append("hud_style.gd: BANNER_SIZE must be >= 64 for phone shout readability")
    m = re.search(r"BANNER_OUTLINE\s*:=\s*(\d+)", hud_style)
    if m is None or int(m.group(1)) < 14:
        errors.append("hud_style.gd: BANNER_OUTLINE must be >= 14")
    if "BANNER_TIME" not in hud_style or "apply_banner_plate" not in hud_style:
        errors.append("hud_style.gd: missing BANNER_TIME / apply_banner_plate for TIME callouts")
    if "BANNER_PLATE_MIN" not in hud_style:
        errors.append("hud_style.gd: missing BANNER_PLATE_MIN for quiet shout wash")
    m = re.search(r"TIMER_SIZE\s*:=\s*(\d+)", hud_style)
    if m is None or int(m.group(1)) < 52:
        errors.append("hud_style.gd: TIMER_SIZE must be >= 52 for phone clock glance")
    if "TIMER_PLATE_MIN" not in hud_style or "TIMER_PLATE_URGENT" not in hud_style:
        errors.append("hud_style.gd: missing TIMER_PLATE_MIN / TIMER_PLATE_URGENT for quiet clock wash")
    m = re.search(r"NAME_SIZE\s*:=\s*(\d+)", hud_style)
    if m is None or int(m.group(1)) < 28:
        errors.append("hud_style.gd: NAME_SIZE must be >= 28 for phone fighter nameplates")
    if "MATCH_NAME_PLATE_MIN" not in hud_style or "apply_match_name_plate" not in hud_style:
        errors.append("hud_style.gd: missing MATCH_NAME_PLATE_MIN / apply_match_name_plate")
    m = re.search(r"BAR_HEIGHT\s*:=\s*(\d+)", hud_style)
    if m is None or int(m.group(1)) < 40:
        errors.append("hud_style.gd: BAR_HEIGHT must be >= 40 for phone life-bar glance")
    if "HEALTH_PLATE_MIN" not in hud_style or "BAR_BORDER_WIDTH" not in hud_style:
        errors.append("hud_style.gd: missing HEALTH_PLATE_MIN / BAR_BORDER_WIDTH for quiet life wash")
    m = re.search(r"ROUND_SIZE\s*:=\s*(\d+)", hud_style)
    if m is None or int(m.group(1)) < 24:
        errors.append("hud_style.gd: ROUND_SIZE must be >= 24 for phone round-win pips")
    if "ROUND_PLATE_MIN" not in hud_style or "format_win_pips" not in hud_style:
        errors.append("hud_style.gd: missing ROUND_PLATE_MIN / format_win_pips for pip chrome")
    m = re.search(r"STAGE_SIZE\s*:=\s*(\d+)", hud_style)
    if m is None or int(m.group(1)) < 20:
        errors.append("hud_style.gd: STAGE_SIZE must be >= 20 for phone stage caption")
    m = re.search(r"STAGE_OUTLINE\s*:=\s*(\d+)", hud_style)
    if m is None or int(m.group(1)) < 7:
        errors.append("hud_style.gd: STAGE_OUTLINE must be >= 7")
    m = re.search(r"BUTTON_SIZE\s*:=\s*(\d+)", hud_style)
    if m is None or int(m.group(1)) < 20:
        errors.append("hud_style.gd: BUTTON_SIZE must be >= 20 for phone match buttons")
    button_border = re.search(
        r"BUTTON_BORDER\s*:=\s*Color\(\s*[0-9.]+,\s*[0-9.]+,\s*[0-9.]+,\s*([0-9.]+)\s*\)",
        hud_style,
    )
    if button_border is None or float(button_border.group(1)) < 0.55:
        errors.append("hud_style.gd: BUTTON_BORDER alpha must be >= 0.55")
    if button_border is not None and float(button_border.group(1)) > 0.86:
        errors.append("hud_style.gd: BUTTON_BORDER alpha must stay under soft-wash ≤0.86")
    if "normal.border_color = BUTTON_BORDER" not in hud_style:
        errors.append("hud_style.gd: apply_button must use BUTTON_BORDER (no inline rim)")
    m = re.search(r"BUTTON_BORDER_WIDTH\s*:=\s*(\d+)", hud_style)
    if m is None or int(m.group(1)) < 3:
        errors.append("hud_style.gd: BUTTON_BORDER_WIDTH must be >= 3")
    if "normal.set_border_width_all(BUTTON_BORDER_WIDTH)" not in hud_style:
        errors.append("hud_style.gd: apply_button must use BUTTON_BORDER_WIDTH")
    m = re.search(r"PLATE_BORDER_WIDTH\s*:=\s*(\d+)", hud_style)
    if m is None or int(m.group(1)) < 3:
        errors.append("hud_style.gd: PLATE_BORDER_WIDTH must be >= 3 for plate helper peers")
    plate_peer_uses = len(re.findall(r"set_border_width_all\(PLATE_BORDER_WIDTH\)", hud_style))
    if plate_peer_uses < 6:
        errors.append(
            "hud_style.gd: expected ≥6 plate helpers on PLATE_BORDER_WIDTH "
            f"(match/dummy/mode/tip/list/result), found {plate_peer_uses}"
        )
    # #153 BUTTON_BORDER + #154 PLATE_BORDER_WIDTH coexistence floors.
    if button_border is None or float(button_border.group(1)) < 0.55:
        errors.append("hud_style.gd: BUTTON_BORDER alpha must remain >= 0.55 (coexist)")
    m = re.search(r"PLATE_BORDER_WIDTH\s*:=\s*(\d+)", hud_style)
    if m is None or int(m.group(1)) < 3:
        errors.append("hud_style.gd: PLATE_BORDER_WIDTH must remain >= 3 (coexist)")
    # #152 MODE_HINT_PLATE_BORDER coexistence floor.
    mode_border = re.search(
        r"MODE_HINT_PLATE_BORDER\s*:=\s*Color\(\s*[0-9.]+,\s*[0-9.]+,\s*[0-9.]+,\s*([0-9.]+)\s*\)",
        hud_style,
    )
    if mode_border is None or float(mode_border.group(1)) < 0.55:
        errors.append("hud_style.gd: MODE_HINT_PLATE_BORDER alpha must remain >= 0.55 (coexist)")
    # #139 STAGE_SIZE + #136 FREEZE_FLASH_FOV_MAX coexistence floors.
    m = re.search(r"STAGE_SIZE\s*:=\s*(\d+)", hud_style)
    if m is None or int(m.group(1)) < 20:
        errors.append("hud_style.gd: STAGE_SIZE must remain >= 20 (coexist)")
    m = re.search(r"FREEZE_FLASH_FOV_MAX\s*:=\s*([0-9.]+)", hud_style)
    if m is None or abs(float(m.group(1)) - 4.0) > 1e-6:
        errors.append("hud_style.gd: FREEZE_FLASH_FOV_MAX must remain 4.0 (coexist)")
    errors += must_contain(
        GODOT / "ui" / "hud" / "damage_pop.gd",
        [r"class_name DamagePop", r"func spawn", r"apply_damage_pop"],
    )
    errors += must_contain(
        GODOT / "ui" / "hud" / "match_hud.gd",
        [
            r"_apply_readability",
            r"DamagePop.spawn",
            r"CombatSfx",
            r"HudStyle",
            r"_show_banner",
            r"FIGHT!",
            r"ROUND %d START",
            r"KO ·",
            r"TIME",
            r"last_round_end_reason",
            r"BannerPlate",
            r"TimerPlate",
            r"StunPlate",
            r"_show_stun_cue",
            r"apply_timer_label",
            r"apply_health_plate",
            r"apply_banner_plate",
            r"ResultsOverlay",
            r"_show_results",
            r"apply_rematch_cta",
            r"apply_button",
        ],
    )
    director = (GODOT / "combat" / "match_director.gd").read_text(encoding="utf-8")
    if "last_round_end_reason" not in director or '&"time"' not in director:
        errors.append("match_director.gd: missing timeout TIME reason wiring")
    errors += must_contain(
        GODOT / "ui" / "hud" / "match_hud.tscn",
        [
            r'name="HealthPlate"',
            r'name="TimerPlate"',
            r'name="StageLabel"',
            r'name="BannerPlate"',
            r'name="StunPlate"',
            r'name="StunLabel"',
            r'name="ResultsOverlay"',
            r'name="RematchButton"',
            r'name="CombatSfx"',
            r"combat_sfx.gd",
            r"font_size = 20",
        ],
    )
    tscn = (GODOT / "ui" / "hud" / "match_hud.tscn").read_text(encoding="utf-8")
    stage_block = re.search(
        r'\[node name="StageLabel"[^\]]*\].*?(?=\n\[node |\Z)',
        tscn,
        re.S,
    )
    if stage_block is None:
        errors.append("match_hud.tscn: StageLabel block missing")
    else:
        fs = re.search(r"font_size\s*=\s*(\d+)", stage_block.group(0))
        if fs is None or int(fs.group(1)) < 20:
            errors.append("match_hud.tscn: StageLabel font_size must be >= 20")
        ol = re.search(r"outline_size\s*=\s*(\d+)", stage_block.group(0))
        if ol is None or int(ol.group(1)) < 7:
            errors.append("match_hud.tscn: StageLabel outline_size must be >= 7")
    for btn_name in ("PauseButton", "CpuToggle"):
        btn_block = re.search(
            rf'\[node name="{btn_name}"[^\]]*\].*?(?=\n\[node |\Z)',
            tscn,
            re.S,
        )
        if btn_block is None:
            errors.append(f"match_hud.tscn: {btn_name} block missing")
        else:
            fs = re.search(r"font_size\s*=\s*(\d+)", btn_block.group(0))
            if fs is None or int(fs.group(1)) < 20:
                errors.append(f"match_hud.tscn: {btn_name} font_size must be >= 20")
    match_gd = (GODOT / "ui" / "hud" / "match_hud.gd").read_text(encoding="utf-8")
    if "HudStyle.STAGE_OUTLINE" not in match_gd:
        errors.append("match_hud.gd: stage caption must apply HudStyle.STAGE_OUTLINE")
    errors += must_contain(
        GODOT / "audio" / "combat_sfx.gd",
        [r"class_name CombatSfx", r"play_hit", r"cue_requested"],
    )

    for rel in ("ui/hud/hud_style.gd", "ui/hud/match_hud.gd", "audio/combat_sfx.gd"):
        text = (GODOT / rel).read_text(encoding="utf-8").lower()
        for banned in ("kazuya", "heihachi", "mishima", "tekken", "electric wind"):
            if banned in text:
                errors.append(f"{rel}: banned IP string '{banned}'")

    if errors:
        for e in errors:
            print(e, file=sys.stderr)
        print(f"check_hud_readability: {len(errors)} failure(s)", file=sys.stderr)
        return 1
    print(
        "check_hud_readability: OK "
        "(BUTTON_BORDER_WIDTH ≥3; PLATE_BORDER_WIDTH ≥3 coexist; "
        "BUTTON_BORDER ≥0.55 coexist; MODE_HINT_PLATE_BORDER ≥0.55 coexist; "
        "STAGE_OUTLINE 7; STAGE_SIZE 20 + FREEZE_FLASH_FOV_MAX 4.0 coexist)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
