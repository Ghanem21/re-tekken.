#!/usr/bin/env python3
"""Smoke: wall bounce/splat — soft α ≤ ~0.34, HudStyle floors, no wash."""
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
        "WALL_LABEL_SIZE",
        "WALL_LABEL_OUTLINE",
        "WALL_FG",
        "WALL_PLATE",
        "WALL_FLASH_ALPHA",
        "WALL_FLASH_ALPHA_MAX",
        "WALL_FLASH_HOLD",
        "WALL_FLASH_DECAY",
        "WALL_EDGE_X",
        "func apply_wall_plate",
        "func apply_wall_label",
        "func near_wall_edge",
    ):
        if needle not in style:
            errors.append(f"hud_style.gd missing {needle}")

    floors = {
        "WALL_FLASH_ALPHA": (0.18, 0.34),
        "WALL_FLASH_ALPHA_MAX": (0.2, 0.34),
        "WALL_FLASH_HOLD": (0.1, 0.28),
        "WALL_FLASH_DECAY": (0.1, 0.25),
        "WALL_EDGE_X": (10.5, 11.8),
        "WALL_LABEL_SIZE": (24, 34),
    }
    for key, (lo, hi) in floors.items():
        m = re.search(rf"{key}\s*:=\s*([0-9.]+)", style)
        if m is None:
            errors.append(f"{key} missing numeric floor")
            continue
        val = float(m.group(1))
        if val < lo or val > hi + 1e-6:
            errors.append(f"{key}={val} outside soft phone band [{lo}, {hi}]")

    m = re.search(r"WALL_FLASH_ALPHA_MAX\s*:=\s*([0-9.]+)", style)
    if m is None or float(m.group(1)) > 0.34 + 1e-6:
        errors.append("WALL_FLASH_ALPHA_MAX must be <= 0.34 (no wash)")

    juice = JUICE.read_text(encoding="utf-8") if JUICE.is_file() else ""
    for needle in (
        "_poll_wall_splat",
        "_trigger_wall_splat_flash",
        "_any_wall_splat",
        "WALL_FLASH_ALPHA",
        "WALL_FLASH_ALPHA_MAX",
        "WALL_FG",
        "near_wall_edge",
        "is_on_wall",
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
        "wall_plate",
        "wall_label",
        "_tick_wall_cue",
        "_show_wall_cue",
        "_hide_wall_cue",
        "_fighter_wall_splat",
        '"WALL"',
        "apply_wall_plate",
        "apply_wall_label",
        "near_wall_edge",
    ):
        if needle not in hud:
            errors.append(f"match_hud.gd missing {needle}")

    scene = HUD_SCENE.read_text(encoding="utf-8") if HUD_SCENE.is_file() else ""
    for needle in ('name="WallPlate"', 'name="WallLabel"', "WALL"):
        if needle not in scene:
            errors.append(f"match_hud.tscn missing {needle}")

    blob = "\n".join([style, juice, hud]).lower()
    for ban in BANNED:
        if ban in blob:
            errors.append(f"banned IP string {ban!r}")

    if errors:
        print("check_wall_bounce_splat: FAIL")
        for e in errors:
            print(f" - {e}")
        return 1
    print("check_wall_bounce_splat: OK (soft WALL splat ≤0.34)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
