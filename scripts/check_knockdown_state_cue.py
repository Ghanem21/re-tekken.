#!/usr/bin/env python3
"""Smoke: knockdown DOWN cue — soft α ≤ ~0.34, HudStyle floors, JUMP coexistence."""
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
        "KD_LABEL_SIZE",
        "KD_LABEL_OUTLINE",
        "KD_FG",
        "KD_PLATE",
        "KD_FLASH_ALPHA",
        "KD_FLASH_ALPHA_MAX",
        "KD_FLASH_HOLD",
        "KD_FLASH_DECAY",
        "func apply_kd_plate",
        "func apply_kd_label",
        # Prefer #80/#81 shared floors stay present when both touch hud_style.
        "CROUCH_FLASH_ALPHA",
        "CROUCH_FG",
        "func apply_crouch_plate",
        "func apply_crouch_label",
        "JUMP_FLASH_ALPHA",
        "JUMP_FG",
        "func apply_jump_plate",
        "func apply_jump_label",
    ):
        if needle not in style:
            errors.append(f"hud_style.gd missing {needle}")

    floors = {
        "KD_FLASH_ALPHA": (0.18, 0.34),
        "KD_FLASH_ALPHA_MAX": (0.2, 0.34),
        "KD_FLASH_HOLD": (0.08, 0.28),
        "KD_FLASH_DECAY": (0.1, 0.25),
        "KD_LABEL_SIZE": (24, 34),
        "KD_LABEL_OUTLINE": (5, 9),
    }
    for key, (lo, hi) in floors.items():
        m = re.search(rf"{key}\s*:=\s*([0-9.]+)", style)
        if m is None:
            errors.append(f"{key} missing numeric floor")
            continue
        val = float(m.group(1))
        if val < lo or val > hi + 1e-6:
            errors.append(f"{key}={val} outside soft phone band [{lo}, {hi}]")

    for key in ("KD_FLASH_ALPHA", "KD_FLASH_ALPHA_MAX"):
        m = re.search(rf"{key}\s*:=\s*([0-9.]+)", style)
        if m is None or float(m.group(1)) > 0.34 + 1e-6:
            errors.append(f"{key} must be <= 0.34 (no wash)")

    juice = JUICE.read_text(encoding="utf-8") if JUICE.is_file() else ""
    for needle in (
        "_poll_knockdown",
        "_trigger_kd_flash",
        "_any_knockdown",
        "KD_FLASH_ALPHA",
        "KD_FLASH_ALPHA_MAX",
        "KD_FG",
        "FighterState.KNOCKDOWN",
        "_poll_jump",
        "JUMP_FLASH_ALPHA",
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
        "kd_plate",
        "kd_label",
        "_tick_kd_cue",
        "_show_kd_cue",
        "_hide_kd_cue",
        "_fighter_knockdown",
        '"DOWN"',
        "apply_kd_plate",
        "apply_kd_label",
        "FighterState.KNOCKDOWN",
        "jump_plate",
        "apply_jump_plate",
        "_tick_jump_cue",
        "crouch_plate",
        "apply_crouch_plate",
    ):
        if needle not in hud:
            errors.append(f"match_hud.gd missing {needle}")
    # Truncated #81 crouch helper must stay closed after JUMP merge.
    if re.search(
        r"func _fighter_crouch\(\) -> bool:.*?if f\.is_presentation_crouch\(\):\s*return true\s*return false",
        hud,
        re.S,
    ) is None:
        errors.append("match_hud.gd _fighter_crouch must return true/false (not truncated)")

    scene = HUD_SCENE.read_text(encoding="utf-8") if HUD_SCENE.is_file() else ""
    for needle in (
        'name="KdPlate"',
        'name="KdLabel"',
        "DOWN",
        'name="JumpPlate"',
        'name="CrouchPlate"',
    ):
        if needle not in scene:
            errors.append(f"match_hud.tscn missing {needle}")

    blob = "\n".join([style, juice, hud]).lower().replace("re-tekken", "").replace("retekken", "")
    for ban in BANNED:
        if ban in blob:
            errors.append(f"banned IP string {ban!r}")

    if errors:
        print("check_knockdown_state_cue: FAIL")
        for e in errors:
            print(f" - {e}")
        return 1
    print("check_knockdown_state_cue: OK (soft DOWN knockdown ≤0.34; JUMP + CROUCH floors coexist)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
