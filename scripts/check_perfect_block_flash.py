#!/usr/bin/env python3
"""Smoke: perfect-block / just-guard flash — deepened soft α ≤ ~0.34, HudStyle floors."""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GODOT = ROOT / "godot"
STYLE = GODOT / "ui/hud/hud_style.gd"
JUICE = GODOT / "vfx/combat_juice.gd"
HUD = GODOT / "ui/hud/match_hud.gd"
DIRECTOR = GODOT / "combat/match_director.gd"
FIGHTER = GODOT / "characters/_shared/fighter_controller.gd"

BANNED = ("kazuya", "heihachi", "mishima", "electric wind", "tekken")


def main() -> int:
    errors: list[str] = []
    for path in (STYLE, JUICE, HUD, DIRECTOR, FIGHTER):
        if not path.is_file():
            errors.append(f"missing {path.relative_to(ROOT)}")

    style = STYLE.read_text(encoding="utf-8") if STYLE.is_file() else ""
    for needle in (
        "PERFECT_LABEL_SIZE",
        "PERFECT_LABEL_OUTLINE",
        "PERFECT_FG",
        "PERFECT_PLATE",
        "PERFECT_PLATE_MIN",
        "PERFECT_FLASH_ALPHA",
        "PERFECT_FLASH_ALPHA_MAX",
        "PERFECT_FLASH_HOLD",
        "PERFECT_FLASH_DECAY",
        "PERFECT_BLOCK_FRAMES",
        "func apply_perfect_plate",
        "func apply_perfect_label",
        # Prefer shared HudStyle floors stay present when both touch hud_style.
        "THROW_BREAK_FLASH_ALPHA",
        "THROW_BREAK_PLATE_MIN",
        "KD_FLASH_ALPHA",
        "JUMP_FLASH_ALPHA",
        "BLOCK_FLASH_ALPHA",
        "MODE_HINT_PLATE",
        "MODE_HINT_PULSE",
        "func pulse_mode_hint",
    ):
        if needle not in style:
            errors.append(f"hud_style.gd missing {needle}")

    floors = {
        "PERFECT_FLASH_ALPHA": (0.3, 0.34),
        "PERFECT_FLASH_ALPHA_MAX": (0.3, 0.34),
        "PERFECT_FLASH_HOLD": (0.16, 0.28),
        "PERFECT_FLASH_DECAY": (0.12, 0.25),
        "PERFECT_BLOCK_FRAMES": (4, 10),
        "PERFECT_LABEL_SIZE": (28, 34),
        "PERFECT_LABEL_OUTLINE": (7, 9),
    }
    for key, (lo, hi) in floors.items():
        m = re.search(rf"{key}\s*:=\s*([0-9.]+)", style)
        if m is None:
            errors.append(f"{key} missing numeric floor")
            continue
        val = float(m.group(1))
        if val < lo or val > hi + 1e-6:
            errors.append(f"{key}={val} outside deepened phone band [{lo}, {hi}]")

    for key in ("PERFECT_FLASH_ALPHA", "PERFECT_FLASH_ALPHA_MAX"):
        m = re.search(rf"{key}\s*:=\s*([0-9.]+)", style)
        if m is None or float(m.group(1)) > 0.34 + 1e-6:
            errors.append(f"{key} must be <= 0.34 (no wash)")

    m = re.search(
        r"PERFECT_PLATE_MIN\s*:=\s*Vector2\(([0-9.]+),\s*([0-9.]+)\)",
        style,
    )
    if m is None or float(m.group(1)) < 200.0 or float(m.group(2)) < 44.0:
        errors.append("PERFECT_PLATE_MIN must be at least 200x44")

    juice = JUICE.read_text(encoding="utf-8") if JUICE.is_file() else ""
    for needle in (
        "is_perfect",
        "PERFECT_FLASH_ALPHA",
        "PERFECT_FLASH_ALPHA_MAX",
        "PERFECT_FLASH_HOLD",
        "PERFECT_FLASH_DECAY",
        "PERFECT_FG",
        "_trigger_flash",
        "lerpf(0.32, 0.34",
    ):
        if needle not in juice:
            errors.append(f"combat_juice.gd missing {needle}")
    if re.search(r"lerpf\(0\.32,\s*0\.34", juice) is None:
        errors.append("combat_juice.gd must keep soft hit flash lerpf(0.32, 0.34, …)")
    if "emission_enabled = true" in juice:
        errors.append("combat_juice.gd must not enable emission glow")
    if "blocked and is_perfect" not in juice:
        errors.append("combat_juice.gd must branch soft PERFECT flash on blocked+is_perfect")

    hud = HUD.read_text(encoding="utf-8") if HUD.is_file() else ""
    for needle in (
        "is_perfect",
        '"PERFECT"',
        "apply_perfect_label",
        "apply_perfect_plate",
        "_stun_cue_perfect",
    ):
        if needle not in hud:
            errors.append(f"match_hud.gd missing {needle}")

    director = DIRECTOR.read_text(encoding="utf-8") if DIRECTOR.is_file() else ""
    for needle in (
        "is_perfect",
        'result.get("perfect"',
        "hit_connected.emit",
    ):
        if needle not in director:
            errors.append(f"match_director.gd missing {needle}")

    fighter = FIGHTER.read_text(encoding="utf-8") if FIGHTER.is_file() else ""
    for needle in (
        "PERFECT_BLOCK_FRAMES",
        "block_age_frames",
        'result["perfect"]',
        "presentation-only",
    ):
        if needle not in fighter:
            errors.append(f"fighter_controller.gd missing {needle}")

    blob = "\n".join([style, juice, hud, director, fighter]).lower().replace(
        "re-tekken", ""
    ).replace("retekken", "")
    for ban in BANNED:
        if ban in blob:
            errors.append(f"banned IP string {ban!r}")

    if errors:
        print("check_perfect_block_flash: FAIL")
        for e in errors:
            print(f" - {e}")
        return 1
    print(
        "check_perfect_block_flash: OK "
        "(deepened soft PERFECT just-guard ≤0.34; THROW_BREAK + MODE_HINT + KD + JUMP floors coexist)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
