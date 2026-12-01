#!/usr/bin/env python3
"""Smoke: counter-hit flash — deepened soft α ≤ ~0.34, HudStyle floors."""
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

BANNED = ("kazuya", "heihachi", "mishima", "electric wind", "tekken")


def main() -> int:
    errors: list[str] = []
    for path in (STYLE, JUICE, HUD, DIRECTOR):
        if not path.is_file():
            errors.append(f"missing {path.relative_to(ROOT)}")

    style = STYLE.read_text(encoding="utf-8") if STYLE.is_file() else ""
    for needle in (
        "COUNTER_LABEL_SIZE",
        "COUNTER_LABEL_OUTLINE",
        "COUNTER_FG",
        "COUNTER_PLATE",
        "COUNTER_PLATE_MIN",
        "COUNTER_FLASH_ALPHA",
        "COUNTER_FLASH_ALPHA_MAX",
        "COUNTER_FLASH_HOLD",
        "COUNTER_FLASH_DECAY",
        "func apply_counter_plate",
        "func apply_counter_label",
        # Prefer shared floors stay present when both touch hud_style.
        "LAUNCH_FLASH_ALPHA",
        "COMBO_COUNT_FLASH_ALPHA",
        "SETUP_CTA_MIN",
        "MODE_TILE_MIN",
        "LOAD_TIP_SIZE",
        "LOAD_TIP_PLATE_MIN",
    ):
        if needle not in style:
            errors.append(f"hud_style.gd missing {needle}")

    floors = {
        "COUNTER_FLASH_ALPHA": (0.3, 0.34),
        "COUNTER_FLASH_ALPHA_MAX": (0.3, 0.34),
        "COUNTER_FLASH_HOLD": (0.16, 0.28),
        "COUNTER_FLASH_DECAY": (0.12, 0.25),
        "COUNTER_LABEL_SIZE": (28, 34),
        "COUNTER_LABEL_OUTLINE": (7, 9),
    }
    for key, (lo, hi) in floors.items():
        m = re.search(rf"{key}\s*:=\s*([0-9.]+)", style)
        if m is None:
            errors.append(f"{key} missing numeric floor")
            continue
        val = float(m.group(1))
        if val < lo or val > hi + 1e-6:
            errors.append(f"{key}={val} outside deepened phone band [{lo}, {hi}]")

    for key in ("COUNTER_FLASH_ALPHA", "COUNTER_FLASH_ALPHA_MAX"):
        m = re.search(rf"{key}\s*:=\s*([0-9.]+)", style)
        if m is None or float(m.group(1)) > 0.34 + 1e-6:
            errors.append(f"{key} must be <= 0.34 (no wash)")

    m = re.search(
        r"COUNTER_PLATE_MIN\s*:=\s*Vector2\(([0-9.]+),\s*([0-9.]+)\)",
        style,
    )
    if m is None or float(m.group(1)) < 200.0 or float(m.group(2)) < 44.0:
        errors.append("COUNTER_PLATE_MIN must be at least 200x44")
    alpha = re.search(
        r"COUNTER_PLATE\s*:=\s*Color\(\s*[0-9.]+,\s*[0-9.]+,\s*[0-9.]+,\s*([0-9.]+)\s*\)",
        style,
    )
    if alpha is None or float(alpha.group(1)) < 0.84:
        errors.append("COUNTER_PLATE alpha must be >= 0.84")

    juice = JUICE.read_text(encoding="utf-8") if JUICE.is_file() else ""
    for needle in (
        "is_counter",
        "COUNTER_FLASH_ALPHA",
        "COUNTER_FLASH_ALPHA_MAX",
        "COUNTER_FLASH_HOLD",
        "COUNTER_FLASH_DECAY",
        "COUNTER_FG",
        "_trigger_flash",
        "lerpf(0.32, 0.34",
    ):
        if needle not in juice:
            errors.append(f"combat_juice.gd missing {needle}")
    if re.search(r"lerpf\(0\.32,\s*0\.34", juice) is None:
        errors.append("combat_juice.gd must keep soft hit flash lerpf(0.32, 0.34, …)")
    if "emission_enabled = true" in juice:
        errors.append("combat_juice.gd must not enable emission glow")
    if "elif is_counter:" not in juice:
        errors.append("combat_juice.gd must branch soft lime flash on is_counter")
    if "COUNTER_FLASH_HOLD" not in juice:
        errors.append("combat_juice.gd must use COUNTER_FLASH_HOLD")

    hud = HUD.read_text(encoding="utf-8") if HUD.is_file() else ""
    for needle in (
        "is_counter",
        '"COUNTER"',
        "apply_counter_label",
        "apply_counter_plate",
        "_stun_cue_counter",
    ):
        if needle not in hud:
            errors.append(f"match_hud.gd missing {needle}")

    director = DIRECTOR.read_text(encoding="utf-8") if DIRECTOR.is_file() else ""
    for needle in (
        "is_counter",
        "was_offensive",
        "FighterState.ATTACK",
        "FighterState.SPECIAL",
        "FighterState.THROW",
        "hit_connected.emit",
    ):
        if needle not in director:
            errors.append(f"match_director.gd missing {needle}")

    blob = "\n".join([style, juice, hud, director]).lower().replace(
        "re-tekken", ""
    ).replace("retekken", "")
    for ban in BANNED:
        if ban in blob:
            errors.append(f"banned IP string {ban!r}")

    if errors:
        print("check_counter_hit_flash: FAIL")
        for e in errors:
            print(f" - {e}")
        return 1
    print(
        "check_counter_hit_flash: OK "
        "(deepened soft COUNTER flash ≤0.34; LAUNCH + COMBO + SETUP floors coexist)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
