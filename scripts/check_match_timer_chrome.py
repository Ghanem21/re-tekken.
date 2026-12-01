#!/usr/bin/env python3
"""Smoke: kid-readable match clock / timer via HudStyle floors + quiet plate."""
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
    r"TimerPlate",
    r"timer_label",
    r"apply_timer_label",
    r"apply_timer_plate",
    r"_on_timer_changed",
    r"%02d",
    r"seconds_left\s*<=\s*10",
    r"apply_timer_plate\(timer_plate,\s*urgent\)",
]

TSCN_MARKERS = [
    r'name="TimerPlate"',
    r'name="TimerLabel"',
    r"font_size = 52",
]

STYLE_MARKERS = [
    r"TIMER_SIZE",
    r"TIMER_OUTLINE",
    r"TIMER_FG",
    r"TIMER_URGENT",
    r"TIMER_PLATE_MIN",
    r"TIMER_PLATE_URGENT",
    r"apply_timer_label",
    r"apply_timer_plate",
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

    m = re.search(r"TIMER_SIZE\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 52:
        errors.append("hud_style.gd: TIMER_SIZE must be >= 52")
    m = re.search(r"TIMER_OUTLINE\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 11:
        errors.append("hud_style.gd: TIMER_OUTLINE must be >= 11")
    m = re.search(r"TIMER_PLATE_MIN\s*:=\s*Vector2\(([0-9.]+),\s*([0-9.]+)\)", style)
    if m is None or float(m.group(1)) < 160.0 or float(m.group(2)) < 90.0:
        errors.append("hud_style.gd: TIMER_PLATE_MIN must be at least 160x90")
    # Prefer denser wash alpha (>= 0.8) for busy stage glanceability.
    alpha_m = re.search(
        r"TIMER_PLATE\s*:=\s*Color\(\s*[0-9.]+,\s*[0-9.]+,\s*[0-9.]+,\s*([0-9.]+)\s*\)",
        style,
    )
    if alpha_m is None or float(alpha_m.group(1)) < 0.8:
        errors.append("hud_style.gd: TIMER_PLATE alpha must be >= 0.8")

    blob = (gd + "\n" + tscn).lower().replace("re-tekken", "").replace("retekken", "")
    for ban in BANNED:
        if ban in blob:
            errors.append(f"banned IP string: {ban!r}")
    if "tekken" in blob:
        errors.append("banned IP token 'tekken'")

    if errors:
        print("check_match_timer_chrome: FAIL")
        for e in errors:
            print(f" - {e}")
        return 1
    print("check_match_timer_chrome: OK (match clock readability)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
