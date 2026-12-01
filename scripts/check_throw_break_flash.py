#!/usr/bin/env python3
"""Smoke: throw-break / throw-tech flash — deepened soft α ≤ ~0.34, HudStyle floors."""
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
        "THROW_BREAK_LABEL_SIZE",
        "THROW_BREAK_LABEL_OUTLINE",
        "THROW_BREAK_FG",
        "THROW_BREAK_PLATE",
        "THROW_BREAK_PLATE_MIN",
        "THROW_BREAK_FLASH_ALPHA",
        "THROW_BREAK_FLASH_ALPHA_MAX",
        "THROW_BREAK_FLASH_HOLD",
        "THROW_BREAK_FLASH_DECAY",
        "func apply_throw_break_plate",
        "func apply_throw_break_label",
        # Prefer shared HudStyle floors stay present when both touch hud_style.
        "THROW_FLASH_ALPHA",
        "func apply_throw_plate",
        "KD_FLASH_ALPHA",
        "JUMP_FLASH_ALPHA",
        "RESULTS_CTA_PLATE",
        "CONTINUE_CAPTION",
    ):
        if needle not in style:
            errors.append(f"hud_style.gd missing {needle}")

    floors = {
        "THROW_BREAK_FLASH_ALPHA": (0.3, 0.34),
        "THROW_BREAK_FLASH_ALPHA_MAX": (0.3, 0.34),
        "THROW_BREAK_FLASH_HOLD": (0.16, 0.28),
        "THROW_BREAK_FLASH_DECAY": (0.12, 0.25),
        "THROW_BREAK_LABEL_SIZE": (28, 34),
        "THROW_BREAK_LABEL_OUTLINE": (7, 9),
    }
    for key, (lo, hi) in floors.items():
        m = re.search(rf"{key}\s*:=\s*([0-9.]+)", style)
        if m is None:
            errors.append(f"{key} missing numeric floor")
            continue
        val = float(m.group(1))
        if val < lo or val > hi + 1e-6:
            errors.append(f"{key}={val} outside deepened phone band [{lo}, {hi}]")

    for key in ("THROW_BREAK_FLASH_ALPHA", "THROW_BREAK_FLASH_ALPHA_MAX"):
        m = re.search(rf"{key}\s*:=\s*([0-9.]+)", style)
        if m is None or float(m.group(1)) > 0.34 + 1e-6:
            errors.append(f"{key} must be <= 0.34 (no wash)")

    m = re.search(
        r"THROW_BREAK_PLATE_MIN\s*:=\s*Vector2\(([0-9.]+),\s*([0-9.]+)\)",
        style,
    )
    if m is None or float(m.group(1)) < 200.0 or float(m.group(2)) < 44.0:
        errors.append("THROW_BREAK_PLATE_MIN must be at least 200x44")

    juice = JUICE.read_text(encoding="utf-8") if JUICE.is_file() else ""
    for needle in (
        "_poll_throw_break",
        "_trigger_throw_break_flash",
        "_any_throw_break",
        "_fighter_throw_startup",
        "THROW_BREAK_FLASH_ALPHA",
        "THROW_BREAK_FLASH_ALPHA_MAX",
        "THROW_BREAK_FLASH_HOLD",
        "THROW_BREAK_FG",
        "lerpf(0.30, 0.34",
    ):
        if needle not in juice:
            errors.append(f"combat_juice.gd missing {needle}")
    if re.search(r"lerpf\(0\.30,\s*0\.34", juice) is None:
        errors.append("combat_juice.gd must keep soft hit flash lerpf(0.30, 0.34, …)")
    if "emission_enabled = true" in juice:
        errors.append("combat_juice.gd must not enable emission glow")

    hud = HUD.read_text(encoding="utf-8") if HUD.is_file() else ""
    for needle in (
        "break_plate",
        "break_label",
        "_tick_break_cue",
        "_show_break_cue",
        "_hide_break_cue",
        "_fighter_throw_break",
        '"BREAK"',
        "apply_throw_break_plate",
        "apply_throw_break_label",
        "throw_plate",
        "apply_throw_plate",
    ):
        if needle not in hud:
            errors.append(f"match_hud.gd missing {needle}")

    scene = HUD_SCENE.read_text(encoding="utf-8") if HUD_SCENE.is_file() else ""
    for needle in (
        'name="BreakPlate"',
        'name="BreakLabel"',
        "BREAK",
        'name="ThrowPlate"',
    ):
        if needle not in scene:
            errors.append(f"match_hud.tscn missing {needle}")

    blob = "\n".join([style, juice, hud]).lower().replace("re-tekken", "").replace("retekken", "")
    for ban in BANNED:
        if ban in blob:
            errors.append(f"banned IP string {ban!r}")

    if errors:
        print("check_throw_break_flash: FAIL")
        for e in errors:
            print(f" - {e}")
        return 1
    print(
        "check_throw_break_flash: OK "
        "(deepened soft BREAK throw-tech ≤0.34; THROW + KD + JUMP + RESULTS_CTA floors coexist)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
