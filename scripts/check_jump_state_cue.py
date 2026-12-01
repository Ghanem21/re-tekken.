#!/usr/bin/env python3
"""Smoke: soft JUMP hop cue — α ≤ ~0.34, HudStyle floors, SIDE coexistence."""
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
        "JUMP_LABEL_SIZE",
        "JUMP_LABEL_OUTLINE",
        "JUMP_FG",
        "JUMP_PLATE",
        "JUMP_FLASH_ALPHA",
        "JUMP_FLASH_ALPHA_MAX",
        "JUMP_FLASH_HOLD",
        "JUMP_FLASH_DECAY",
        "func apply_jump_plate",
        "func apply_jump_label",
        # Prefer #78/#80 shared floors stay present when both touch hud_style.
        "SIDE_FLASH_ALPHA",
        "SIDE_TRAIL_ALPHA",
        "func apply_side_plate",
        "func apply_side_label",
        "CROUCH_FLASH_ALPHA",
        "CROUCH_PLATE",
        "func apply_crouch_plate",
        "func apply_crouch_label",
        "FRAME_DATA_SIZE",
        "func apply_frame_data_plate",
    ):
        if needle not in style:
            errors.append(f"hud_style.gd missing {needle}")

    floors = {
        "JUMP_FLASH_ALPHA": (0.18, 0.34),
        "JUMP_FLASH_ALPHA_MAX": (0.2, 0.34),
        "JUMP_FLASH_HOLD": (0.08, 0.28),
        "JUMP_FLASH_DECAY": (0.1, 0.25),
        "JUMP_LABEL_SIZE": (24, 34),
        "JUMP_LABEL_OUTLINE": (5, 9),
    }
    for key, (lo, hi) in floors.items():
        m = re.search(rf"{key}\s*:=\s*([0-9.]+)", style)
        if m is None:
            errors.append(f"{key} missing numeric floor")
            continue
        val = float(m.group(1))
        if val < lo or val > hi + 1e-6:
            errors.append(f"{key}={val} outside soft phone band [{lo}, {hi}]")

    for key in ("JUMP_FLASH_ALPHA", "JUMP_FLASH_ALPHA_MAX"):
        m = re.search(rf"{key}\s*:=\s*([0-9.]+)", style)
        if m is None or float(m.group(1)) > 0.34 + 1e-6:
            errors.append(f"{key} must be <= 0.34 (no wash)")

    juice = JUICE.read_text(encoding="utf-8") if JUICE.is_file() else ""
    for needle in (
        "_poll_jump",
        "_trigger_jump_flash",
        "_any_jump",
        "JUMP_FLASH_ALPHA",
        "JUMP_FLASH_ALPHA_MAX",
        "JUMP_FG",
        "FighterState.JUMP",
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
        "jump_plate",
        "jump_label",
        "_tick_jump_cue",
        "_show_jump_cue",
        "_hide_jump_cue",
        "_fighter_jumping",
        '"JUMP"',
        "apply_jump_plate",
        "apply_jump_label",
        "FighterState.JUMP",
        "side_plate",
        "apply_side_plate",
    ):
        if needle not in hud:
            errors.append(f"match_hud.gd missing {needle}")

    scene = HUD_SCENE.read_text(encoding="utf-8") if HUD_SCENE.is_file() else ""
    for needle in (
        'name="JumpPlate"',
        'name="JumpLabel"',
        "JUMP",
        'name="SidePlate"',
    ):
        if needle not in scene:
            errors.append(f"match_hud.tscn missing {needle}")

    blob = "\n".join([style, juice, hud]).lower().replace("re-tekken", "").replace("retekken", "")
    for ban in BANNED:
        if ban in blob:
            errors.append(f"banned IP string {ban!r}")

    if errors:
        print("check_jump_state_cue: FAIL")
        for e in errors:
            print(f" - {e}")
        return 1
    print("check_jump_state_cue: OK (soft JUMP hop ≤0.34; CROUCH + SIDE + FRAME_DATA floors coexist)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
