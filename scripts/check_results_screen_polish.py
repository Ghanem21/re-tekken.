#!/usr/bin/env python3
"""Smoke: phone-readable match-end / win / rematch results chrome."""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GODOT = ROOT / "godot"
STYLE = GODOT / "ui/hud/hud_style.gd"
HUD_GD = GODOT / "ui/hud/match_hud.gd"
HUD_TSCN = GODOT / "ui/hud/match_hud.tscn"

BANNED = ("kazuya", "heihachi", "mishima")

STYLE_MARKERS = [
    r"RESULT_TITLE_SIZE",
    r"REMATCH_MIN",
    r"RESULTS_SCRIM",
    r"RESULTS_PLATE",
    r"apply_results_title",
    r"apply_results_plate",
    r"apply_rematch_cta",
    r"apply_quit_cta",
    r"REMATCH",
    r"QUIT TO MENU",
]

HUD_MARKERS = [
    r"ResultsOverlay",
    r"_show_results",
    r"_hide_results",
    r"apply_rematch_cta",
    r"QuitMenuButton",
    r"_on_quit_menu_pressed",
    r"P1 WINS!",
]

TSCN_MARKERS = [
    r'name="ResultsOverlay"',
    r'name="ResultsScrim"',
    r'name="ResultsPlate"',
    r'name="ResultsTitle"',
    r'name="ResultsScore"',
    r'name="RematchButton"',
    r'name="QuitMenuButton"',
    r'text = "REMATCH"',
    r'text = "QUIT TO MENU"',
    r"Vector2\(340,\s*88\)",
]


def must_contain(path: Path, patterns: list[str]) -> list[str]:
    text = path.read_text(encoding="utf-8") if path.is_file() else ""
    missing = []
    for pat in patterns:
        if re.search(pat, text) is None:
            missing.append(f"{path.relative_to(ROOT)}: missing /{pat}/")
    return missing


def main() -> int:
    errors: list[str] = []
    for path in (STYLE, HUD_GD, HUD_TSCN):
        if not path.is_file():
            errors.append(f"missing {path.relative_to(ROOT)}")

    errors += must_contain(STYLE, STYLE_MARKERS)
    errors += must_contain(HUD_GD, HUD_MARKERS)
    errors += must_contain(HUD_TSCN, TSCN_MARKERS)

    style = STYLE.read_text(encoding="utf-8") if STYLE.is_file() else ""
    m = re.search(r"RESULT_TITLE_SIZE\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 48:
        errors.append("hud_style.gd: RESULT_TITLE_SIZE must be >= 48")
    m = re.search(r"REMATCH_MIN\s*:=\s*Vector2\(([0-9.]+),\s*([0-9.]+)\)", style)
    if m is None or float(m.group(1)) < 340.0 or float(m.group(2)) < 88.0:
        errors.append("hud_style.gd: REMATCH_MIN must be at least 340x88 (match pause CTAs)")

    # Avoid the old cluttered banner·REMATCH mashup as the results CTA.
    hud = HUD_GD.read_text(encoding="utf-8") if HUD_GD.is_file() else ""
    if "·  REMATCH" in hud or "· REMATCH" in hud:
        errors.append("match_hud.gd should not mash rematch into the shout banner")

    blob = "\n".join(
        [p.read_text(encoding="utf-8") for p in (STYLE, HUD_GD, HUD_TSCN) if p.is_file()]
    ).lower()
    for ban in BANNED:
        if ban in blob:
            errors.append(f"banned IP string: {ban!r}")

    if errors:
        print("check_results_screen_polish: FAIL")
        for e in errors:
            print(f" - {e}")
        return 1
    print("check_results_screen_polish: OK (results / rematch chrome)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
