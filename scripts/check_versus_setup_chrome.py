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
HUD_STYLE = GODOT / "ui/hud/hud_style.gd"

BANNED = ("kazuya", "heihachi", "mishima")

GD_MARKERS = [
    r"%ModeBadge",
    r"apply_setup_cta",
    r"apply_setup_badge",
    r"apply_setup_prompt",
    r"apply_select_bio",
    r"_VERSUS_GOLD",
    r"_TRAIN_TEAL",
    r"Versus Setup",
    r"Training Setup",
    r"Back = menu",
    r"PICK P1",
    r"PICK P2",
    r"READY ·",
    r"tap a face",
]

TSCN_MARKERS = [
    r'name="ModeBadge"',
    r'name="StageTitle"',
    r'name="DummyTitle"',
    r"2 · Pick venue",
    r"3 · Practice dummy",
    r"Vector2\(280,\s*72\)",
    r"PICK P1",
]

STYLE_MARKERS = [
    r"SETUP_PROMPT_SIZE",
    r"SETUP_CTA_MIN",
    r"apply_setup_prompt",
    r"apply_setup_cta",
    r"apply_setup_meta",
]


def main() -> int:
    errors: list[str] = []
    for path in (SELECT_GD, SELECT_TSCN, HUD_STYLE):
        if not path.is_file():
            errors.append(f"missing {path.relative_to(ROOT)}")

    gd = SELECT_GD.read_text(encoding="utf-8") if SELECT_GD.is_file() else ""
    tscn = SELECT_TSCN.read_text(encoding="utf-8") if SELECT_TSCN.is_file() else ""
    style = HUD_STYLE.read_text(encoding="utf-8") if HUD_STYLE.is_file() else ""

    for pat in GD_MARKERS:
        if re.search(pat, gd) is None:
            errors.append(f"character_select.gd missing /{pat}/")
    for pat in TSCN_MARKERS:
        if re.search(pat, tscn) is None:
            errors.append(f"character_select.tscn missing /{pat}/")
    for pat in STYLE_MARKERS:
        if re.search(pat, style) is None:
            errors.append(f"hud_style.gd missing /{pat}/")

    m = re.search(r"SETUP_PROMPT_SIZE\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 24:
        errors.append("hud_style.gd: SETUP_PROMPT_SIZE must be >= 24")
    m = re.search(r"SETUP_CTA_MIN\s*:=\s*Vector2\(([0-9.]+),\s*([0-9.]+)\)", style)
    if m is None or float(m.group(1)) < 280.0 or float(m.group(2)) < 72.0:
        errors.append("hud_style.gd: SETUP_CTA_MIN must be at least 280x72")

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
