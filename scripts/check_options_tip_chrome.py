#!/usr/bin/env python3
"""Smoke: kid-readable OPTIONS tip plate on the main menu (quiet HudStyle floors)."""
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
    r"pulse_mode_hint",
    r"_OPTIONS_TIPS",
    r"_on_options",
    r"_tick_hint_pulse",
    r"_hint_pulse",
]

TSCN_MARKERS = [
    r'name="ModeHintPlate"',
    r'name="ModeHint"',
    r"Vector2\(0,\s*72\)",
    r"font_size = 24",
    r"outline_size = 8",
]

STYLE_MARKERS = [
    r"MODE_HINT_SIZE",
    r"MODE_HINT_OUTLINE",
    r"MODE_HINT_PLATE",
    r"MODE_HINT_PLATE_MIN",
    r"MODE_HINT_PULSE",
    r"apply_mode_hint",
    r"apply_mode_hint_plate",
    r"pulse_mode_hint",
    # Shared floors stay co-present when options tip touches hud_style.
    r"RESULTS_CTA_PLATE",
    r"KD_FLASH_ALPHA",
    r"JUMP_FLASH_ALPHA",
    r"THROW_BREAK_FLASH_ALPHA",
    r"THROW_FLASH_ALPHA",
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
    if m is None or int(m.group(1)) < 24:
        errors.append("hud_style.gd: MODE_HINT_SIZE must be >= 24")
    m = re.search(r"MODE_HINT_OUTLINE\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 8:
        errors.append("hud_style.gd: MODE_HINT_OUTLINE must be >= 8")
    m = re.search(r"MODE_HINT_PLATE_MIN\s*:=\s*Vector2\(([0-9.]+),\s*([0-9.]+)\)", style)
    if m is None or float(m.group(2)) < 72.0:
        errors.append("hud_style.gd: MODE_HINT_PLATE_MIN height must be >= 72")
    alpha = re.search(
        r"MODE_HINT_PLATE\s*:=\s*Color\(\s*[0-9.]+,\s*[0-9.]+,\s*[0-9.]+,\s*([0-9.]+)\s*\)",
        style,
    )
    if alpha is None or float(alpha.group(1)) < 0.84:
        errors.append("hud_style.gd: MODE_HINT_PLATE alpha must be >= 0.84")
    m = re.search(r"MODE_HINT_PULSE\s*:=\s*([0-9.]+)", style)
    if m is None or float(m.group(1)) < 0.12 or float(m.group(1)) > 0.28:
        errors.append("hud_style.gd: MODE_HINT_PULSE must stay soft in [0.12, 0.28]")

    tip_count = len(re.findall(r'"OPTIONS ·', gd))
    if tip_count < 3:
        errors.append("main_menu.gd: need at least 3 OPTIONS tips")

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
    print("check_options_tip_chrome: OK (OPTIONS tip plate; MODE_HINT + THROW floors coexist)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
