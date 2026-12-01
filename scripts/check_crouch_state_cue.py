#!/usr/bin/env python3
"""Smoke: crouch / duck DUCK cue — soft α ≤ ~0.34, HudStyle floors, FRAME_DATA coexistence."""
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
FIGHTER = GODOT / "characters/_shared/fighter_controller.gd"

BANNED = ("kazuya", "heihachi", "mishima", "electric wind")


def main() -> int:
    errors: list[str] = []
    for path in (STYLE, JUICE, HUD, HUD_SCENE, FIGHTER):
        if not path.is_file():
            errors.append(f"missing {path.relative_to(ROOT)}")

    style = STYLE.read_text(encoding="utf-8") if STYLE.is_file() else ""
    for needle in (
        "CROUCH_LABEL_SIZE",
        "CROUCH_LABEL_OUTLINE",
        "CROUCH_FG",
        "CROUCH_PLATE",
        "CROUCH_FLASH_ALPHA",
        "CROUCH_FLASH_ALPHA_MAX",
        "CROUCH_FLASH_HOLD",
        "CROUCH_FLASH_DECAY",
        "func apply_crouch_plate",
        "func apply_crouch_label",
        # Prefer #79 frame-data merge floors stay present when both touch hud_style.
        "FRAME_DATA_SIZE",
        "FRAME_DATA_OUTLINE",
        "FRAME_DATA_FG",
        "FRAME_DATA_PLATE",
        "FRAME_DATA_IDLE",
        "func apply_frame_data_plate",
        "func apply_frame_data_label",
        "func format_frame_data_primary",
        # Keep #78 SIDE floors too.
        "SIDE_FLASH_ALPHA",
        "SIDE_TRAIL_ALPHA",
        "func apply_side_plate",
        "func apply_side_label",
    ):
        if needle not in style:
            errors.append(f"hud_style.gd missing {needle}")

    floors = {
        "CROUCH_FLASH_ALPHA": (0.18, 0.34),
        "CROUCH_FLASH_ALPHA_MAX": (0.2, 0.34),
        "CROUCH_FLASH_HOLD": (0.08, 0.28),
        "CROUCH_FLASH_DECAY": (0.1, 0.25),
        "CROUCH_LABEL_SIZE": (24, 34),
        "CROUCH_LABEL_OUTLINE": (5, 9),
    }
    for key, (lo, hi) in floors.items():
        m = re.search(rf"{key}\s*:=\s*([0-9.]+)", style)
        if m is None:
            errors.append(f"{key} missing numeric floor")
            continue
        val = float(m.group(1))
        if val < lo or val > hi + 1e-6:
            errors.append(f"{key}={val} outside soft phone band [{lo}, {hi}]")

    for key in ("CROUCH_FLASH_ALPHA", "CROUCH_FLASH_ALPHA_MAX"):
        m = re.search(rf"{key}\s*:=\s*([0-9.]+)", style)
        if m is None or float(m.group(1)) > 0.34 + 1e-6:
            errors.append(f"{key} must be <= 0.34 (no wash)")

    m = re.search(r"FRAME_DATA_SIZE\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 20:
        errors.append("hud_style.gd: FRAME_DATA_SIZE must remain >= 20 (coexist with #79)")
    m = re.search(r"FRAME_DATA_OUTLINE\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 5:
        errors.append("hud_style.gd: FRAME_DATA_OUTLINE must remain >= 5 (coexist with #79)")
    m = re.search(r"FRAME_DATA_SUB_SIZE\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 18:
        errors.append("hud_style.gd: FRAME_DATA_SUB_SIZE must remain >= 18 (coexist with #79)")

    juice = JUICE.read_text(encoding="utf-8") if JUICE.is_file() else ""
    for needle in (
        "_poll_crouch",
        "_trigger_crouch_flash",
        "_any_crouch",
        "CROUCH_FLASH_ALPHA",
        "CROUCH_FLASH_ALPHA_MAX",
        "CROUCH_FG",
        "is_presentation_crouch",
        "lerpf(0.2, 0.34",
    ):
        if needle not in juice:
            errors.append(f"combat_juice.gd missing {needle}")
    if re.search(r"lerpf\(0\.2,\s*0\.34", juice) is None:
        errors.append("combat_juice.gd must keep soft hit flash lerpf(0.2, 0.34, …)")
    if "emission_enabled = true" in juice:
        errors.append("combat_juice.gd must not enable emission glow")

    hud = HUD.read_text(encoding="utf-8") if HUD.is_file() else ""
    for needle in (
        "crouch_plate",
        "crouch_label",
        "_tick_crouch_cue",
        "_show_crouch_cue",
        "_hide_crouch_cue",
        "_fighter_crouch",
        '"DUCK"',
        "apply_crouch_plate",
        "apply_crouch_label",
        "is_presentation_crouch",
        "side_plate",
        "apply_side_plate",
        "frame_data_plate",
        "apply_frame_data_plate",
        "_refresh_frame_data",
    ):
        if needle not in hud:
            errors.append(f"match_hud.gd missing {needle}")

    scene = HUD_SCENE.read_text(encoding="utf-8") if HUD_SCENE.is_file() else ""
    for needle in (
        'name="CrouchPlate"',
        'name="CrouchLabel"',
        "DUCK",
        'name="SidePlate"',
        'name="FrameDataPlate"',
        'name="FrameDataLabel"',
    ):
        if needle not in scene:
            errors.append(f"match_hud.tscn missing {needle}")

    fighter = FIGHTER.read_text(encoding="utf-8") if FIGHTER.is_file() else ""
    for needle in (
        "holding_down",
        "func is_presentation_crouch",
        "presentation-only",
        'actions.get("down"',
    ):
        if needle not in fighter:
            errors.append(f"fighter_controller.gd missing {needle}")

    blob = "\n".join([style, juice, hud, fighter]).lower()
    for ban in BANNED:
        if ban in blob:
            errors.append(f"banned IP string {ban!r}")

    if errors:
        print("check_crouch_state_cue: FAIL")
        for e in errors:
            print(f" - {e}")
        return 1
    print("check_crouch_state_cue: OK (soft DUCK crouch ≤0.34; FRAME_DATA floors coexist)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
