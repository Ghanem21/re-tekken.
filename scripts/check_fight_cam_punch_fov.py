#!/usr/bin/env python3
"""Smoke: fight-cam hit punch / FOV — soft caps, no nausea, phone-readable."""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GODOT = ROOT / "godot"
CAM = GODOT / "stages/fight_camera.gd"
JUICE = GODOT / "vfx/combat_juice.gd"

BANNED = ("kazuya", "heihachi", "mishima", "electric wind")


def main() -> int:
    errors: list[str] = []
    for path in (CAM, JUICE):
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
        "PUNCH_AMOUNT_MAX": (0.22, 0.32),
        "PUNCH_FOV_MAX": (1.8, 2.6),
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
    ):
        if needle not in juice:
            errors.append(f"combat_juice.gd missing {needle}")

    versus = (GODOT / "stages/local_versus.gd").read_text(encoding="utf-8")
    if "clamp_punch_offset" not in versus or "FightCamera.apply" not in versus:
        errors.append("local_versus.gd must clamp punch then FightCamera.apply")

    blob = "\n".join([cam, juice, versus]).lower()
    for ban in BANNED:
        if ban in blob:
            errors.append(f"banned IP string {ban!r}")

    if errors:
        print("check_fight_cam_punch_fov: FAIL")
        for e in errors:
            print(f" - {e}")
        return 1
    print("check_fight_cam_punch_fov: OK (soft punch/FOV caps, no nausea)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
