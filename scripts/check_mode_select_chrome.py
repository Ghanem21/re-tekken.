#!/usr/bin/env python3
"""Smoke: phone-readable mode-select tiles (FIGHT / TRAINING / OPTIONS)."""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GODOT = ROOT / "godot"
MENU_GD = GODOT / "ui/menus/main_menu.gd"
MENU_TSCN = GODOT / "ui/menus/main_menu.tscn"
HUD_STYLE = GODOT / "ui/hud/hud_style.gd"

BANNED = ("kazuya", "heihachi", "mishima", "jin kazama", "nina williams")

GD_MARKERS = [
    r"%FightButton",
    r"%TrainingButton",
    r"%OptionsButton",
    r"%ModeHint",
    r"apply_mode_tile",
    r"apply_mode_hint",
    r"apply_mode_hint_plate",
    r'text = "FIGHT"',
    r'text = "TRAINING"',
    r'text = "OPTIONS"',
    r"_on_options",
    r"_OPTIONS_TIPS",
    r"set_versus",
    r"set_training",
]

TSCN_MARKERS = [
    r'name="FightButton"',
    r'name="TrainingButton"',
    r'name="OptionsButton"',
    r'name="ModeHint"',
    r'name="ModeHintPlate"',
    r'text = "FIGHT"',
    r'text = "TRAINING"',
    r'text = "OPTIONS"',
    r"Vector2\(0,\s*104\)",
    r"Vector2\(0,\s*80\)",
    r"font_size = 36",
    r"font_size = 26",
]

STYLE_MARKERS = [
    r"MODE_TILE_MIN",
    r"MODE_TILE_FONT",
    r"MODE_TILE_OUTLINE",
    r"MODE_FIGHT_FILL",
    r"MODE_TRAIN_FILL",
    r"MODE_OPTIONS_FILL",
    r"MODE_HINT_SIZE",
    r"MODE_HINT_PLATE_MIN",
    r"MODE_HINT_PLATE",
    r"MODE_HINT_PLATE_BORDER",
    r"apply_mode_tile",
    r"apply_mode_hint",
    r"apply_mode_hint_plate",
    # Shared floors stay co-present when mode select touches hud_style.
    r"THROW_BREAK_FLASH_ALPHA",
    r"LAUNCH_FLASH_ALPHA",
    r"JUGGLE_FLASH_ALPHA",
]


def main() -> int:
    errors: list[str] = []
    for path in (MENU_GD, MENU_TSCN, HUD_STYLE):
        if not path.is_file():
            errors.append(f"missing {path.relative_to(ROOT)}")

    gd = MENU_GD.read_text(encoding="utf-8") if MENU_GD.is_file() else ""
    tscn = MENU_TSCN.read_text(encoding="utf-8") if MENU_TSCN.is_file() else ""
    style = HUD_STYLE.read_text(encoding="utf-8") if HUD_STYLE.is_file() else ""

    for pat in GD_MARKERS:
        if re.search(pat, gd) is None:
            errors.append(f"main_menu.gd missing /{pat}/")
    for pat in TSCN_MARKERS:
        if re.search(pat, tscn) is None:
            errors.append(f"main_menu.tscn missing /{pat}/")
    for pat in STYLE_MARKERS:
        if re.search(pat, style) is None:
            errors.append(f"hud_style.gd missing /{pat}/")

    m = re.search(r"MODE_TILE_MIN\s*:=\s*Vector2\(([0-9.]+),\s*([0-9.]+)\)", style)
    if m is None or float(m.group(2)) < 104.0:
        errors.append("hud_style.gd: MODE_TILE_MIN height must be >= 104")
    m = re.search(r"MODE_TILE_FONT\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 36:
        errors.append("hud_style.gd: MODE_TILE_FONT must be >= 36")
    m = re.search(r"MODE_TILE_OUTLINE\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 7:
        errors.append("hud_style.gd: MODE_TILE_OUTLINE must be >= 7")
    m = re.search(r"MODE_HINT_SIZE\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 26:
        errors.append("hud_style.gd: MODE_HINT_SIZE must be >= 26")
    m = re.search(r"MODE_HINT_PLATE_MIN\s*:=\s*Vector2\(([0-9.]+),\s*([0-9.]+)\)", style)
    if m is None or float(m.group(2)) < 80.0:
        errors.append("hud_style.gd: MODE_HINT_PLATE_MIN height must be >= 80")
    alpha = re.search(
        r"MODE_HINT_PLATE\s*:=\s*Color\(\s*[0-9.]+,\s*[0-9.]+,\s*[0-9.]+,\s*([0-9.]+)\s*\)",
        style,
    )
    if alpha is None or float(alpha.group(1)) < 0.86:
        errors.append("hud_style.gd: MODE_HINT_PLATE alpha must be >= 0.86")
    border_a = re.search(
        r"MODE_HINT_PLATE_BORDER\s*:=\s*Color\(\s*[0-9.]+,\s*[0-9.]+,\s*[0-9.]+,\s*([0-9.]+)\s*\)",
        style,
    )
    if border_a is None or float(border_a.group(1)) < 0.55:
        errors.append("hud_style.gd: MODE_HINT_PLATE_BORDER alpha must be >= 0.55")
    if border_a is not None and float(border_a.group(1)) > 0.86:
        errors.append("hud_style.gd: MODE_HINT_PLATE_BORDER alpha must stay under soft-wash ≤0.86")
    # #151 DUMMY_STATE_PLATE_BORDER coexistence floor.
    dummy_border = re.search(
        r"DUMMY_STATE_PLATE_BORDER\s*:=\s*Color\(\s*[0-9.]+,\s*[0-9.]+,\s*[0-9.]+,\s*([0-9.]+)\s*\)",
        style,
    )
    if dummy_border is None or float(dummy_border.group(1)) < 0.55:
        errors.append(
            "hud_style.gd: DUMMY_STATE_PLATE_BORDER alpha must remain >= 0.55 (coexist)"
        )

    # Kid-readable mode labels present; avoid opaque VERSUS-only chrome.
    if re.search(r'text = "VERSUS"', tscn) is not None:
        errors.append("main_menu.tscn still uses VERSUS — prefer FIGHT for phones")

    blob = (gd + "\n" + tscn).lower().replace("re-tekken", "").replace("retekken", "")
    for ban in BANNED:
        if ban in blob:
            errors.append(f"banned IP string: {ban!r}")
    if "tekken" in blob:
        errors.append("banned IP token 'tekken'")

    if errors:
        print("check_mode_select_chrome: FAIL")
        for e in errors:
            print(f" - {e}")
        return 1
    print(
        "check_mode_select_chrome: OK "
        "(MODE_HINT_PLATE_BORDER α0.55; DUMMY_STATE_PLATE_BORDER α0.55 coexist)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
