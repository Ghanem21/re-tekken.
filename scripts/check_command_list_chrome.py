#!/usr/bin/env python3
"""Smoke: kid-readable pause command / move list via HudStyle floors."""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GODOT = ROOT / "godot"
CMD = GODOT / "training/command_list.gd"
PAUSE_GD = GODOT / "ui/menus/pause_menu.gd"
PAUSE_TSCN = GODOT / "ui/menus/pause_menu.tscn"
HUD_STYLE = GODOT / "ui/hud/hud_style.gd"
COMBO = GODOT / "training/combo_hint.gd"

BANNED = ("kazuya", "heihachi", "mishima", "jin kazama", "nina williams")

CMD_MARKERS = [
    r"class_name CommandList",
    r"YOUR MOVES",
    r"rows_for",
    r"body_for",
    r"ComboHint.primary_line",
    r"MAX_ROWS",
]

GD_MARKERS = [
    r"%MoveListPlate",
    r"%MoveListTitle",
    r"%MoveListRows",
    r"apply_move_list_plate",
    r"apply_move_list_title",
    r"apply_move_list_rows",
    r"CommandList.body_for",
    r"_refresh_move_list",
    r"MatchSetup.p1_character",
]

TSCN_MARKERS = [
    r'name="MoveListPlate"',
    r'name="MoveListTitle"',
    r'name="MoveListRows"',
    r'text = "YOUR MOVES"',
    r"Vector2\(0,\s*188\)",
    r"font_size = 24",
    r"font_size = 22",
    r"outline_size = 7",
]

STYLE_MARKERS = [
    r"MOVE_LIST_TITLE_SIZE",
    r"MOVE_LIST_ROW_SIZE",
    r"MOVE_LIST_ROW_OUTLINE",
    r"MOVE_LIST_PLATE",
    r"MOVE_LIST_PLATE_BORDER",
    r"MOVE_LIST_PLATE_MIN",
    r"LOAD_TIP_PLATE_BORDER",
    r"apply_move_list_title",
    r"apply_move_list_rows",
    r"apply_move_list_plate",
    # Shared floors stay co-present when move list touches hud_style.
    r"LOAD_TIP_PLATE_MIN",
    r"SETUP_CTA_MIN",
    r"COUNTER_FLASH_ALPHA",
    r"COUNTER_PLATE_MIN",
]


