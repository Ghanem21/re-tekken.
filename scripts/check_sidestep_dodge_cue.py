#!/usr/bin/env python3
"""Smoke: sidestep / dash SIDE trail cue — deepened soft α ≤ ~0.34, HudStyle floors."""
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
        "SIDE_LABEL_SIZE",
        "SIDE_LABEL_OUTLINE",
        "SIDE_FG",
        "SIDE_PLATE",
        "SIDE_PLATE_MIN",
        "SIDE_FLASH_ALPHA",
        "SIDE_FLASH_ALPHA_MAX",
        "SIDE_TRAIL_ALPHA",
        "SIDE_TRAIL_ALPHA_MAX",
        "SIDE_FLASH_HOLD",
        "SIDE_FLASH_DECAY",
        "SIDE_TRAIL_HOLD",
        "func apply_side_plate",
        "func apply_side_label",
        # Prefer shared floors stay present when UI + visual both touch hud_style.
        "INPUT_BUFFER_SIZE",
        "INPUT_BUFFER_OUTLINE",
        "INPUT_BUFFER_FG",
        "INPUT_BUFFER_PLATE",
        "INPUT_BUFFER_PLATE_MIN",
        "INPUT_BUFFER_MAX_EVENTS",
        "func apply_input_buffer_plate",
        "func apply_input_buffer_label",
        "func format_input_buffer_line",
        "WAKE_FLASH_ALPHA",
        "WAKE_PLATE_MIN",
        "RESULT_NAME_SIZE",
        "RESULT_NAME_PLATE",
        "RESULT_NAME_PLATE_MIN",
    ):
        if needle not in style:
            errors.append(f"hud_style.gd missing {needle}")

    floors = {
        "SIDE_FLASH_ALPHA": (0.3, 0.34),
        "SIDE_FLASH_ALPHA_MAX": (0.3, 0.34),
        "SIDE_TRAIL_ALPHA": (0.3, 0.34),
        "SIDE_TRAIL_ALPHA_MAX": (0.3, 0.34),
        "SIDE_FLASH_HOLD": (0.16, 0.28),
        "SIDE_FLASH_DECAY": (0.12, 0.25),
        "SIDE_TRAIL_HOLD": (0.1, 0.4),
        "SIDE_LABEL_SIZE": (28, 34),
        "SIDE_LABEL_OUTLINE": (7, 9),
    }
    for key, (lo, hi) in floors.items():
        m = re.search(rf"{key}\s*:=\s*([0-9.]+)", style)
        if m is None:
            errors.append(f"{key} missing numeric floor")
            continue
        val = float(m.group(1))
        if val < lo or val > hi + 1e-6:
            errors.append(f"{key}={val} outside deepened phone band [{lo}, {hi}]")

    for key in (
        "SIDE_FLASH_ALPHA",
        "SIDE_FLASH_ALPHA_MAX",
        "SIDE_TRAIL_ALPHA",
        "SIDE_TRAIL_ALPHA_MAX",
    ):
        m = re.search(rf"{key}\s*:=\s*([0-9.]+)", style)
        if m is None or float(m.group(1)) > 0.34 + 1e-6:
            errors.append(f"{key} must be <= 0.34 (no wash)")

    m = re.search(
        r"SIDE_PLATE_MIN\s*:=\s*Vector2\(([0-9.]+),\s*([0-9.]+)\)",
        style,
    )
    if m is None or float(m.group(1)) < 200.0 or float(m.group(2)) < 44.0:
        errors.append("SIDE_PLATE_MIN must be at least 200x44")
    alpha = re.search(
        r"SIDE_PLATE\s*:=\s*Color\(\s*[0-9.]+,\s*[0-9.]+,\s*[0-9.]+,\s*([0-9.]+)\s*\)",
        style,
    )
    if alpha is None or float(alpha.group(1)) < 0.84:
        errors.append("SIDE_PLATE alpha must be >= 0.84")

    # INPUT_BUFFER_* (#102) + WAKE (#101) + RESULT (#100).
    m = re.search(r"INPUT_BUFFER_SIZE\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 24:
        errors.append("INPUT_BUFFER_SIZE must be >= 24 (#102)")
    m = re.search(r"INPUT_BUFFER_OUTLINE\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 7:
        errors.append("INPUT_BUFFER_OUTLINE must be >= 7 (#102)")
    m = re.search(
        r"INPUT_BUFFER_PLATE_MIN\s*:=\s*Vector2\(([0-9.]+),\s*([0-9.]+)\)",
        style,
    )
    if m is None or float(m.group(2)) < 64.0:
        errors.append("INPUT_BUFFER_PLATE_MIN height must be >= 64 (#102)")
    buf_alpha = re.search(
        r"INPUT_BUFFER_PLATE\s*:=\s*Color\(\s*[0-9.]+,\s*[0-9.]+,\s*[0-9.]+,\s*([0-9.]+)\s*\)",
        style,
    )
    if buf_alpha is None or float(buf_alpha.group(1)) < 0.86:
        errors.append("INPUT_BUFFER_PLATE alpha must be >= 0.86 (#102)")
    m = re.search(r"INPUT_BUFFER_MAX_EVENTS\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 4:
        errors.append("INPUT_BUFFER_MAX_EVENTS must remain >= 4")
    m = re.search(r"WAKE_FLASH_ALPHA\s*:=\s*([0-9.]+)", style)
    if m is None or float(m.group(1)) < 0.3:
        errors.append("WAKE_FLASH_ALPHA must be >= 0.3 (#101 deepen)")
    m = re.search(
        r"WAKE_PLATE_MIN\s*:=\s*Vector2\(([0-9.]+),\s*([0-9.]+)\)",
        style,
    )
    if m is None or float(m.group(1)) < 200.0 or float(m.group(2)) < 44.0:
        errors.append("WAKE_PLATE_MIN must be at least 200x44 (#101)")
    m = re.search(r"RESULT_NAME_SIZE\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 28:
        errors.append("RESULT_NAME_SIZE must be >= 28 (#100)")
    m = re.search(
        r"RESULT_NAME_PLATE_MIN\s*:=\s*Vector2\(([0-9.]+),\s*([0-9.]+)\)",
        style,
    )
    if m is None or float(m.group(2)) < 96.0:
        errors.append("RESULT_NAME_PLATE_MIN height must be >= 96 (#100)")
    result_alpha = re.search(
        r"RESULT_NAME_PLATE\s*:=\s*Color\(\s*[0-9.]+,\s*[0-9.]+,\s*[0-9.]+,\s*([0-9.]+)\s*\)",
        style,
    )
    if result_alpha is None or float(result_alpha.group(1)) < 0.86:
        errors.append("RESULT_NAME_PLATE alpha must be >= 0.86 (#100)")

    juice = JUICE.read_text(encoding="utf-8") if JUICE.is_file() else ""
    for needle in (
        "_poll_sidestep",
        "_trigger_side_flash",
        "_spawn_side_trails",
        "_any_sidestep",
        "SIDE_FLASH_ALPHA",
        "SIDE_FLASH_ALPHA_MAX",
        "SIDE_TRAIL_ALPHA",
        "SIDE_TRAIL_ALPHA_MAX",
        "SIDE_FG",
        "FighterState.DASH",
        "emission_enabled = false",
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
        "side_plate",
        "side_label",
        "_tick_side_cue",
        "_show_side_cue",
        "_hide_side_cue",
        "_fighter_sidestep",
        '"SIDE"',
        "apply_side_plate",
        "apply_side_label",
        "input_buffer_plate",
        "apply_input_buffer_plate",
        "_refresh_input_buffer_strip",
    ):
        if needle not in hud:
            errors.append(f"match_hud.gd missing {needle}")

    scene = HUD_SCENE.read_text(encoding="utf-8") if HUD_SCENE.is_file() else ""
    for needle in (
        'name="SidePlate"',
        'name="SideLabel"',
        "SIDE",
        'name="InputBufferPlate"',
        'name="InputBufferLabel"',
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
        print("check_sidestep_dodge_cue: FAIL")
        for e in errors:
            print(f" - {e}")
        return 1
    print(
        "check_sidestep_dodge_cue: OK "
        "(deepened soft SIDE ≤0.34; INPUT_BUFFER + WAKE + RESULT coexist)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
