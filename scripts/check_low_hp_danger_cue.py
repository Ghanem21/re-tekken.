#!/usr/bin/env python3
"""Smoke: low-HP / danger edge cue — deepened soft α ≤ ~0.34, HudStyle floors."""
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
        "DANGER_LABEL_SIZE",
        "DANGER_LABEL_OUTLINE",
        "DANGER_FG",
        "DANGER_PLATE",
        "DANGER_PLATE_MIN",
        "DANGER_FILL",
        "DANGER_FLASH_ALPHA",
        "DANGER_FLASH_ALPHA_MAX",
        "DANGER_FLASH_HOLD",
        "DANGER_FLASH_DECAY",
        "DANGER_HP_RATIO",
        "func apply_danger_plate",
        "func apply_danger_label",
        "func is_danger_hp",
        # Prefer shared floors stay present when UI + visual both touch hud_style.
        "STAGE_TILE_MIN_HEIGHT",
        "STAGE_TILE_PLATE",
        "STAGE_TITLE_SIZE",
        "SELECT_SIDE_NAME_SIZE",
        "SELECT_NAME_PLATE",
        "THROW_FLASH_ALPHA",
        "THROW_PLATE_MIN",
        "MOVE_LIST_PLATE_MIN",
        "WALL_FLASH_ALPHA",
        "WALL_PLATE_MIN",
    ):
        if needle not in style:
            errors.append(f"hud_style.gd missing {needle}")

    floors = {
        "DANGER_FLASH_ALPHA": (0.3, 0.34),
        "DANGER_FLASH_ALPHA_MAX": (0.3, 0.34),
        "DANGER_FLASH_HOLD": (0.16, 0.28),
        "DANGER_FLASH_DECAY": (0.12, 0.25),
        "DANGER_HP_RATIO": (0.12, 0.35),
        "DANGER_LABEL_SIZE": (28, 34),
        "DANGER_LABEL_OUTLINE": (7, 9),
    }
    for key, (lo, hi) in floors.items():
        m = re.search(rf"{key}\s*:=\s*([0-9.]+)", style)
        if m is None:
            errors.append(f"{key} missing numeric floor")
            continue
        val = float(m.group(1))
        if val < lo or val > hi + 1e-6:
            errors.append(f"{key}={val} outside deepened phone band [{lo}, {hi}]")

    for key in ("DANGER_FLASH_ALPHA", "DANGER_FLASH_ALPHA_MAX"):
        m = re.search(rf"{key}\s*:=\s*([0-9.]+)", style)
        if m is None or float(m.group(1)) > 0.34 + 1e-6:
            errors.append(f"{key} must be <= 0.34 (no wash)")

    m = re.search(
        r"DANGER_PLATE_MIN\s*:=\s*Vector2\(([0-9.]+),\s*([0-9.]+)\)",
        style,
    )
    if m is None or float(m.group(1)) < 200.0 or float(m.group(2)) < 44.0:
        errors.append("DANGER_PLATE_MIN must be at least 200x44")
    alpha = re.search(
        r"DANGER_PLATE\s*:=\s*Color\(\s*[0-9.]+,\s*[0-9.]+,\s*[0-9.]+,\s*([0-9.]+)\s*\)",
        style,
    )
    if alpha is None or float(alpha.group(1)) < 0.84:
        errors.append("DANGER_PLATE alpha must be >= 0.84")

    # STAGE_TILE_* (#98) + SELECT_* (#96) + THROW (#97) deepen floors must remain.
    m = re.search(r"STAGE_TILE_MIN_HEIGHT\s*:=\s*([0-9.]+)", style)
    if m is None or float(m.group(1)) < 144.0:
        errors.append("STAGE_TILE_MIN_HEIGHT must be >= 144 (#98)")
    stage_alpha = re.search(
        r"STAGE_TILE_PLATE\s*:=\s*Color\(\s*[0-9.]+,\s*[0-9.]+,\s*[0-9.]+,\s*([0-9.]+)\s*\)",
        style,
    )
    if stage_alpha is None or float(stage_alpha.group(1)) < 0.86:
        errors.append("STAGE_TILE_PLATE alpha must be >= 0.86 (#98)")
    m = re.search(r"STAGE_TITLE_SIZE\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 24:
        errors.append("STAGE_TITLE_SIZE must be >= 24 (#98)")
    m = re.search(r"SELECT_SIDE_NAME_SIZE\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 32:
        errors.append("SELECT_SIDE_NAME_SIZE must be >= 32 (#96)")
    m = re.search(r"THROW_FLASH_ALPHA\s*:=\s*([0-9.]+)", style)
    if m is None or float(m.group(1)) < 0.3:
        errors.append("THROW_FLASH_ALPHA must be >= 0.3 (#97 deepen)")
    m = re.search(
        r"THROW_PLATE_MIN\s*:=\s*Vector2\(([0-9.]+),\s*([0-9.]+)\)",
        style,
    )
    if m is None or float(m.group(1)) < 200.0 or float(m.group(2)) < 44.0:
        errors.append("THROW_PLATE_MIN must be at least 200x44 (#97)")

    juice = JUICE.read_text(encoding="utf-8") if JUICE.is_file() else ""
    for needle in (
        "_poll_danger_hp",
        "_trigger_danger_flash",
        "_any_danger_hp",
        "DANGER_FLASH_ALPHA",
        "DANGER_FLASH_ALPHA_MAX",
        "DANGER_FG",
        "is_danger_hp",
        "lerpf(0.32, 0.34",
    ):
        if needle not in juice:
            errors.append(f"combat_juice.gd missing {needle}")
    if re.search(r"lerpf\(0\.32,\s*0\.34", juice) is None:
        errors.append("combat_juice.gd must keep soft hit flash lerpf(0.32, 0.34, …)")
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

    blob = "\n".join([style, juice, hud]).lower().replace(
        "re-tekken", ""
    ).replace("retekken", "")
    for ban in BANNED:
        if ban in blob:
            errors.append(f"banned IP string {ban!r}")

    if errors:
        print("check_low_hp_danger_cue: FAIL")
        for e in errors:
            print(f" - {e}")
        return 1
    print(
        "check_low_hp_danger_cue: OK "
        "(deepened soft DANGER ≤0.34; STAGE_TILE + SELECT + THROW + WALL coexist)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
