#!/usr/bin/env python3
"""Smoke: kid-readable match life bars via HudStyle floors + quiet plate."""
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
    r"HealthPlate",
    r"apply_health_plate",
    r"apply_health_bar",
    r"P1_FILL",
    r"P2_FILL",
]

TSCN_MARKERS = [
    r'name="HealthPlate"',
    r'name="P1Health"',
    r'name="P2Health"',
    r"Vector2\(0,\s*40\)",
]

STYLE_MARKERS = [
    r"BAR_HEIGHT",
    r"BAR_BORDER_WIDTH",
    r"BAR_CORNER",
    r"BAR_BORDER",
    r"HEALTH_PLATE_MIN",
    r"HEALTH_PLATE",
    r"apply_health_plate",
    r"apply_health_bar",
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

    m = re.search(r"BAR_HEIGHT\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 40:
        errors.append("hud_style.gd: BAR_HEIGHT must be >= 40")
    m = re.search(r"BAR_BORDER_WIDTH\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 3:
        errors.append("hud_style.gd: BAR_BORDER_WIDTH must be >= 3")
    m = re.search(r"HEALTH_PLATE_MIN\s*:=\s*Vector2\(([0-9.]+),\s*([0-9.]+)\)", style)
    if m is None or float(m.group(2)) < 90.0:
        errors.append("hud_style.gd: HEALTH_PLATE_MIN height must be >= 90")
    alpha_m = re.search(
        r"HEALTH_PLATE\s*:=\s*Color\(\s*[0-9.]+,\s*[0-9.]+,\s*[0-9.]+,\s*([0-9.]+)\s*\)",
        style,
    )
    if alpha_m is None or float(alpha_m.group(1)) < 0.8:
        errors.append("hud_style.gd: HEALTH_PLATE alpha must be >= 0.8")

    blob = (gd + "\n" + tscn).lower().replace("re-tekken", "").replace("retekken", "")
    for ban in BANNED:
        if ban in blob:
            errors.append(f"banned IP string: {ban!r}")
    if "tekken" in blob:
        errors.append("banned IP token 'tekken'")

    if errors:
        print("check_health_bar_chrome: FAIL")
        for e in errors:
            print(f" - {e}")
        return 1
    print("check_health_bar_chrome: OK (life bar readability)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
