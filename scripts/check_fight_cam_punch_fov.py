#!/usr/bin/env python3
"""Smoke: fight-cam hit punch / FOV deepen — soft caps, no nausea; SETUP_META + micro VFX coexist."""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GODOT = ROOT / "godot"
CAM = GODOT / "stages/fight_camera.gd"
JUICE = GODOT / "vfx/combat_juice.gd"
STYLE = GODOT / "ui/hud/hud_style.gd"

BANNED = ("kazuya", "heihachi", "mishima", "electric wind")


def main() -> int:
    errors: list[str] = []
    for path in (CAM, JUICE, STYLE):
        if not path.is_file():
            errors.append(f"missing {path.relative_to(ROOT)}")

    cam = CAM.read_text(encoding="utf-8") if CAM.is_file() else ""
    for needle in (
        "PUNCH_OFFSET_MAX",
        "PUNCH_AMOUNT_MAX",
        "PUNCH_FOV_MAX",
        "PUNCH_TIME_MAX",
        "PUNCH_FOV_LERP",
        "BLOCK_PUNCH_FOV",
        "clamp_punch_offset",
    ):
        if needle not in cam:
            errors.append(f"fight_camera.gd missing {needle}")

    floors = {
        "PUNCH_OFFSET_MAX": (0.25, 0.4),
        "PUNCH_AMOUNT_MAX": (0.30, 0.32),
        "PUNCH_FOV_MAX": (2.55, 2.6),
        "PUNCH_TIME_MAX": (0.16, 0.26),
        "PUNCH_FOV_LERP": (0.15, 0.3),
    }
    for key, (lo, hi) in floors.items():
        m = re.search(rf"{key}\s*:=\s*([0-9.]+)", cam)
        if m is None:
            errors.append(f"{key} missing numeric floor")
            continue
        val = float(m.group(1))
        if val < lo or val > hi:
            errors.append(f"{key}={val} outside soft phone band [{lo}, {hi}]")

    juice = JUICE.read_text(encoding="utf-8") if JUICE.is_file() else ""
    for needle in (
        "FightCamera.PUNCH_FOV_MAX",
        "FightCamera.PUNCH_AMOUNT_MAX",
        "FightCamera.PUNCH_TIME_MAX",
        "FightCamera.PUNCH_FOV_LERP",
        "clamp_punch_offset",
        "_trigger_camera_punch",
        "HudStyle.FREEZE_FLASH_FOV_MAX",
    ):
        if needle not in juice:
            errors.append(f"combat_juice.gd missing {needle}")

    versus = (GODOT / "stages/local_versus.gd").read_text(encoding="utf-8")
    if "clamp_punch_offset" not in versus or "FightCamera.apply" not in versus:
        errors.append("local_versus.gd must clamp punch then FightCamera.apply")

    # Leave FREEZE FOV alone; punch deepen must not raise freeze wash.
    style = STYLE.read_text(encoding="utf-8") if STYLE.is_file() else ""
    m = re.search(r"FREEZE_FLASH_FOV_MAX\s*:=\s*([0-9.]+)", style)
    if m is None or abs(float(m.group(1)) - 3.6) > 1e-6:
        errors.append("hud_style.gd: FREEZE_FLASH_FOV_MAX must remain 3.6 (leave alone)")

    # #120 SETUP_META + #119 micro VFX coexistence floors.
    m = re.search(r"SETUP_META_SIZE\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 20:
        errors.append("hud_style.gd: SETUP_META_SIZE must remain >= 20 (coexist)")
    m = re.search(r"SETUP_META_OUTLINE\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 7:
        errors.append("hud_style.gd: SETUP_META_OUTLINE must remain >= 7 (coexist)")
    m = re.search(r"BLOCK_FLASH_DECAY\s*:=\s*([0-9.]+)", style)
    if m is None or abs(float(m.group(1)) - 0.18) > 1e-6:
        errors.append("hud_style.gd: BLOCK_FLASH_DECAY must remain 0.18 (coexist)")
    m = re.search(r"BANNER_PLATE_TINT\s*:=\s*([0-9.]+)", style)
    if m is None or not (0.28 <= float(m.group(1)) <= 0.34):
        errors.append("hud_style.gd: BANNER_PLATE_TINT must stay soft in [0.28, 0.34] (coexist)")

    # Named flash floors + stage lighting stay untouched by this deepen.
    for needle in (
        "BLOCK_FLASH_ALPHA",
        "STUN_FLASH_ALPHA",
        "MIN_KEY_ENERGY",
    ):
        # Only assert flash alphas still present on HudStyle; lighting lives on StageVisual.
        if needle.endswith("ALPHA") and needle not in style:
            errors.append(f"hud_style.gd missing {needle} (named flashes leave alone)")
    visual = (GODOT / "stages/stage_visual.gd").read_text(encoding="utf-8")
    m = re.search(r"MIN_KEY_ENERGY\s*:=\s*([0-9.]+)", visual)
    if m is None or abs(float(m.group(1)) - 1.35) > 1e-6:
        errors.append("stage_visual.gd: MIN_KEY_ENERGY must remain 1.35 (leave lighting alone)")

    blob = "\n".join([cam, juice, versus, style]).lower()
    for ban in BANNED:
        if ban in blob:
            errors.append(f"banned IP string {ban!r}")

    if errors:
        print("check_fight_cam_punch_fov: FAIL")
        for e in errors:
            print(f" - {e}")
        return 1
    print(
        "check_fight_cam_punch_fov: OK "
        "(PUNCH_FOV_MAX≥2.55 AMOUNT≥0.30; SETUP_META + micro VFX coexist; FREEZE FOV left)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
