#!/usr/bin/env python3
"""Smoke: throw/grab telegraph — deepened soft α ≤ ~0.34, HudStyle floors."""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GODOT = ROOT / "godot"
STYLE = GODOT / "ui/hud/hud_style.gd"
HUD = GODOT / "ui/hud/match_hud.gd"
HUD_SCENE = GODOT / "ui/hud/match_hud.tscn"
JUICE = GODOT / "vfx/combat_juice.gd"

BANNED = ("kazuya", "heihachi", "mishima", "electric wind", "tekken")


def main() -> int:
    errors: list[str] = []
    for path in (STYLE, HUD, HUD_SCENE, JUICE):
        if not path.is_file():
            errors.append(f"missing {path.relative_to(ROOT)}")

    style = STYLE.read_text(encoding="utf-8") if STYLE.is_file() else ""
    for needle in (
        "THROW_LABEL_SIZE",
        "THROW_LABEL_OUTLINE",
        "THROW_FG",
        "THROW_PLATE",
        "THROW_PLATE_MIN",
        "THROW_FLASH_ALPHA",
        "THROW_FLASH_ALPHA_MAX",
        "THROW_FLASH_HOLD",
        "THROW_FLASH_DECAY",
        "func apply_throw_plate",
        "func apply_throw_label",
        # Prefer shared floors stay present when UI + visual both touch hud_style.
        "SELECT_SIDE_NAME_SIZE",
        "SELECT_NAME_PLATE",
        "SELECT_CELL_MIN",
        "MOVE_LIST_PLATE_MIN",
        "WALL_FLASH_ALPHA",
        "WALL_PLATE_MIN",
    ):
        if needle not in style:
            errors.append(f"hud_style.gd missing {needle}")

    floors = {
        "THROW_FLASH_ALPHA": (0.3, 0.34),
        "THROW_FLASH_ALPHA_MAX": (0.3, 0.34),
        "THROW_FLASH_HOLD": (0.16, 0.28),
        "THROW_FLASH_DECAY": (0.12, 0.25),
        "THROW_LABEL_SIZE": (28, 34),
        "THROW_LABEL_OUTLINE": (7, 9),
    }
    for key, (lo, hi) in floors.items():
        m = re.search(rf"{key}\s*:=\s*([0-9.]+)", style)
        if m is None:
            errors.append(f"{key} missing numeric floor")
            continue
        val = float(m.group(1))
        if val < lo or val > hi + 1e-6:
            errors.append(f"{key}={val} outside deepened phone band [{lo}, {hi}]")

    for key in ("THROW_FLASH_ALPHA", "THROW_FLASH_ALPHA_MAX"):
        m = re.search(rf"{key}\s*:=\s*([0-9.]+)", style)
        if m is None or float(m.group(1)) > 0.34 + 1e-6:
            errors.append(f"{key} must be <= 0.34 (no wash)")

    m = re.search(
        r"THROW_PLATE_MIN\s*:=\s*Vector2\(([0-9.]+),\s*([0-9.]+)\)",
        style,
    )
    if m is None or float(m.group(1)) < 200.0 or float(m.group(2)) < 44.0:
        errors.append("THROW_PLATE_MIN must be at least 200x44")
    alpha = re.search(
        r"THROW_PLATE\s*:=\s*Color\(\s*[0-9.]+,\s*[0-9.]+,\s*[0-9.]+,\s*([0-9.]+)\s*\)",
        style,
    )
    if alpha is None or float(alpha.group(1)) < 0.84:
        errors.append("THROW_PLATE alpha must be >= 0.84")

    # SELECT_* deepen floors from #96 must remain after this HudStyle touch.
    m = re.search(r"SELECT_SIDE_NAME_SIZE\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 32:
        errors.append("SELECT_SIDE_NAME_SIZE must be >= 32 (#96)")
    m = re.search(r"SELECT_BIO_SIZE\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 20:
        errors.append("SELECT_BIO_SIZE must be >= 20 (#96)")
    m = re.search(r"SELECT_CELL_MIN\s*:=\s*Vector2\(([0-9.]+),\s*([0-9.]+)\)", style)
    if m is None or float(m.group(1)) < 148.0 or float(m.group(2)) < 176.0:
        errors.append("SELECT_CELL_MIN must be at least 148x176 (#96)")
    sel_alpha = re.search(
        r"SELECT_NAME_PLATE\s*:=\s*Color\(\s*[0-9.]+,\s*[0-9.]+,\s*[0-9.]+,\s*([0-9.]+)\s*\)",
        style,
    )
    if sel_alpha is None or float(sel_alpha.group(1)) < 0.86:
        errors.append("SELECT_NAME_PLATE alpha must be >= 0.86 (#96)")

    hud = HUD.read_text(encoding="utf-8") if HUD.is_file() else ""
    for needle in (
        "throw_plate",
        "throw_label",
        "_tick_throw_cue",
        "_show_throw_cue",
        "_hide_throw_cue",
        "_fighter_throwing_startup",
        '"THROW"',
        "apply_throw_plate",
        "apply_throw_label",
        "FighterState.THROW",
        "is_throw",
    ):
        if needle not in hud:
            errors.append(f"match_hud.gd missing {needle}")

    scene = HUD_SCENE.read_text(encoding="utf-8") if HUD_SCENE.is_file() else ""
    for needle in ('name="ThrowPlate"', 'name="ThrowLabel"', "THROW"):
        if needle not in scene:
            errors.append(f"match_hud.tscn missing {needle}")

    juice = JUICE.read_text(encoding="utf-8") if JUICE.is_file() else ""
    for needle in (
        "_poll_throw_telegraph",
        "_trigger_throw_telegraph_flash",
        "_any_throw_startup",
        "THROW_FLASH_ALPHA",
        "THROW_FLASH_ALPHA_MAX",
        "THROW_FLASH_HOLD",
        "THROW_FG",
        "FighterState.THROW",
    ):
        if needle not in juice:
            errors.append(f"combat_juice.gd missing {needle}")
    if "emission_enabled = true" in juice:
        errors.append("combat_juice.gd must not enable emission glow")
    if re.search(r"lerpf\(0\.30,\s*0\.34", juice) is None:
        errors.append("combat_juice.gd must keep soft hit flash lerpf(0.30, 0.34, …)")

    blob = "\n".join([style, hud, juice]).lower().replace(
        "re-tekken", ""
    ).replace("retekken", "")
    for ban in BANNED:
        if ban in blob:
            errors.append(f"banned IP string {ban!r}")

    if errors:
        print("check_throw_grab_telegraph: FAIL")
        for e in errors:
            print(f" - {e}")
        return 1
    print(
        "check_throw_grab_telegraph: OK "
        "(deepened soft THROW telegraph ≤0.34; SELECT + WALL + MOVE_LIST coexist)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