def main() -> int:
    errors: list[str] = []
    for path in (CMD, PAUSE_GD, PAUSE_TSCN, HUD_STYLE, COMBO):
        if not path.is_file():
            errors.append(f"missing {path.relative_to(ROOT)}")

    cmd = CMD.read_text(encoding="utf-8") if CMD.is_file() else ""
    gd = PAUSE_GD.read_text(encoding="utf-8") if PAUSE_GD.is_file() else ""
    tscn = PAUSE_TSCN.read_text(encoding="utf-8") if PAUSE_TSCN.is_file() else ""
    style = HUD_STYLE.read_text(encoding="utf-8") if HUD_STYLE.is_file() else ""
    combo = COMBO.read_text(encoding="utf-8") if COMBO.is_file() else ""

    for pat in CMD_MARKERS:
        if re.search(pat, cmd) is None:
            errors.append(f"command_list.gd missing /{pat}/")
    for pat in GD_MARKERS:
        if re.search(pat, gd) is None:
            errors.append(f"pause_menu.gd missing /{pat}/")
    for pat in TSCN_MARKERS:
        if re.search(pat, tscn) is None:
            errors.append(f"pause_menu.tscn missing /{pat}/")
    for pat in STYLE_MARKERS:
        if re.search(pat, style) is None:
            errors.append(f"hud_style.gd missing /{pat}/")

    m = re.search(r"MOVE_LIST_TITLE_SIZE\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 24:
        errors.append("hud_style.gd: MOVE_LIST_TITLE_SIZE must be >= 24")
    m = re.search(r"MOVE_LIST_ROW_SIZE\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 22:
        errors.append("hud_style.gd: MOVE_LIST_ROW_SIZE must be >= 22")
    m = re.search(r"MOVE_LIST_ROW_OUTLINE\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 7:
        errors.append("hud_style.gd: MOVE_LIST_ROW_OUTLINE must be >= 7")
    m = re.search(r"MOVE_LIST_PLATE_MIN\s*:=\s*Vector2\(([0-9.]+),\s*([0-9.]+)\)", style)
    if m is None or float(m.group(2)) < 188.0:
        errors.append("hud_style.gd: MOVE_LIST_PLATE_MIN height must be >= 188")
    alpha = re.search(
        r"MOVE_LIST_PLATE\s*:=\s*Color\(\s*[0-9.]+,\s*[0-9.]+,\s*[0-9.]+,\s*([0-9.]+)\s*\)",
        style,
    )
    if alpha is None or float(alpha.group(1)) < 0.86:
        errors.append("hud_style.gd: MOVE_LIST_PLATE alpha must be >= 0.86")
    move_border = re.search(
        r"MOVE_LIST_PLATE_BORDER\s*:=\s*Color\(\s*[0-9.]+,\s*[0-9.]+,\s*[0-9.]+,\s*([0-9.]+)\s*\)",
        style,
    )
    if move_border is None or float(move_border.group(1)) < 0.55:
        errors.append("hud_style.gd: MOVE_LIST_PLATE_BORDER alpha must be >= 0.55")
    if move_border is not None and float(move_border.group(1)) > 0.86:
        errors.append("hud_style.gd: MOVE_LIST_PLATE_BORDER alpha must stay under soft-wash ≤0.86")
    tip_border = re.search(
        r"LOAD_TIP_PLATE_BORDER\s*:=\s*Color\(\s*[0-9.]+,\s*[0-9.]+,\s*[0-9.]+,\s*([0-9.]+)\s*\)",
        style,
    )
    if tip_border is None or float(tip_border.group(1)) < 0.55:
        errors.append("hud_style.gd: LOAD_TIP_PLATE_BORDER alpha must be >= 0.55 (peer)")
    if tip_border is not None and float(tip_border.group(1)) > 0.86:
        errors.append("hud_style.gd: LOAD_TIP_PLATE_BORDER alpha must stay under soft-wash ≤0.86")
    # #147 RESULT_NAME_PLATE_BORDER coexistence floor.
    result_border = re.search(
        r"RESULT_NAME_PLATE_BORDER\s*:=\s*Color\(\s*[0-9.]+,\s*[0-9.]+,\s*[0-9.]+,\s*([0-9.]+)\s*\)",
        style,
    )
    if result_border is None or float(result_border.group(1)) < 0.55:
        errors.append("hud_style.gd: RESULT_NAME_PLATE_BORDER alpha must remain >= 0.55 (coexist)")

    m = re.search(r"MAX_ROWS\s*:=\s*(\d+)", cmd)
    if m is None or int(m.group(1)) > 12:
        errors.append("command_list.gd MAX_ROWS should be <= 12 (no clutter)")

    # No arrow-glyph clutter on phone command rows.
    if "→" in cmd or "↗" in cmd or "↓+" in cmd:
        errors.append("command_list.gd still uses glyph/arrow notation")
    if "input_label" not in combo:
        errors.append("combo_hint.gd must keep input_label for command rows")

    blob = (cmd + "\n" + gd + "\n" + tscn).lower().replace("re-tekken", "").replace("retekken", "")
    for ban in BANNED:
        if ban in blob:
            errors.append(f"banned IP string: {ban!r}")
    if "tekken" in blob:
        errors.append("banned IP token 'tekken'")

    if errors:
        print("check_command_list_chrome: FAIL")
        for e in errors:
            print(f" - {e}")
        return 1
    print(
        "check_command_list_chrome: OK "
        "(MOVE_LIST + LOAD_TIP plate borders α0.55; RESULT_NAME_PLATE_BORDER α0.55 coexist)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
