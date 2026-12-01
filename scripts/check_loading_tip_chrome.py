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
    r"Vector2\(0,\s*80\)",
    r"font_size = 26",
    r"outline_size = 8",
    r"LOADING ·",
]

STYLE_MARKERS = [
    r"LOAD_TIP_SIZE",
    r"LOAD_TIP_OUTLINE",
    r"LOAD_TIP_PLATE",
    r"LOAD_TIP_PLATE_BORDER",
    r"LOAD_TIP_PLATE_MIN",
    r"MOVE_LIST_PLATE_BORDER",
    r"apply_load_tip",
    r"apply_load_tip_plate",
    # Shared floors stay co-present when loading tip touches hud_style.
    r"SETUP_CTA_MIN",
    r"MODE_HINT_PLATE_MIN",
    r"COUNTER_FLASH_ALPHA",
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
    if m is None or int(m.group(1)) < 26:
        errors.append("hud_style.gd: LOAD_TIP_SIZE must be >= 26")
    m = re.search(r"LOAD_TIP_OUTLINE\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 8:
        errors.append("hud_style.gd: LOAD_TIP_OUTLINE must be >= 8")
    m = re.search(r"LOAD_TIP_PLATE_MIN\s*:=\s*Vector2\(([0-9.]+),\s*([0-9.]+)\)", style)
    if m is None or float(m.group(2)) < 80.0:
        errors.append("hud_style.gd: LOAD_TIP_PLATE_MIN height must be >= 80")
    alpha = re.search(
        r"LOAD_TIP_PLATE\s*:=\s*Color\(\s*[0-9.]+,\s*[0-9.]+,\s*[0-9.]+,\s*([0-9.]+)\s*\)",
        style,
    )
    if alpha is None or float(alpha.group(1)) < 0.86:
        errors.append("hud_style.gd: LOAD_TIP_PLATE alpha must be >= 0.86")
    tip_border = re.search(
        r"LOAD_TIP_PLATE_BORDER\s*:=\s*Color\(\s*[0-9.]+,\s*[0-9.]+,\s*[0-9.]+,\s*([0-9.]+)\s*\)",
        style,
    )
    if tip_border is None or float(tip_border.group(1)) < 0.55:
        errors.append("hud_style.gd: LOAD_TIP_PLATE_BORDER alpha must be >= 0.55")
    if tip_border is not None and float(tip_border.group(1)) > 0.86:
        errors.append("hud_style.gd: LOAD_TIP_PLATE_BORDER alpha must stay under soft-wash ≤0.86")
    move_border = re.search(
        r"MOVE_LIST_PLATE_BORDER\s*:=\s*Color\(\s*[0-9.]+,\s*[0-9.]+,\s*[0-9.]+,\s*([0-9.]+)\s*\)",
        style,
    )
    if move_border is None or float(move_border.group(1)) < 0.55:
        errors.append("hud_style.gd: MOVE_LIST_PLATE_BORDER alpha must be >= 0.55 (peer)")
    if move_border is not None and float(move_border.group(1)) > 0.86:
        errors.append("hud_style.gd: MOVE_LIST_PLATE_BORDER alpha must stay under soft-wash ≤0.86")
    # #147 RESULT_NAME_PLATE_BORDER coexistence floor.
    result_border = re.search(
        r"RESULT_NAME_PLATE_BORDER\s*:=\s*Color\(\s*[0-9.]+,\s*[0-9.]+,\s*[0-9.]+,\s*([0-9.]+)\s*\)",
        style,
    )
    if result_border is None or float(result_border.group(1)) < 0.55:
        errors.append("hud_style.gd: RESULT_NAME_PLATE_BORDER alpha must remain >= 0.55 (coexist)")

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
    print(
        "check_loading_tip_chrome: OK "
        "(LOAD_TIP + MOVE_LIST plate borders α0.55; RESULT_NAME_PLATE_BORDER α0.55 coexist)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
