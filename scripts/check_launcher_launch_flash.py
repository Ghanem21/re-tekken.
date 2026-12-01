#!/usr/bin/env python3
"""Smoke: launcher / launch flash — soft α ≤ ~0.34, HudStyle floors, no wash."""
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

BANNED = ("kazuya", "heihachi", "mishima", "electric wind")


def main() -> int:
    errors: list[str] = []
    for path in (STYLE, JUICE, HUD, DIRECTOR):
        if not path.is_file():
            errors.append(f"missing {path.relative_to(ROOT)}")

    style = STYLE.read_text(encoding="utf-8") if STYLE.is_file() else ""
    for needle in (
        "LAUNCH_LABEL_SIZE",
        "LAUNCH_LABEL_OUTLINE",
        "LAUNCH_FG",
        "LAUNCH_PLATE",
        "LAUNCH_FLASH_ALPHA",
        "LAUNCH_FLASH_ALPHA_MAX",
        "func apply_launch_plate",
        "func apply_launch_label",
    ):
        if needle not in style:
            errors.append(f"hud_style.gd missing {needle}")

    floors = {
        "LAUNCH_FLASH_ALPHA": (0.18, 0.34),
        "LAUNCH_FLASH_ALPHA_MAX": (0.2, 0.34),
        "LAUNCH_LABEL_SIZE": (24, 34),
        "LAUNCH_LABEL_OUTLINE": (5, 9),
    }
    for key, (lo, hi) in floors.items():
        m = re.search(rf"{key}\s*:=\s*([0-9.]+)", style)
        if m is None:
            errors.append(f"{key} missing numeric floor")
            continue
        val = float(m.group(1))
        if val < lo or val > hi + 1e-6:
            errors.append(f"{key}={val} outside soft phone band [{lo}, {hi}]")

    m = re.search(r"LAUNCH_FLASH_ALPHA_MAX\s*:=\s*([0-9.]+)", style)
    if m is None or float(m.group(1)) > 0.34 + 1e-6:
        errors.append("LAUNCH_FLASH_ALPHA_MAX must be <= 0.34 (no wash)")
    m = re.search(r"LAUNCH_FLASH_ALPHA\s*:=\s*([0-9.]+)", style)
    if m is None or float(m.group(1)) > 0.34 + 1e-6:
        errors.append("LAUNCH_FLASH_ALPHA must be <= 0.34 (no wash)")

    juice = JUICE.read_text(encoding="utf-8") if JUICE.is_file() else ""
    for needle in (
        "is_launcher",
        "LAUNCH_FLASH_ALPHA",
        "LAUNCH_FLASH_ALPHA_MAX",
        "LAUNCH_FG",
        "_trigger_flash",
        "lerpf(0.2, 0.34",
    ):
        if needle not in juice:
            errors.append(f"combat_juice.gd missing {needle}")
    if re.search(r"lerpf\(0\.2,\s*0\.34", juice) is None:
        errors.append("combat_juice.gd must keep soft hit flash lerpf(0.2, 0.34, …)")
    if "emission_enabled = true" in juice:
        errors.append("combat_juice.gd must not enable emission glow")
    if "elif is_launcher:" not in juice:
        errors.append("combat_juice.gd must branch soft violet flash on is_launcher")

    hud = HUD.read_text(encoding="utf-8") if HUD.is_file() else ""
    for needle in (
        "is_launcher",
        '"LAUNCH"',
        "apply_launch_label",
        "apply_launch_plate",
        "_stun_cue_launcher",
    ):
        if needle not in hud:
            errors.append(f"match_hud.gd missing {needle}")

    director = DIRECTOR.read_text(encoding="utf-8") if DIRECTOR.is_file() else ""
    for needle in (
        "is_launcher",
        "launch_force",
        "hit_connected.emit",
    ):
        if needle not in director:
            errors.append(f"match_director.gd missing {needle}")

    blob = "\n".join([style, juice, hud, director]).lower()
    for ban in BANNED:
        if ban in blob:
            errors.append(f"banned IP string {ban!r}")

    if errors:
        print("check_launcher_launch_flash: FAIL")
        for e in errors:
            print(f" - {e}")
        return 1
    print("check_launcher_launch_flash: OK (soft LAUNCH flash ≤0.34)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
