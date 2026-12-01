#!/usr/bin/env python3
"""Smoke: versus setup badge deepen + STAGE_SIZE / PUNCH_FOV_MAX coexist."""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GODOT = ROOT / "godot"
SELECT_GD = GODOT / "ui/menus/character_select.gd"
SELECT_TSCN = GODOT / "ui/menus/character_select.tscn"
HUD_STYLE = GODOT / "ui/hud/hud_style.gd"
FIGHT_CAM = GODOT / "stages/fight_camera.gd"

BANNED = ("kazuya", "heihachi", "mishima")

GD_MARKERS = [
    r"%ModeBadge",
    r"apply_setup_cta",
    r"apply_setup_badge",
    r"apply_setup_prompt",
    r"apply_select_bio",
    r"_VERSUS_GOLD",
    r"_TRAIN_TEAL",
    r"Versus Setup",
    r"Training Setup",
    r"Back = menu",
    r"PICK P1",
    r"PICK P2",
    r"READY ·",
    r"tap a face",
]

TSCN_MARKERS = [
    r'name="ModeBadge"',
    r'name="StageTitle"',
    r'name="DummyTitle"',
    r"2 · Pick venue",
    r"3 · Practice dummy",
    r"Vector2\(300,\s*84\)",
    r"font_size = 32",
    r"font_size = 28",
    r"PICK P1",
]

STYLE_MARKERS = [
    r"SETUP_PROMPT_SIZE",
    r"SETUP_PROMPT_OUTLINE",
    r"SETUP_META_SIZE",
    r"SETUP_META_OUTLINE",
    r"SETUP_BADGE_SIZE",
    r"SETUP_CTA_MIN",
    r"SETUP_CTA_FONT",
    r"SETUP_CTA_OUTLINE",
    r"SETUP_CTA_PLATE",
    r"apply_setup_prompt",
    r"apply_setup_cta",
    r"apply_setup_meta",
    r"apply_setup_badge",
    # Shared floors stay co-present when setup badge deepen touches hud_style.
    r"STAGE_SIZE",
    r"STAGE_OUTLINE",
    r"SETUP_META_SIZE",
    r"SELECT_BIO_SIZE",
]


def main() -> int:
    errors: list[str] = []
    for path in (SELECT_GD, SELECT_TSCN, HUD_STYLE, FIGHT_CAM):
        if not path.is_file():
            errors.append(f"missing {path.relative_to(ROOT)}")

    gd = SELECT_GD.read_text(encoding="utf-8") if SELECT_GD.is_file() else ""
    tscn = SELECT_TSCN.read_text(encoding="utf-8") if SELECT_TSCN.is_file() else ""
    style = HUD_STYLE.read_text(encoding="utf-8") if HUD_STYLE.is_file() else ""
    cam = FIGHT_CAM.read_text(encoding="utf-8") if FIGHT_CAM.is_file() else ""

    for pat in GD_MARKERS:
        if re.search(pat, gd) is None:
            errors.append(f"character_select.gd missing /{pat}/")
    for pat in TSCN_MARKERS:
        if re.search(pat, tscn) is None:
            errors.append(f"character_select.tscn missing /{pat}/")
    for pat in STYLE_MARKERS:
        if re.search(pat, style) is None:
            errors.append(f"hud_style.gd missing /{pat}/")

    m = re.search(r"SETUP_PROMPT_SIZE\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 28:
        errors.append("hud_style.gd: SETUP_PROMPT_SIZE must be >= 28")
    m = re.search(r"SETUP_PROMPT_OUTLINE\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 8:
        errors.append("hud_style.gd: SETUP_PROMPT_OUTLINE must be >= 8")
    m = re.search(r"SETUP_META_SIZE\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 20:
        errors.append("hud_style.gd: SETUP_META_SIZE must be >= 20")
    m = re.search(r"SETUP_META_OUTLINE\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 7:
        errors.append("hud_style.gd: SETUP_META_OUTLINE must be >= 7")
    m = re.search(r"SETUP_BADGE_SIZE\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 20:
        errors.append("hud_style.gd: SETUP_BADGE_SIZE must be >= 20")
    # Scene seed keeps ModeBadge readable before apply_setup_badge runs.
    m = re.search(
        r'name="ModeBadge"[^\n]*\n(?:[^\n]*\n){0,6}?theme_override_font_sizes/font_size = (\d+)',
        tscn,
    )
    if m is None or int(m.group(1)) < 20:
        errors.append("character_select.tscn: ModeBadge font_size must be >= 20")
    m = re.search(r"SETUP_CTA_MIN\s*:=\s*Vector2\(([0-9.]+),\s*([0-9.]+)\)", style)
    if m is None or float(m.group(1)) < 300.0 or float(m.group(2)) < 84.0:
        errors.append("hud_style.gd: SETUP_CTA_MIN must be at least 300x84")
    m = re.search(r"SETUP_CTA_FONT\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 32:
        errors.append("hud_style.gd: SETUP_CTA_FONT must be >= 32")
    m = re.search(r"SETUP_CTA_OUTLINE\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 6:
        errors.append("hud_style.gd: SETUP_CTA_OUTLINE must be >= 6")
    alpha = re.search(
        r"SETUP_CTA_PLATE\s*:=\s*Color\(\s*[0-9.]+,\s*[0-9.]+,\s*[0-9.]+,\s*([0-9.]+)\s*\)",
        style,
    )
    if alpha is None or float(alpha.group(1)) < 0.84:
        errors.append("hud_style.gd: SETUP_CTA_PLATE alpha must be >= 0.84")

    # #126 STAGE caption + #127 punch FOV micro coexistence floors.
    m = re.search(r"STAGE_SIZE\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 18:
        errors.append("hud_style.gd: STAGE_SIZE must remain >= 18 (coexist)")
    m = re.search(r"STAGE_OUTLINE\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 6:
        errors.append("hud_style.gd: STAGE_OUTLINE must remain >= 6 (coexist)")
    m = re.search(r"PUNCH_FOV_MAX\s*:=\s*([0-9.]+)", cam)
    if m is None or abs(float(m.group(1)) - 2.6) > 1e-6:
        errors.append("fight_camera.gd: PUNCH_FOV_MAX must remain 2.6 (coexist)")

    blob = (gd + "\n" + tscn + "\n" + style + "\n" + cam).lower()
    blob = blob.replace("re-tekken", "").replace("retekken", "")
    for ban in BANNED:
        if ban in blob:
            errors.append(f"banned IP string: {ban!r}")
    if "tekken" in blob:
        errors.append("banned IP token 'tekken'")

    if errors:
        print("check_versus_setup_chrome: FAIL")
        for e in errors:
            print(f" - {e}")
        return 1
    print(
        "check_versus_setup_chrome: OK "
        "(SETUP_BADGE 20; STAGE_SIZE 18 + PUNCH_FOV_MAX 2.6 coexist)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
