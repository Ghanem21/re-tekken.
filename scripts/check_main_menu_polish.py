#!/usr/bin/env python3
"""Smoke: brand-first, phone-readable main menu composition (original IP)."""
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
    r"apply_mode_tile",
    r"%Brand",
    r"%CircuitTag",
    r"%RailSweep",
    r"%FightButton",
    r"%OptionsButton",
    r"set_versus",
    r"set_training",
    r"_phase",
    r"_idle_brand_motion",
    r"_focus_cta_motion",
]

TSCN_MARKERS = [
    r'text = "RE-TEKKEN"',
    r'text = "AEGIS CIRCUIT"',
    r'name="FightButton"',
    r'name="TrainingButton"',
    r'name="OptionsButton"',
    r'name="AtmosphereTop"',
    r'name="RailLeft"',
    r'name="CTAGroup"',
    r"font_size = 64",
]


def main() -> int:
    errors: list[str] = []
    for path in (MENU_GD, MENU_TSCN):
        if not path.is_file():
            errors.append(f"missing {path.relative_to(ROOT)}")

    gd = MENU_GD.read_text(encoding="utf-8")
    tscn = MENU_TSCN.read_text(encoding="utf-8")

    for pat in GD_MARKERS:
        if re.search(pat, gd) is None:
            errors.append(f"main_menu.gd missing /{pat}/")
    for pat in TSCN_MARKERS:
        if re.search(pat, tscn) is None:
            errors.append(f"main_menu.tscn missing /{pat}/")

    # Brand must out-size mode buttons (hero test).
    brand_sizes = [int(x) for x in re.findall(r"font_size = (\d+)", tscn)]
    if not brand_sizes or max(brand_sizes) < 56:
        errors.append("main menu brand font too small for hero presence")

    # Mode tiles stay thumb-tall for phones.
    if "custom_minimum_size = Vector2(0, 104)" not in tscn:
        errors.append("mode CTAs should be at least 104px tall for phone thumbs")

    # Working title / UID slug may contain retekken; strip those before ban scan.
    blob = (gd + "\n" + tscn).lower().replace("re-tekken", "").replace("retekken", "")
    for ban in BANNED:
        if ban in blob:
            errors.append(f"banned IP string: {ban!r}")
    if "tekken" in blob:
        errors.append("banned IP token 'tekken' outside working title")

    if errors:
        print("check_main_menu_polish: FAIL")
        for e in errors:
            print(f" - {e}")
        return 1
    print("check_main_menu_polish: OK (brand-first main menu)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
