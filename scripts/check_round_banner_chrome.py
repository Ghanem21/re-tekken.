#!/usr/bin/env python3
"""Smoke: banner plate tint soft deepen 0.32; SETUP_BADGE + peer flash/FOV coexist."""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GODOT = ROOT / "godot"
HUD_GD = GODOT / "ui/hud/match_hud.gd"
HUD_TSCN = GODOT / "ui/hud/match_hud.tscn"
HUD_STYLE = GODOT / "ui/hud/hud_style.gd"
CAM = GODOT / "stages/fight_camera.gd"
VISUAL = GODOT / "stages/stage_visual.gd"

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
    r"SETUP_BADGE_SIZE",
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
    m = re.search(r"BANNER_PLATE_TINT\s*:=\s*([0-9.]+)", style)
    if m is None or abs(float(m.group(1)) - 0.32) > 1e-6:
        errors.append("hud_style.gd: BANNER_PLATE_TINT must be 0.32 (soft deepen ≤0.34)")

    # #128 SETUP_BADGE coexistence.
    m = re.search(r"SETUP_BADGE_SIZE\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 20:
        errors.append("hud_style.gd: SETUP_BADGE_SIZE must remain >= 20 (#128 coexist)")

    # Named flash α / FREEZE FOV / peer-tie leave alone.
    for key in ("BLOCK_FLASH_ALPHA", "STUN_FLASH_ALPHA", "KO_FLASH_ALPHA", "HIT_FLASH_ALPHA_MIN", "FREEZE_FLASH_ALPHA_MIN"):
        m = re.search(rf"{key}\s*:=\s*([0-9.]+)", style)
        if m is None or abs(float(m.group(1)) - 0.32) > 1e-6:
            errors.append(f"hud_style.gd: {key} must remain 0.32 (leave alone)")
    m = re.search(r"FREEZE_FLASH_FOV_MAX\s*:=\s*([0-9.]+)", style)
    if m is None or abs(float(m.group(1)) - 4.0) > 1e-6:
        errors.append("hud_style.gd: FREEZE_FLASH_FOV_MAX must remain 4.0 (leave alone)")

    # Punch FOV + stage lighting leave alone.
    if CAM.is_file():
        cam = CAM.read_text(encoding="utf-8")
        m = re.search(r"PUNCH_FOV_MAX\s*:=\s*([0-9.]+)", cam)
        if m is None or abs(float(m.group(1)) - 2.6) > 1e-6:
            errors.append("fight_camera.gd: PUNCH_FOV_MAX must remain 2.6 (leave alone)")
    if VISUAL.is_file():
        vis = VISUAL.read_text(encoding="utf-8")
        m = re.search(r"MIN_KEY_ENERGY\s*:=\s*([0-9.]+)", vis)
        if m is None or abs(float(m.group(1)) - 1.40) > 1e-6:
            errors.append("stage_visual.gd: MIN_KEY_ENERGY must remain 1.40 (lighting micro coexist)")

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
    print(
        "check_round_banner_chrome: OK "
        "(BANNER tint 0.32; SETUP_BADGE≥20 + peer flash/FOV coexist)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
