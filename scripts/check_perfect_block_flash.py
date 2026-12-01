#!/usr/bin/env python3
"""Smoke: perfect-block / just-guard flash — soft α ≤ ~0.34, HudStyle floors, no wash."""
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

BANNED = ("kazuya", "heihachi", "mishima", "electric wind")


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
        "PERFECT_FLASH_ALPHA",
        "PERFECT_FLASH_ALPHA_MAX",
        "PERFECT_BLOCK_FRAMES",
        "func apply_perfect_plate",
        "func apply_perfect_label",
    ):
        if needle not in style:
            errors.append(f"hud_style.gd missing {needle}")

    floors = {
        "PERFECT_FLASH_ALPHA": (0.18, 0.34),
        "PERFECT_FLASH_ALPHA_MAX": (0.2, 0.34),
        "PERFECT_BLOCK_FRAMES": (4, 10),
        "PERFECT_LABEL_SIZE": (24, 34),
        "PERFECT_LABEL_OUTLINE": (5, 9),
    }
    for key, (lo, hi) in floors.items():
        m = re.search(rf"{key}\s*:=\s*([0-9.]+)", style)
        if m is None:
            errors.append(f"{key} missing numeric floor")
            continue
        val = float(m.group(1))
        if val < lo or val > hi + 1e-6:
            errors.append(f"{key}={val} outside soft phone band [{lo}, {hi}]")

    m = re.search(r"PERFECT_FLASH_ALPHA_MAX\s*:=\s*([0-9.]+)", style)
    if m is None or float(m.group(1)) > 0.34 + 1e-6:
        errors.append("PERFECT_FLASH_ALPHA_MAX must be <= 0.34 (no wash)")
    m = re.search(r"PERFECT_FLASH_ALPHA\s*:=\s*([0-9.]+)", style)
    if m is None or float(m.group(1)) > 0.34 + 1e-6:
        errors.append("PERFECT_FLASH_ALPHA must be <= 0.34 (no wash)")

    juice = JUICE.read_text(encoding="utf-8") if JUICE.is_file() else ""
    for needle in (
        "is_perfect",
        "PERFECT_FLASH_ALPHA",
        "PERFECT_FLASH_ALPHA_MAX",
        "PERFECT_FG",
        "_trigger_flash",
        "lerpf(0.2, 0.34",
    ):
        if needle not in juice:
            errors.append(f"combat_juice.gd missing {needle}")
    if re.search(r"lerpf\(0\.2,\s*0\.34", juice) is None:
        errors.append("combat_juice.gd must keep soft hit flash lerpf(0.2, 0.34, …)")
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

    blob = "\n".join([style, juice, hud, director, fighter]).lower()
    for ban in BANNED:
        if ban in blob:
            errors.append(f"banned IP string {ban!r}")

    if errors:
        print("check_perfect_block_flash: FAIL")
        for e in errors:
            print(f" - {e}")
        return 1
    print("check_perfect_block_flash: OK (soft PERFECT just-guard ≤0.34)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
