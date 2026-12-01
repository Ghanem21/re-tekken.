#!/usr/bin/env python3
"""Smoke: low-HP / danger edge cue — soft α ≤ ~0.34, HudStyle floors, no wash."""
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
        "DANGER_LABEL_SIZE",
        "DANGER_LABEL_OUTLINE",
        "DANGER_FG",
        "DANGER_PLATE",
        "DANGER_FILL",
        "DANGER_FLASH_ALPHA",
        "DANGER_FLASH_ALPHA_MAX",
        "DANGER_FLASH_HOLD",
        "DANGER_FLASH_DECAY",
        "DANGER_HP_RATIO",
        "func apply_danger_plate",
        "func apply_danger_label",
        "func is_danger_hp",
    ):
        if needle not in style:
            errors.append(f"hud_style.gd missing {needle}")

    floors = {
        "DANGER_FLASH_ALPHA": (0.18, 0.34),
        "DANGER_FLASH_ALPHA_MAX": (0.2, 0.34),
        "DANGER_FLASH_HOLD": (0.1, 0.28),
        "DANGER_FLASH_DECAY": (0.1, 0.25),
        "DANGER_HP_RATIO": (0.12, 0.35),
        "DANGER_LABEL_SIZE": (24, 34),
        "DANGER_LABEL_OUTLINE": (5, 9),
    }
    for key, (lo, hi) in floors.items():
        m = re.search(rf"{key}\s*:=\s*([0-9.]+)", style)
        if m is None:
            errors.append(f"{key} missing numeric floor")
            continue
        val = float(m.group(1))
        if val < lo or val > hi + 1e-6:
            errors.append(f"{key}={val} outside soft phone band [{lo}, {hi}]")

    m = re.search(r"DANGER_FLASH_ALPHA_MAX\s*:=\s*([0-9.]+)", style)
    if m is None or float(m.group(1)) > 0.34 + 1e-6:
        errors.append("DANGER_FLASH_ALPHA_MAX must be <= 0.34 (no wash)")
    m = re.search(r"DANGER_FLASH_ALPHA\s*:=\s*([0-9.]+)", style)
    if m is None or float(m.group(1)) > 0.34 + 1e-6:
        errors.append("DANGER_FLASH_ALPHA must be <= 0.34 (no wash)")

    juice = JUICE.read_text(encoding="utf-8") if JUICE.is_file() else ""
    for needle in (
        "_poll_danger_hp",
        "_trigger_danger_flash",
        "_any_danger_hp",
        "DANGER_FLASH_ALPHA",
        "DANGER_FLASH_ALPHA_MAX",
        "DANGER_FG",
        "is_danger_hp",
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
        "danger_plate",
        "danger_label",
        "_tick_danger_cue",
        "_show_danger_cue",
        "_hide_danger_cue",
        "_fighter_danger_hp",
        "_refresh_health_bar_danger",
        '"DANGER"',
        "apply_danger_plate",
        "apply_danger_label",
        "is_danger_hp",
        "DANGER_FILL",
    ):
        if needle not in hud:
            errors.append(f"match_hud.gd missing {needle}")

    scene = HUD_SCENE.read_text(encoding="utf-8") if HUD_SCENE.is_file() else ""
    for needle in ('name="DangerPlate"', 'name="DangerLabel"', "DANGER"):
        if needle not in scene:
            errors.append(f"match_hud.tscn missing {needle}")

    blob = "\n".join([style, juice, hud]).lower()
    for ban in BANNED:
        if ban in blob:
            errors.append(f"banned IP string {ban!r}")

    if errors:
        print("check_low_hp_danger_cue: FAIL")
        for e in errors:
            print(f" - {e}")
        return 1
    print("check_low_hp_danger_cue: OK (soft DANGER low-HP ≤0.34)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
