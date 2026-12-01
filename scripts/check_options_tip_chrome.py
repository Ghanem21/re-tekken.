#!/usr/bin/env python3
"""Smoke: phone-glanceable OPTIONS tip plate on the main menu."""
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
    r"%ModeHint",
    r"%ModeHintPlate",
    r"apply_mode_hint",
    r"apply_mode_hint_plate",
    r"_OPTIONS_TIPS",
    r"_on_options",
]

TSCN_MARKERS = [
    r'name="ModeHintPlate"',
    r'name="ModeHint"',
    r"Vector2\(0,\s*64\)",
    r"font_size = 22",
    r"outline_size = 7",
]

STYLE_MARKERS = [
    r"MODE_HINT_SIZE",
    r"MODE_HINT_OUTLINE",
    r"MODE_HINT_PLATE",
    r"MODE_HINT_PLATE_MIN",
    r"apply_mode_hint",
    r"apply_mode_hint_plate",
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

    m = re.search(r"MODE_HINT_SIZE\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 22:
        errors.append("hud_style.gd: MODE_HINT_SIZE must be >= 22")
    m = re.search(r"MODE_HINT_OUTLINE\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 7:
        errors.append("hud_style.gd: MODE_HINT_OUTLINE must be >= 7")
    m = re.search(r"MODE_HINT_PLATE_MIN\s*:=\s*Vector2\(([0-9.]+),\s*([0-9.]+)\)", style)
    if m is None or float(m.group(2)) < 56.0:
        errors.append("hud_style.gd: MODE_HINT_PLATE_MIN height must be >= 56")

    blob = (gd + "\n" + tscn).lower().replace("re-tekken", "").replace("retekken", "")
    for ban in BANNED:
        if ban in blob:
            errors.append(f"banned IP string: {ban!r}")
    if "tekken" in blob:
        errors.append("banned IP token 'tekken'")

    if errors:
        print("check_options_tip_chrome: FAIL")
        for e in errors:
            print(f" - {e}")
        return 1
    print("check_options_tip_chrome: OK (OPTIONS tip plate readability)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
