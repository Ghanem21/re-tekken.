#!/usr/bin/env python3
"""Smoke: kid-readable match life bars + CROUCH/FRAME_DATA coexist."""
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
    r"Vector2\(0,\s*44\)",
    r"Color\(0\.02,\s*0\.03,\s*0\.05,\s*0\.86\)",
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
    # Shared floors stay co-present when health deepen touches hud_style.
    r"CROUCH_LABEL_SIZE",
    r"CROUCH_PLATE_MIN",
    r"CROUCH_FLASH_ALPHA",
    r"FRAME_DATA_SIZE",
    r"FRAME_DATA_SUB_SIZE",
    r"FRAME_DATA_PLATE",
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
    if m is None or int(m.group(1)) < 44:
        errors.append("hud_style.gd: BAR_HEIGHT must be >= 44")
    m = re.search(r"BAR_BORDER_WIDTH\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 4:
        errors.append("hud_style.gd: BAR_BORDER_WIDTH must be >= 4")
    border_a = re.search(
        r"BAR_BORDER\s*:=\s*Color\(\s*[0-9.]+,\s*[0-9.]+,\s*[0-9.]+,\s*([0-9.]+)\s*\)",
        style,
    )
    if border_a is None or float(border_a.group(1)) < 0.55:
        errors.append("hud_style.gd: BAR_BORDER alpha must be >= 0.55")
    if border_a is not None and float(border_a.group(1)) > 0.86:
        errors.append("hud_style.gd: BAR_BORDER alpha must stay under soft-wash ≤0.86")
    # #143 SELECT_FOCUS_HALO + #142 SELECT_FOCUS_BORDER coexistence floors.
    m = re.search(r"SELECT_FOCUS_HALO\s*:=\s*([0-9.]+)", style)
    if m is None or float(m.group(1)) < 3.2:
        errors.append("hud_style.gd: SELECT_FOCUS_HALO must remain >= 3.2 (coexist)")
    m = re.search(r"SELECT_FOCUS_BORDER\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 5:
        errors.append("hud_style.gd: SELECT_FOCUS_BORDER must remain >= 5 (coexist)")
    m = re.search(r"HEALTH_PLATE_MIN\s*:=\s*Vector2\(([0-9.]+),\s*([0-9.]+)\)", style)
    if m is None or float(m.group(2)) < 104.0:
        errors.append("hud_style.gd: HEALTH_PLATE_MIN height must be >= 104")
    alpha_m = re.search(
        r"HEALTH_PLATE\s*:=\s*Color\(\s*[0-9.]+,\s*[0-9.]+,\s*[0-9.]+,\s*([0-9.]+)\s*\)",
        style,
    )
    if alpha_m is None or float(alpha_m.group(1)) < 0.86:
        errors.append("hud_style.gd: HEALTH_PLATE alpha must be >= 0.86")

    # CROUCH_* (#105) + FRAME_DATA_* (#104) coexistence floors.
    m = re.search(r"CROUCH_LABEL_SIZE\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 30:
        errors.append("hud_style.gd: CROUCH_LABEL_SIZE must remain >= 30 (coexist)")
    m = re.search(r"CROUCH_FLASH_ALPHA\s*:=\s*([0-9.]+)", style)
    if m is None or not (0.3 <= float(m.group(1)) <= 0.34):
        errors.append("hud_style.gd: CROUCH_FLASH_ALPHA must stay soft in [0.3, 0.34] (coexist)")
    crouch_a = re.search(
        r"CROUCH_PLATE\s*:=\s*Color\(\s*[0-9.]+,\s*[0-9.]+,\s*[0-9.]+,\s*([0-9.]+)\s*\)",
        style,
    )
    if crouch_a is None or float(crouch_a.group(1)) < 0.86:
        errors.append("hud_style.gd: CROUCH_PLATE alpha must remain >= 0.86 (coexist)")
    m = re.search(r"FRAME_DATA_SIZE\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 24:
        errors.append("hud_style.gd: FRAME_DATA_SIZE must remain >= 24 (coexist)")
    m = re.search(r"FRAME_DATA_SUB_SIZE\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 22:
        errors.append("hud_style.gd: FRAME_DATA_SUB_SIZE must remain >= 22 (coexist)")
    frame_a = re.search(
        r"FRAME_DATA_PLATE\s*:=\s*Color\(\s*[0-9.]+,\s*[0-9.]+,\s*[0-9.]+,\s*([0-9.]+)\s*\)",
        style,
    )
    if frame_a is None or float(frame_a.group(1)) < 0.86:
        errors.append("hud_style.gd: FRAME_DATA_PLATE alpha must remain >= 0.86 (coexist)")

    blob = (gd + "\n" + tscn + "\n" + style).lower()
    blob = blob.replace("re-tekken", "").replace("retekken", "")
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
    print(
        "check_health_bar_chrome: OK "
        "(BAR_BORDER α0.55; BAR_BORDER_WIDTH 4 + SELECT_FOCUS_HALO 3.2 coexist)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
