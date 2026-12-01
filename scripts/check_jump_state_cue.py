#!/usr/bin/env python3
"""Smoke: soft JUMP hop cue — deepened α ≤ ~0.34, HudStyle floors."""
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
        "JUMP_PLATE_MIN",
        "JUMP_FLASH_ALPHA",
        "JUMP_FLASH_ALPHA_MAX",
        "JUMP_FLASH_HOLD",
        "JUMP_FLASH_DECAY",
        "func apply_jump_plate",
        "func apply_jump_label",
        # Prefer shared floors stay present when UI + visual both touch hud_style.
        "HEALTH_PLATE",
        "HEALTH_PLATE_MIN",
        "BAR_HEIGHT",
        "func apply_health_plate",
        "SIDE_FLASH_ALPHA",
        "SIDE_TRAIL_ALPHA",
        "SIDE_PLATE_MIN",
        "func apply_side_plate",
        "func apply_side_label",
        "CROUCH_FLASH_ALPHA",
        "CROUCH_PLATE",
        "CROUCH_PLATE_MIN",
        "func apply_crouch_plate",
        "func apply_crouch_label",
        "FRAME_DATA_SIZE",
        "FRAME_DATA_PLATE",
        "FRAME_DATA_PLATE_MIN",
        "func apply_frame_data_plate",
    ):
        if needle not in style:
            errors.append(f"hud_style.gd missing {needle}")

    floors = {
        "JUMP_FLASH_ALPHA": (0.3, 0.34),
        "JUMP_FLASH_ALPHA_MAX": (0.3, 0.34),
        "JUMP_FLASH_HOLD": (0.16, 0.28),
        "JUMP_FLASH_DECAY": (0.12, 0.25),
        "JUMP_LABEL_SIZE": (28, 34),
        "JUMP_LABEL_OUTLINE": (7, 9),
    }
    for key, (lo, hi) in floors.items():
        m = re.search(rf"{key}\s*:=\s*([0-9.]+)", style)
        if m is None:
            errors.append(f"{key} missing numeric floor")
            continue
        val = float(m.group(1))
        if val < lo or val > hi + 1e-6:
            errors.append(f"{key}={val} outside deepened phone band [{lo}, {hi}]")

    for key in ("JUMP_FLASH_ALPHA", "JUMP_FLASH_ALPHA_MAX"):
        m = re.search(rf"{key}\s*:=\s*([0-9.]+)", style)
        if m is None or float(m.group(1)) > 0.34 + 1e-6:
            errors.append(f"{key} must be <= 0.34 (no wash)")

    m = re.search(
        r"JUMP_PLATE_MIN\s*:=\s*Vector2\(([0-9.]+),\s*([0-9.]+)\)",
        style,
    )
    if m is None or float(m.group(1)) < 200.0 or float(m.group(2)) < 44.0:
        errors.append("JUMP_PLATE_MIN must be at least 200x44")
    alpha = re.search(
        r"JUMP_PLATE\s*:=\s*Color\(\s*[0-9.]+,\s*[0-9.]+,\s*[0-9.]+,\s*([0-9.]+)\s*\)",
        style,
    )
    if alpha is None or float(alpha.group(1)) < 0.84:
        errors.append("JUMP_PLATE alpha must be >= 0.84")

    # HEALTH_PLATE_* (#106) + CROUCH (#105) + SIDE (#103) + FRAME_DATA (#104).
    m = re.search(
        r"HEALTH_PLATE_MIN\s*:=\s*Vector2\(([0-9.]+),\s*([0-9.]+)\)",
        style,
    )
    if m is None or float(m.group(2)) < 104.0:
        errors.append("HEALTH_PLATE_MIN height must be >= 104 (#106)")
    health_alpha = re.search(
        r"HEALTH_PLATE\s*:=\s*Color\(\s*[0-9.]+,\s*[0-9.]+,\s*[0-9.]+,\s*([0-9.]+)\s*\)",
        style,
    )
    if health_alpha is None or float(health_alpha.group(1)) < 0.86:
        errors.append("HEALTH_PLATE alpha must be >= 0.86 (#106)")
    m = re.search(r"BAR_HEIGHT\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 44:
        errors.append("BAR_HEIGHT must be >= 44 (#106)")
    m = re.search(r"CROUCH_FLASH_ALPHA\s*:=\s*([0-9.]+)", style)
    if m is None or float(m.group(1)) < 0.3:
        errors.append("CROUCH_FLASH_ALPHA must be >= 0.3 (#105 deepen)")
    m = re.search(
        r"CROUCH_PLATE_MIN\s*:=\s*Vector2\(([0-9.]+),\s*([0-9.]+)\)",
        style,
    )
    if m is None or float(m.group(1)) < 200.0 or float(m.group(2)) < 44.0:
        errors.append("CROUCH_PLATE_MIN must be at least 200x44 (#105)")
    m = re.search(r"SIDE_FLASH_ALPHA\s*:=\s*([0-9.]+)", style)
    if m is None or float(m.group(1)) < 0.3:
        errors.append("SIDE_FLASH_ALPHA must be >= 0.3 (#103 deepen)")
    m = re.search(
        r"SIDE_PLATE_MIN\s*:=\s*Vector2\(([0-9.]+),\s*([0-9.]+)\)",
        style,
    )
    if m is None or float(m.group(1)) < 200.0 or float(m.group(2)) < 44.0:
        errors.append("SIDE_PLATE_MIN must be at least 200x44 (#103)")
    m = re.search(r"FRAME_DATA_SIZE\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 24:
        errors.append("FRAME_DATA_SIZE must be >= 24 (#104)")
    m = re.search(
        r"FRAME_DATA_PLATE_MIN\s*:=\s*Vector2\(([0-9.]+),\s*([0-9.]+)\)",
        style,
    )
    if m is None or float(m.group(2)) < 96.0:
        errors.append("FRAME_DATA_PLATE_MIN height must be >= 96 (#104)")
    fd_alpha = re.search(
        r"FRAME_DATA_PLATE\s*:=\s*Color\(\s*[0-9.]+,\s*[0-9.]+,\s*[0-9.]+,\s*([0-9.]+)\s*\)",
        style,
    )
    if fd_alpha is None or float(fd_alpha.group(1)) < 0.86:
        errors.append("FRAME_DATA_PLATE alpha must be >= 0.86 (#104)")

    juice = JUICE.read_text(encoding="utf-8") if JUICE.is_file() else ""
    for needle in (
        "_poll_jump",
        "_trigger_jump_flash",
        "_any_jump",
        "JUMP_FLASH_ALPHA",
        "JUMP_FLASH_ALPHA_MAX",
        "JUMP_FG",
        "FighterState.JUMP",
        "lerpf(0.28, 0.34",
    ):
        if needle not in juice:
            errors.append(f"combat_juice.gd missing {needle}")
    if re.search(r"lerpf\(0\.28,\s*0\.34", juice) is None:
        errors.append("combat_juice.gd must keep soft hit flash lerpf(0.28, 0.34, …)")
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
        "apply_health_plate",
    ):
        if needle not in hud:
            errors.append(f"match_hud.gd missing {needle}")

    scene = HUD_SCENE.read_text(encoding="utf-8") if HUD_SCENE.is_file() else ""
    for needle in (
        'name="JumpPlate"',
        'name="JumpLabel"',
        "JUMP",
        'name="SidePlate"',
        'name="HealthPlate"',
    ):
        if needle not in scene:
            errors.append(f"match_hud.tscn missing {needle}")

    blob = "\n".join([style, juice, hud]).lower().replace(
        "re-tekken", ""
    ).replace("retekken", "")
    for ban in BANNED:
        if ban in blob:
            errors.append(f"banned IP string {ban!r}")

    if errors:
        print("check_jump_state_cue: FAIL")
        for e in errors:
            print(f" - {e}")
        return 1
    print(
        "check_jump_state_cue: OK "
        "(deepened soft JUMP ≤0.34; HEALTH_PLATE + CROUCH + SIDE + FRAME_DATA coexist)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
