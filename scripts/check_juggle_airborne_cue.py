#!/usr/bin/env python3
"""Smoke: juggle/airborne height cue — deepened soft α ≤ ~0.34, HudStyle floors."""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GODOT = ROOT / "godot"
STYLE = GODOT / "ui/hud/hud_style.gd"
JUICE = GODOT / "vfx/combat_juice.gd"
HUD = GODOT / "ui/hud/match_hud.gd"
HUD_SCENE = GODOT / "ui/hud/match_hud.tscn"

BANNED = ("kazuya", "heihachi", "mishima", "electric wind", "tekken")


def main() -> int:
    errors: list[str] = []
    for path in (STYLE, JUICE, HUD, HUD_SCENE):
        if not path.is_file():
            errors.append(f"missing {path.relative_to(ROOT)}")

    style = STYLE.read_text(encoding="utf-8") if STYLE.is_file() else ""
    for needle in (
        "JUGGLE_LABEL_SIZE",
        "JUGGLE_LABEL_OUTLINE",
        "JUGGLE_FG",
        "JUGGLE_PLATE",
        "JUGGLE_PLATE_MIN",
        "JUGGLE_FLASH_ALPHA",
        "JUGGLE_FLASH_ALPHA_MAX",
        "JUGGLE_FLASH_HOLD",
        "JUGGLE_FLASH_DECAY",
        "JUGGLE_HEIGHT_Y",
        "func apply_juggle_plate",
        "func apply_juggle_label",
        "func is_juggle_height",
        # Prefer shared floors stay present when both touch hud_style.
        "LAUNCH_FLASH_ALPHA",
        "LAUNCH_PLATE_MIN",
        "PERFECT_FLASH_ALPHA",
        "DUMMY_CTA_MIN",
        "COMBO_HINT_PLATE_MIN",
    ):
        if needle not in style:
            errors.append(f"hud_style.gd missing {needle}")

    floors = {
        "JUGGLE_FLASH_ALPHA": (0.3, 0.34),
        "JUGGLE_FLASH_ALPHA_MAX": (0.3, 0.34),
        "JUGGLE_FLASH_HOLD": (0.16, 0.28),
        "JUGGLE_FLASH_DECAY": (0.12, 0.25),
        "JUGGLE_HEIGHT_Y": (0.4, 1.2),
        "JUGGLE_LABEL_SIZE": (28, 34),
        "JUGGLE_LABEL_OUTLINE": (7, 9),
    }
    for key, (lo, hi) in floors.items():
        m = re.search(rf"{key}\s*:=\s*([0-9.]+)", style)
        if m is None:
            errors.append(f"{key} missing numeric floor")
            continue
        val = float(m.group(1))
        if val < lo or val > hi + 1e-6:
            errors.append(f"{key}={val} outside deepened phone band [{lo}, {hi}]")

    for key in ("JUGGLE_FLASH_ALPHA", "JUGGLE_FLASH_ALPHA_MAX"):
        m = re.search(rf"{key}\s*:=\s*([0-9.]+)", style)
        if m is None or float(m.group(1)) > 0.34 + 1e-6:
            errors.append(f"{key} must be <= 0.34 (no wash)")

    m = re.search(
        r"JUGGLE_PLATE_MIN\s*:=\s*Vector2\(([0-9.]+),\s*([0-9.]+)\)",
        style,
    )
    if m is None or float(m.group(1)) < 200.0 or float(m.group(2)) < 44.0:
        errors.append("JUGGLE_PLATE_MIN must be at least 200x44")

    juice = JUICE.read_text(encoding="utf-8") if JUICE.is_file() else ""
    for needle in (
        "_poll_juggle_airborne",
        "_trigger_juggle_flash",
        "_any_juggle_airborne",
        "JUGGLE_FLASH_ALPHA",
        "JUGGLE_FLASH_ALPHA_MAX",
        "JUGGLE_FLASH_HOLD",
        "JUGGLE_FG",
        "is_juggle_height",
        "lerpf(0.30, 0.34",
    ):
        if needle not in juice:
            errors.append(f"combat_juice.gd missing {needle}")
    if re.search(r"lerpf\(0\.30,\s*0\.34", juice) is None:
        errors.append("combat_juice.gd must keep soft hit flash lerpf(0.30, 0.34, …)")
    if "emission_enabled = true" in juice:
        errors.append("combat_juice.gd must not enable emission glow")

    hud = HUD.read_text(encoding="utf-8") if HUD.is_file() else ""
    for needle in (
        "air_plate",
        "air_label",
        "_tick_air_cue",
        "_show_air_cue",
        "_hide_air_cue",
        "_fighter_juggle_airborne",
        '"AIR"',
        "apply_juggle_plate",
        "apply_juggle_label",
        "is_juggle_height",
    ):
        if needle not in hud:
            errors.append(f"match_hud.gd missing {needle}")

    scene = HUD_SCENE.read_text(encoding="utf-8") if HUD_SCENE.is_file() else ""
    for needle in ('name="AirPlate"', 'name="AirLabel"', "AIR"):
        if needle not in scene:
            errors.append(f"match_hud.tscn missing {needle}")

    blob = "\n".join([style, juice, hud]).lower().replace("re-tekken", "").replace(
        "retekken", ""
    )
    for ban in BANNED:
        if ban in blob:
            errors.append(f"banned IP string {ban!r}")

    if errors:
        print("check_juggle_airborne_cue: FAIL")
        for e in errors:
            print(f" - {e}")
        return 1
    print(
        "check_juggle_airborne_cue: OK "
        "(deepened soft AIR juggle ≤0.34; LAUNCH + DUMMY + COMBO_HINT floors coexist)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
