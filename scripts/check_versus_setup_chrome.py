#!/usr/bin/env python3
"""Smoke: phone-readable versus/training setup chrome on character select."""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GODOT = ROOT / "godot"
SELECT_GD = GODOT / "ui/menus/character_select.gd"
SELECT_TSCN = GODOT / "ui/menus/character_select.tscn"

BANNED = ("kazuya", "heihachi", "mishima")

GD_MARKERS = [
    r"%ModeBadge",
    r"_style_cta_button",
    r"_style_badge_label",
    r"_VERSUS_GOLD",
    r"_TRAIN_TEAL",
    r"Versus Setup",
    r"Training Setup",
    r"Back = menu",
]

TSCN_MARKERS = [
    r'name="ModeBadge"',
    r'name="StageTitle"',
    r'name="DummyTitle"',
    r"2 · Pick venue",
    r"3 · Practice dummy",
    r"Vector2\(240,\s*64\)",
]


def main() -> int:
    errors: list[str] = []
    for path in (SELECT_GD, SELECT_TSCN):
        if not path.is_file():
            errors.append(f"missing {path.relative_to(ROOT)}")

    gd = SELECT_GD.read_text(encoding="utf-8") if SELECT_GD.is_file() else ""
    tscn = SELECT_TSCN.read_text(encoding="utf-8") if SELECT_TSCN.is_file() else ""

    for pat in GD_MARKERS:
        if re.search(pat, gd) is None:
            errors.append(f"character_select.gd missing /{pat}/")
    for pat in TSCN_MARKERS:
        if re.search(pat, tscn) is None:
            errors.append(f"character_select.tscn missing /{pat}/")

    blob = (gd + "\n" + tscn).lower().replace("re-tekken", "").replace("retekken", "")
    for ban in BANNED:
        if ban in blob:
            errors.append(f"banned IP string: {ban!r}")
    if "tekken" in blob:
        errors.append("banned IP token 'tekken'")

    if errors:
        print("check_versus_setup_chrome: FAIL")
        for e in errors:
            print(f" - {e}")
        return 1
    print("check_versus_setup_chrome: OK (versus/training setup chrome)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
