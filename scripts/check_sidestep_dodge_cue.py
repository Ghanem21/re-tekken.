#!/usr/bin/env python3
"""Smoke: sidestep / dash SIDE trail cue — soft α ≤ ~0.34, HudStyle floors, INPUT_BUFFER coexist."""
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

BANNED = ("kazuya", "heihachi", "mishima", "electric wind")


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
        "SIDE_FLASH_ALPHA",
        "SIDE_FLASH_ALPHA_MAX",
        "SIDE_TRAIL_ALPHA",
        "SIDE_TRAIL_ALPHA_MAX",
        "SIDE_FLASH_HOLD",
        "SIDE_FLASH_DECAY",
        "SIDE_TRAIL_HOLD",
        "func apply_side_plate",
        "func apply_side_label",
        # Prefer #77 input-buffer merge floors stay present when both touch hud_style.
        "INPUT_BUFFER_SIZE",
        "INPUT_BUFFER_OUTLINE",
        "INPUT_BUFFER_FG",
        "INPUT_BUFFER_PLATE",
        "INPUT_BUFFER_MAX_EVENTS",
        "func apply_input_buffer_plate",
        "func apply_input_buffer_label",
        "func format_input_buffer_line",
    ):
        if needle not in style:
            errors.append(f"hud_style.gd missing {needle}")

    floors = {
        "SIDE_FLASH_ALPHA": (0.18, 0.34),
        "SIDE_FLASH_ALPHA_MAX": (0.2, 0.34),
        "SIDE_TRAIL_ALPHA": (0.18, 0.34),
        "SIDE_TRAIL_ALPHA_MAX": (0.2, 0.34),
        "SIDE_FLASH_HOLD": (0.08, 0.28),
        "SIDE_FLASH_DECAY": (0.1, 0.25),
        "SIDE_TRAIL_HOLD": (0.1, 0.4),
        "SIDE_LABEL_SIZE": (24, 34),
        "SIDE_LABEL_OUTLINE": (5, 9),
    }
    for key, (lo, hi) in floors.items():
        m = re.search(rf"{key}\s*:=\s*([0-9.]+)", style)
        if m is None:
            errors.append(f"{key} missing numeric floor")
            continue
        val = float(m.group(1))
        if val < lo or val > hi + 1e-6:
            errors.append(f"{key}={val} outside soft phone band [{lo}, {hi}]")

    for key in (
        "SIDE_FLASH_ALPHA",
        "SIDE_FLASH_ALPHA_MAX",
        "SIDE_TRAIL_ALPHA",
        "SIDE_TRAIL_ALPHA_MAX",
    ):
        m = re.search(rf"{key}\s*:=\s*([0-9.]+)", style)
        if m is None or float(m.group(1)) > 0.34 + 1e-6:
            errors.append(f"{key} must be <= 0.34 (no wash)")

    m = re.search(r"INPUT_BUFFER_SIZE\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 20:
        errors.append("hud_style.gd: INPUT_BUFFER_SIZE must remain >= 20 (coexist with #77)")
    m = re.search(r"INPUT_BUFFER_OUTLINE\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 5:
        errors.append("hud_style.gd: INPUT_BUFFER_OUTLINE must remain >= 5 (coexist with #77)")
    m = re.search(r"INPUT_BUFFER_MAX_EVENTS\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 4:
        errors.append("hud_style.gd: INPUT_BUFFER_MAX_EVENTS must remain >= 4 (coexist with #77)")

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

    blob = "\n".join([style, juice, hud]).lower()
    for ban in BANNED:
        if ban in blob:
            errors.append(f"banned IP string {ban!r}")

    if errors:
        print("check_sidestep_dodge_cue: FAIL")
        for e in errors:
            print(f" - {e}")
        return 1
    print("check_sidestep_dodge_cue: OK (soft SIDE trail ≤0.34; INPUT_BUFFER floors coexist)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
