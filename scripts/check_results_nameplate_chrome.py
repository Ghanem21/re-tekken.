#!/usr/bin/env python3
"""Smoke: kid-readable results win-quote nameplate via HudStyle floors."""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GODOT = ROOT / "godot"
WIN = GODOT / "training/win_quote.gd"
CHAR = GODOT / "combat/character_def.gd"
HUD_GD = GODOT / "ui/hud/match_hud.gd"
HUD_TSCN = GODOT / "ui/hud/match_hud.tscn"
HUD_STYLE = GODOT / "ui/hud/hud_style.gd"

BANNED = ("kazuya", "heihachi", "mishima", "jin kazama", "nina williams")

WIN_MARKERS = [
    r"class_name WinQuote",
    r"nameplate_for",
    r"quote_for",
    r"DRAW_NAME",
    r"keeps the Cup",
    r"takes the Circuit",
]

CHAR_MARKERS = [
    r"win_quote",
]

GD_MARKERS = [
    r"ResultsNamePlate",
    r"ResultsName",
    r"ResultsQuote",
    r"apply_results_name_plate",
    r"apply_results_name",
    r"apply_results_quote",
    r"WinQuote.nameplate_for",
    r"WinQuote.quote_for",
    r"_show_results_nameplate",
]

TSCN_MARKERS = [
    r'name="ResultsNamePlate"',
    r'name="ResultsName"',
    r'name="ResultsQuote"',
    r"Vector2\(0,\s*88\)",
    r"font_size = 26",
    r"font_size = 20",
]

STYLE_MARKERS = [
    r"RESULT_NAME_SIZE",
    r"RESULT_QUOTE_SIZE",
    r"RESULT_QUOTE_OUTLINE",
    r"RESULT_NAME_PLATE",
    r"RESULT_NAME_PLATE_MIN",
    r"apply_results_name",
    r"apply_results_quote",
    r"apply_results_name_plate",
]


def main() -> int:
    errors: list[str] = []
    for path in (WIN, CHAR, HUD_GD, HUD_TSCN, HUD_STYLE):
        if not path.is_file():
            errors.append(f"missing {path.relative_to(ROOT)}")

    win = WIN.read_text(encoding="utf-8") if WIN.is_file() else ""
    char = CHAR.read_text(encoding="utf-8") if CHAR.is_file() else ""
    gd = HUD_GD.read_text(encoding="utf-8") if HUD_GD.is_file() else ""
    tscn = HUD_TSCN.read_text(encoding="utf-8") if HUD_TSCN.is_file() else ""
    style = HUD_STYLE.read_text(encoding="utf-8") if HUD_STYLE.is_file() else ""

    for pat in WIN_MARKERS:
        if re.search(pat, win) is None:
            errors.append(f"win_quote.gd missing /{pat}/")
    for pat in CHAR_MARKERS:
        if re.search(pat, char) is None:
            errors.append(f"character_def.gd missing /{pat}/")
    for pat in GD_MARKERS:
        if re.search(pat, gd) is None:
            errors.append(f"match_hud.gd missing /{pat}/")
    for pat in TSCN_MARKERS:
        if re.search(pat, tscn) is None:
            errors.append(f"match_hud.tscn missing /{pat}/")
    for pat in STYLE_MARKERS:
        if re.search(pat, style) is None:
            errors.append(f"hud_style.gd missing /{pat}/")

    m = re.search(r"RESULT_NAME_SIZE\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 24:
        errors.append("hud_style.gd: RESULT_NAME_SIZE must be >= 24")
    m = re.search(r"RESULT_QUOTE_SIZE\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 20:
        errors.append("hud_style.gd: RESULT_QUOTE_SIZE must be >= 20")
    m = re.search(r"RESULT_NAME_PLATE_MIN\s*:=\s*Vector2\(([0-9.]+),\s*([0-9.]+)\)", style)
    if m is None or float(m.group(2)) < 72.0:
        errors.append("hud_style.gd: RESULT_NAME_PLATE_MIN height must be >= 72")

    # Quiet plate only — no extra badge/sticker clutter on results.
    if "ResultsBadge" in gd or "ResultsBadge" in tscn:
        errors.append("results nameplate should stay one quiet plate, no badge clutter")

    blob = (win + "\n" + gd + "\n" + tscn).lower().replace("re-tekken", "").replace("retekken", "")
    for ban in BANNED:
        if ban in blob:
            errors.append(f"banned IP string: {ban!r}")
    if "tekken" in blob:
        errors.append("banned IP token 'tekken'")

    if errors:
        print("check_results_nameplate_chrome: FAIL")
        for e in errors:
            print(f" - {e}")
        return 1
    print("check_results_nameplate_chrome: OK (win quote / results nameplate)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
