#!/usr/bin/env python3
"""Smoke: kid-readable match combo HIT counter via HudStyle floors + quiet plate."""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GODOT = ROOT / "godot"
HUD_GD = GODOT / "ui/hud/match_hud.gd"
HUD_TSCN = GODOT / "ui/hud/match_hud.tscn"
HUD_STYLE = GODOT / "ui/hud/hud_style.gd"

BANNED = ("kazuya", "heihachi", "mishima", "jin kazama", "nina williams")

GD_MARKERS = [
    r"ComboPlate",
    r"combo_plate",
    r"combo_label",
    r"apply_combo_count_plate",
    r"apply_combo_count_label",
    r"format_combo_count",
    r"_note_combo_hit",
    r"_tick_combo_counter",
    r"_refresh_combo_counter",
    r"format_combo_count",
]

TSCN_MARKERS = [
    r'name="ComboPlate"',
    r'name="ComboLabel"',
    r"font_size = 36",
]

STYLE_MARKERS = [
    r"COMBO_COUNT_SIZE",
    r"COMBO_COUNT_OUTLINE",
    r"COMBO_COUNT_FG",
    r"COMBO_COUNT_PLATE_MIN",
    r"COMBO_COUNT_PLATE",
    r"COMBO_COUNT_SHOW_MIN",
    r"format_combo_count",
    r"apply_combo_count_plate",
    r"apply_combo_count_label",
    r"%d HITS",
]


def main() -> int:
    errors: list[str] = []
    for path in (HUD_GD, HUD_TSCN, HUD_STYLE):
        if not path.is_file():
            errors.append(f"missing {path.relative_to(ROOT)}")

    gd = HUD_GD.read_text(encoding="utf-8") if HUD_GD.is_file() else ""
    tscn = HUD_TSCN.read_text(encoding="utf-8") if HUD_TSCN.is_file() else ""
    style = HUD_STYLE.read_text(encoding="utf-8") if HUD_STYLE.is_file() else ""

    for pat in GD_MARKERS:
        if re.search(pat, gd) is None:
            errors.append(f"match_hud.gd missing /{pat}/")
    for pat in TSCN_MARKERS:
        if re.search(pat, tscn) is None:
            errors.append(f"match_hud.tscn missing /{pat}/")
    for pat in STYLE_MARKERS:
        if re.search(pat, style) is None:
            errors.append(f"hud_style.gd missing /{pat}/")

    m = re.search(r"COMBO_COUNT_SIZE\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 36:
        errors.append("hud_style.gd: COMBO_COUNT_SIZE must be >= 36")
    m = re.search(r"COMBO_COUNT_OUTLINE\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 9:
        errors.append("hud_style.gd: COMBO_COUNT_OUTLINE must be >= 9")
    m = re.search(r"COMBO_COUNT_SHOW_MIN\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 2:
        errors.append("hud_style.gd: COMBO_COUNT_SHOW_MIN must be >= 2")
    m = re.search(r"COMBO_COUNT_PLATE_MIN\s*:=\s*Vector2\(([0-9.]+),\s*([0-9.]+)\)", style)
    if m is None or float(m.group(1)) < 200.0 or float(m.group(2)) < 56.0:
        errors.append("hud_style.gd: COMBO_COUNT_PLATE_MIN must be at least 200x56")
    alpha_m = re.search(
        r"COMBO_COUNT_PLATE\s*:=\s*Color\(\s*[0-9.]+,\s*[0-9.]+,\s*[0-9.]+,\s*([0-9.]+)\s*\)",
        style,
    )
    if alpha_m is None or float(alpha_m.group(1)) < 0.8:
        errors.append("hud_style.gd: COMBO_COUNT_PLATE alpha must be >= 0.8")

    blob = (gd + "\n" + tscn).lower().replace("re-tekken", "").replace("retekken", "")
    for ban in BANNED:
        if ban in blob:
            errors.append(f"banned IP string: {ban!r}")
    if "tekken" in blob:
        errors.append("banned IP token 'tekken'")

    if errors:
        print("check_combo_counter_chrome: FAIL")
        for e in errors:
            print(f" - {e}")
        return 1
    print("check_combo_counter_chrome: OK (combo HIT counter readability)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
