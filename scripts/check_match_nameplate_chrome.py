#!/usr/bin/env python3
"""Smoke: match nameplate border edge deepen + STAGE_OUTLINE / ROUND_END coexist."""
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
    r"p1_name_plate",
    r"p2_name_plate",
    r"apply_match_name_plate",
    r"apply_name_label",
    r"P1NamePlate",
    r"P2NamePlate",
]

TSCN_MARKERS = [
    r'name="P1NamePlate"',
    r'name="P2NamePlate"',
    r'name="P1Name"',
    r'name="P2Name"',
    r"font_size = 28",
    r"Vector2\(172,\s*48\)",
]

STYLE_MARKERS = [
    r"NAME_SIZE",
    r"NAME_OUTLINE",
    r"MATCH_NAME_PLATE_MIN",
    r"MATCH_NAME_PLATE",
    r"MATCH_NAME_PLATE_BORDER",
    r"apply_name_label",
    r"apply_match_name_plate",
    # Shared floors stay co-present when nameplate border deepen touches hud_style.
    r"STAGE_OUTLINE",
    r"ROUND_END_FLASH_DECAY",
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

    m = re.search(r"NAME_SIZE\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 28:
        errors.append("hud_style.gd: NAME_SIZE must be >= 28")
    m = re.search(r"NAME_OUTLINE\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 9:
        errors.append("hud_style.gd: NAME_OUTLINE must be >= 9")
    m = re.search(r"MATCH_NAME_PLATE_MIN\s*:=\s*Vector2\(([0-9.]+),\s*([0-9.]+)\)", style)
    if m is None or float(m.group(1)) < 160.0 or float(m.group(2)) < 44.0:
        errors.append("hud_style.gd: MATCH_NAME_PLATE_MIN must be at least 160x44")
    alpha_m = re.search(
        r"MATCH_NAME_PLATE\s*:=\s*Color\(\s*[0-9.]+,\s*[0-9.]+,\s*[0-9.]+,\s*([0-9.]+)\s*\)",
        style,
    )
    if alpha_m is None or float(alpha_m.group(1)) < 0.86:
        errors.append("hud_style.gd: MATCH_NAME_PLATE alpha must be >= 0.86")
    border_a = re.search(
        r"MATCH_NAME_PLATE_BORDER\s*:=\s*Color\(\s*[0-9.]+,\s*[0-9.]+,\s*[0-9.]+,\s*([0-9.]+)\s*\)",
        style,
    )
    if border_a is None or float(border_a.group(1)) < 0.55:
        errors.append("hud_style.gd: MATCH_NAME_PLATE_BORDER alpha must be >= 0.55")
    if border_a is not None and float(border_a.group(1)) > 0.86:
        errors.append("hud_style.gd: MATCH_NAME_PLATE_BORDER alpha must stay under soft-wash ≤0.86")
    # #148 tip/movelist plate border coexistence floors.
    tip_border = re.search(
        r"LOAD_TIP_PLATE_BORDER\s*:=\s*Color\(\s*[0-9.]+,\s*[0-9.]+,\s*[0-9.]+,\s*([0-9.]+)\s*\)",
        style,
    )
    if tip_border is None or float(tip_border.group(1)) < 0.55:
        errors.append("hud_style.gd: LOAD_TIP_PLATE_BORDER alpha must remain >= 0.55 (coexist)")
    move_border = re.search(
        r"MOVE_LIST_PLATE_BORDER\s*:=\s*Color\(\s*[0-9.]+,\s*[0-9.]+,\s*[0-9.]+,\s*([0-9.]+)\s*\)",
        style,
    )
    if move_border is None or float(move_border.group(1)) < 0.55:
        errors.append("hud_style.gd: MOVE_LIST_PLATE_BORDER alpha must remain >= 0.55 (coexist)")

    # #140 STAGE_OUTLINE + #138 ROUND_END decay coexistence floors.
    m = re.search(r"STAGE_OUTLINE\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 7:
        errors.append("hud_style.gd: STAGE_OUTLINE must remain >= 7 (coexist)")
    m = re.search(r"ROUND_END_FLASH_DECAY\s*:=\s*([0-9.]+)", style)
    if m is None or abs(float(m.group(1)) - 0.18) > 1e-6:
        errors.append("hud_style.gd: ROUND_END_FLASH_DECAY must remain 0.18 (coexist)")

    blob = (gd + "\n" + tscn + "\n" + style).lower().replace("re-tekken", "").replace("retekken", "")
    for ban in BANNED:
        if ban in blob:
            errors.append(f"banned IP string: {ban!r}")
    if "tekken" in blob:
        errors.append("banned IP token 'tekken'")

    if errors:
        print("check_match_nameplate_chrome: FAIL")
        for e in errors:
            print(f" - {e}")
        return 1
    print(
        "check_match_nameplate_chrome: OK "
        "(MATCH_NAME_PLATE_BORDER α0.55; tip/movelist borders α0.55 + STAGE_OUTLINE 7 coexist)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
