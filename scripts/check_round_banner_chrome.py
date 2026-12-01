#!/usr/bin/env python3
"""Smoke: kid-readable ROUND START / FIGHT! / KO shout banners via HudStyle floors."""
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
    r"_show_banner",
    r"ROUND %d START",
    r"FIGHT!",
    r"KO · P1",
    r"KO · P2",
    r"TIME · P1",
    r"apply_banner",
    r"apply_banner_plate",
    r"BANNER_SCALE_PUNCH",
    r"BannerPlate",
]

TSCN_MARKERS = [
    r'name="BannerPlate"',
    r'name="Banner"',
    r"Vector2\(760,\s*132\)",
    r"font_size = 64",
]

STYLE_MARKERS = [
    r"BANNER_SIZE",
    r"BANNER_OUTLINE",
    r"BANNER_SCALE_PUNCH",
    r"BANNER_PLATE_MIN",
    r"BANNER_PLATE_TINT",
    r"BANNER_KO",
    r"BANNER_FIGHT",
    r"BANNER_ROUND",
    r"apply_banner",
    r"apply_banner_plate",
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

    m = re.search(r"BANNER_SIZE\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 64:
        errors.append("hud_style.gd: BANNER_SIZE must be >= 64")
    m = re.search(r"BANNER_OUTLINE\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 14:
        errors.append("hud_style.gd: BANNER_OUTLINE must be >= 14")
    m = re.search(r"BANNER_SCALE_PUNCH\s*:=\s*([0-9.]+)", style)
    if m is None or float(m.group(1)) < 1.4:
        errors.append("hud_style.gd: BANNER_SCALE_PUNCH must be >= 1.4")
    m = re.search(r"BANNER_PLATE_MIN\s*:=\s*Vector2\(([0-9.]+),\s*([0-9.]+)\)", style)
    if m is None or float(m.group(1)) < 720.0 or float(m.group(2)) < 120.0:
        errors.append("hud_style.gd: BANNER_PLATE_MIN must be at least 720x120")

    # Prefer full ROUND START words over compact R# shorthand for kids.
    if re.search(r'"R%d\s+START"', gd) is not None:
        errors.append("match_hud.gd should use ROUND %d START, not R# START shorthand")
    if "K.O." in gd:
        errors.append("match_hud.gd should use KO (not K.O.) for kid glanceability")

    blob = (gd + "\n" + tscn).lower().replace("re-tekken", "").replace("retekken", "")
    for ban in BANNED:
        if ban in blob:
            errors.append(f"banned IP string: {ban!r}")
    if "tekken" in blob:
        errors.append("banned IP token 'tekken'")

    if errors:
        print("check_round_banner_chrome: FAIL")
        for e in errors:
            print(f" - {e}")
        return 1
    print("check_round_banner_chrome: OK (ROUND START / FIGHT / KO readability)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
