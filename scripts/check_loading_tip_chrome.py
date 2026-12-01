#!/usr/bin/env python3
"""Smoke: kid-readable loading / match-start tip plate on MatchHUD."""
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
    r"LoadTipPlate",
    r"LoadTip",
    r"apply_load_tip",
    r"apply_load_tip_plate",
    r"_MATCH_START_TIPS",
    r"_PRACTICE_START_TIPS",
    r"_show_load_tip",
    r"_hide_load_tip",
    r"LOADING ·",
]

TSCN_MARKERS = [
    r'name="LoadTipPlate"',
    r'name="LoadTip"',
    r"Vector2\(0,\s*64\)",
    r"font_size = 22",
    r"outline_size = 7",
    r"LOADING ·",
]

STYLE_MARKERS = [
    r"LOAD_TIP_SIZE",
    r"LOAD_TIP_OUTLINE",
    r"LOAD_TIP_PLATE",
    r"LOAD_TIP_PLATE_MIN",
    r"apply_load_tip",
    r"apply_load_tip_plate",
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

    m = re.search(r"LOAD_TIP_SIZE\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 22:
        errors.append("hud_style.gd: LOAD_TIP_SIZE must be >= 22")
    m = re.search(r"LOAD_TIP_OUTLINE\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 7:
        errors.append("hud_style.gd: LOAD_TIP_OUTLINE must be >= 7")
    m = re.search(r"LOAD_TIP_PLATE_MIN\s*:=\s*Vector2\(([0-9.]+),\s*([0-9.]+)\)", style)
    if m is None or float(m.group(2)) < 56.0:
        errors.append("hud_style.gd: LOAD_TIP_PLATE_MIN height must be >= 56")

    # Tip plate stays a quiet PanelContainer strip — no extra badge clutter widgets.
    if "LoadTipBadge" in gd or "LoadTipBadge" in tscn:
        errors.append("loading tip should stay one quiet plate, no badge clutter")

    blob = (gd + "\n" + tscn).lower().replace("re-tekken", "").replace("retekken", "")
    for ban in BANNED:
        if ban in blob:
            errors.append(f"banned IP string: {ban!r}")
    if "tekken" in blob:
        errors.append("banned IP token 'tekken'")

    if errors:
        print("check_loading_tip_chrome: FAIL")
        for e in errors:
            print(f" - {e}")
        return 1
    print("check_loading_tip_chrome: OK (loading / match-start tip readability)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
