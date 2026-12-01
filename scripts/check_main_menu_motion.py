#!/usr/bin/env python3
"""Smoke: light idle/focus motion on the main menu (phones, no clutter)."""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GODOT = ROOT / "godot"
MENU_GD = GODOT / "ui/menus/main_menu.gd"
MENU_TSCN = GODOT / "ui/menus/main_menu.tscn"

BANNED = ("kazuya", "heihachi", "mishima", "jin kazama", "nina williams")

GD_MARKERS = [
    r"func _idle_brand_motion",
    r"func _idle_atmosphere_motion",
    r"func _focus_cta_motion",
    r"func _apply_cta_pulse",
    r"func _tick_focus_pulse",
    r"_fight_focus",
    r"_training_focus",
    r"_options_focus",
    r"%AtmosphereFloor",
    r"%ArenaBand",
    r"pivot_offset",
    r"focus_entered",
]

TSCN_MARKERS = [
    r'name="AtmosphereFloor"',
    r'name="ArenaBand"',
    r'unique_name_in_owner = true',
]


def main() -> int:
    errors: list[str] = []
    for path in (MENU_GD, MENU_TSCN):
        if not path.is_file():
            errors.append(f"missing {path.relative_to(ROOT)}")

    gd = MENU_GD.read_text(encoding="utf-8") if MENU_GD.is_file() else ""
    tscn = MENU_TSCN.read_text(encoding="utf-8") if MENU_TSCN.is_file() else ""

    for pat in GD_MARKERS:
        if re.search(pat, gd) is None:
            errors.append(f"main_menu.gd missing /{pat}/")
    for pat in TSCN_MARKERS:
        if re.search(pat, tscn) is None:
            errors.append(f"main_menu.tscn missing /{pat}/")

    # Idle + focus both present; keep motion amplitude phone-safe (no huge scale).
    if re.search(r"0\.045\s*\*\s*pulse|0\.04\s*\*\s*sin", gd) is None:
        errors.append("main_menu.gd should keep light pulse amplitudes for phones")

    blob = (gd + "\n" + tscn).lower().replace("re-tekken", "").replace("retekken", "")
    for ban in BANNED:
        if ban in blob:
            errors.append(f"banned IP string: {ban!r}")
    if "tekken" in blob:
        errors.append("banned IP token 'tekken'")

    if errors:
        print("check_main_menu_motion: FAIL")
        for e in errors:
            print(f" - {e}")
        return 1
    print("check_main_menu_motion: OK (idle/focus menu motion)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
