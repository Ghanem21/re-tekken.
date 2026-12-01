#!/usr/bin/env python3
"""Smoke: pause scrim α0.86 + punch FOV / SETUP_META coexist floors."""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GODOT = ROOT / "godot"
STYLE = GODOT / "ui/menus/pause_style.gd"
MENU_GD = GODOT / "ui/menus/pause_menu.gd"
MENU_TSCN = GODOT / "ui/menus/pause_menu.tscn"
HUD_STYLE = GODOT / "ui/hud/hud_style.gd"
FIGHT_CAM = GODOT / "stages/fight_camera.gd"

BANNED = ("kazuya", "heihachi", "mishima", "jin kazama", "nina williams")

STYLE_MARKERS = [
    r"apply_pause_resume_cta",
    r"apply_pause_quit_cta",
    r"apply_pause_scrim",
    r"PAUSE_RESUME_MIN",
    r"HudStyle\.apply_pause_resume_cta",
    r"HudStyle\.apply_pause_quit_cta",
    r"HudStyle\.apply_pause_scrim",
]

TSCN_MARKERS = [
    r'name="ResumeButton"',
    r'name="QuitButton"',
    r'name="Scrim"',
    r'text = "RESUME"',
    r'text = "QUIT TO MENU"',
    r"Vector2\(340,\s*88\)",
    r"Vector2\(340,\s*80\)",
    r"Color\(0\.01,\s*0\.02,\s*0\.05,\s*0\.86\)",
]

HUD_MARKERS = [
    r"PAUSE_RESUME_MIN",
    r"PAUSE_QUIT_MIN",
    r"PAUSE_SCRIM",
    r"apply_pause_resume_cta",
    r"apply_pause_quit_cta",
    r"apply_pause_scrim",
    # Shared floors stay co-present when pause scrim deepen touches hud_style.
    r"SETUP_META_SIZE",
    r"SETUP_META_OUTLINE",
    r"FREEZE_FLASH_FOV_MAX",
]


def main() -> int:
    errors: list[str] = []
    for path in (STYLE, MENU_GD, MENU_TSCN, HUD_STYLE, FIGHT_CAM):
        if not path.is_file():
            errors.append(f"missing {path.relative_to(ROOT)}")

    style = STYLE.read_text(encoding="utf-8") if STYLE.is_file() else ""
    tscn = MENU_TSCN.read_text(encoding="utf-8") if MENU_TSCN.is_file() else ""
    hud = HUD_STYLE.read_text(encoding="utf-8") if HUD_STYLE.is_file() else ""
    menu = MENU_GD.read_text(encoding="utf-8") if MENU_GD.is_file() else ""
    cam = FIGHT_CAM.read_text(encoding="utf-8") if FIGHT_CAM.is_file() else ""

    for pat in STYLE_MARKERS:
        if re.search(pat, style) is None:
            errors.append(f"pause_style.gd missing /{pat}/")
    for pat in TSCN_MARKERS:
        if re.search(pat, tscn) is None:
            errors.append(f"pause_menu.tscn missing /{pat}/")
    for pat in HUD_MARKERS:
        if re.search(pat, hud) is None:
            errors.append(f"hud_style.gd missing /{pat}/")
    if "apply_resume_button" not in menu or "apply_quit_button" not in menu:
        errors.append("pause_menu.gd should still wire PauseStyle CTA helpers")

    m = re.search(r"PAUSE_RESUME_MIN\s*:=\s*Vector2\(([0-9.]+),\s*([0-9.]+)\)", hud)
    if m is None or float(m.group(1)) < 340.0 or float(m.group(2)) < 88.0:
        errors.append("hud_style.gd: PAUSE_RESUME_MIN must be at least 340x88")
    m = re.search(r"PAUSE_QUIT_MIN\s*:=\s*Vector2\(([0-9.]+),\s*([0-9.]+)\)", hud)
    if m is None or float(m.group(1)) < 340.0 or float(m.group(2)) < 80.0:
        errors.append("hud_style.gd: PAUSE_QUIT_MIN must be at least 340x80")
    m = re.search(r"PAUSE_RESUME_FONT\s*:=\s*(\d+)", hud)
    if m is None or int(m.group(1)) < 30:
        errors.append("hud_style.gd: PAUSE_RESUME_FONT must be >= 30")
    alpha = re.search(
        r"PAUSE_SCRIM\s*:=\s*Color\(\s*[0-9.]+,\s*[0-9.]+,\s*[0-9.]+,\s*([0-9.]+)\s*\)",
        hud,
    )
    if alpha is None or float(alpha.group(1)) < 0.86:
        errors.append("hud_style.gd: PAUSE_SCRIM alpha must be >= 0.86")

    # #121 punch FOV + #120 SETUP_META coexistence floors.
    m = re.search(r"PUNCH_FOV_MAX\s*:=\s*([0-9.]+)", cam)
    if m is None or not (2.55 <= float(m.group(1)) <= 2.6):
        errors.append("fight_camera.gd: PUNCH_FOV_MAX must stay soft in [2.55, 2.6] (coexist)")
    m = re.search(r"PUNCH_AMOUNT_MAX\s*:=\s*([0-9.]+)", cam)
    if m is None or not (0.30 <= float(m.group(1)) <= 0.32):
        errors.append("fight_camera.gd: PUNCH_AMOUNT_MAX must stay soft in [0.30, 0.32] (coexist)")
    m = re.search(r"FREEZE_FLASH_FOV_MAX\s*:=\s*([0-9.]+)", hud)
    if m is None or abs(float(m.group(1)) - 3.6) > 1e-6:
        errors.append("hud_style.gd: FREEZE_FLASH_FOV_MAX must remain 3.6 (coexist)")
    m = re.search(r"SETUP_META_SIZE\s*:=\s*(\d+)", hud)
    if m is None or int(m.group(1)) < 20:
        errors.append("hud_style.gd: SETUP_META_SIZE must remain >= 20 (coexist)")
    m = re.search(r"SETUP_META_OUTLINE\s*:=\s*(\d+)", hud)
    if m is None or int(m.group(1)) < 7:
        errors.append("hud_style.gd: SETUP_META_OUTLINE must remain >= 7 (coexist)")

    blob = (style + "\n" + tscn + "\n" + menu + "\n" + hud).lower()
    blob = blob.replace("re-tekken", "").replace("retekken", "")
    for ban in BANNED:
        if ban in blob:
            errors.append(f"banned IP string: {ban!r}")
    if "tekken" in blob:
        errors.append("banned IP token 'tekken'")

    if errors:
        print("check_pause_cta_chrome: FAIL")
        for e in errors:
            print(f" - {e}")
        return 1
    print(
        "check_pause_cta_chrome: OK "
        "(pause scrim α0.86; punch FOV + SETUP_META coexist)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
