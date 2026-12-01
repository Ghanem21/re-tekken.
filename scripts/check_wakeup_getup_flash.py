#!/usr/bin/env python3
"""Smoke: wakeup / getup WAKE cue — deepened soft α ≤ ~0.34, HudStyle floors."""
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
        "WAKE_LABEL_SIZE",
        "WAKE_LABEL_OUTLINE",
        "WAKE_FG",
        "WAKE_PLATE",
        "WAKE_PLATE_MIN",
        "WAKE_FLASH_ALPHA",
        "WAKE_FLASH_ALPHA_MAX",
        "WAKE_FLASH_HOLD",
        "WAKE_FLASH_DECAY",
        "func apply_wake_plate",
        "func apply_wake_label",
        # Prefer shared floors stay present when UI + visual both touch hud_style.
        "RESULT_NAME_SIZE",
        "RESULT_QUOTE_SIZE",
        "RESULT_NAME_PLATE",
        "RESULT_NAME_PLATE_MIN",
        "STAGE_TILE_MIN_HEIGHT",
        "STAGE_TILE_PLATE",
        "STAGE_TITLE_SIZE",
        "SELECT_SIDE_NAME_SIZE",
        "SELECT_NAME_PLATE",
        "DANGER_FLASH_ALPHA",
        "DANGER_PLATE_MIN",
        "THROW_FLASH_ALPHA",
        "THROW_PLATE_MIN",
        "COMBO_COUNT_SIZE",
        "COMBO_COUNT_OUTLINE",
        "COMBO_COUNT_FG",
        "COMBO_COUNT_PLATE",
        "COMBO_COUNT_SHOW_MIN",
        "func apply_combo_count_plate",
        "func apply_combo_count_label",
        "func format_combo_count",
    ):
        if needle not in style:
            errors.append(f"hud_style.gd missing {needle}")

    floors = {
        "WAKE_FLASH_ALPHA": (0.3, 0.34),
        "WAKE_FLASH_ALPHA_MAX": (0.3, 0.34),
        "WAKE_FLASH_HOLD": (0.16, 0.28),
        "WAKE_FLASH_DECAY": (0.12, 0.25),
        "WAKE_LABEL_SIZE": (28, 34),
        "WAKE_LABEL_OUTLINE": (7, 9),
    }
    for key, (lo, hi) in floors.items():
        m = re.search(rf"{key}\s*:=\s*([0-9.]+)", style)
        if m is None:
            errors.append(f"{key} missing numeric floor")
            continue
        val = float(m.group(1))
        if val < lo or val > hi + 1e-6:
            errors.append(f"{key}={val} outside deepened phone band [{lo}, {hi}]")

    for key in ("WAKE_FLASH_ALPHA", "WAKE_FLASH_ALPHA_MAX"):
        m = re.search(rf"{key}\s*:=\s*([0-9.]+)", style)
        if m is None or float(m.group(1)) > 0.34 + 1e-6:
            errors.append(f"{key} must be <= 0.34 (no wash)")

    m = re.search(
        r"WAKE_PLATE_MIN\s*:=\s*Vector2\(([0-9.]+),\s*([0-9.]+)\)",
        style,
    )
    if m is None or float(m.group(1)) < 200.0 or float(m.group(2)) < 44.0:
        errors.append("WAKE_PLATE_MIN must be at least 200x44")
    alpha = re.search(
        r"WAKE_PLATE\s*:=\s*Color\(\s*[0-9.]+,\s*[0-9.]+,\s*[0-9.]+,\s*([0-9.]+)\s*\)",
        style,
    )
    if alpha is None or float(alpha.group(1)) < 0.84:
        errors.append("WAKE_PLATE alpha must be >= 0.84")

    # RESULT_* (#100) + STAGE_TILE (#98) + DANGER (#99) + THROW (#97) + SELECT (#96).
    m = re.search(r"RESULT_NAME_SIZE\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 28:
        errors.append("RESULT_NAME_SIZE must be >= 28 (#100)")
    m = re.search(r"RESULT_QUOTE_SIZE\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 22:
        errors.append("RESULT_QUOTE_SIZE must be >= 22 (#100)")
    m = re.search(r"RESULT_QUOTE_OUTLINE\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 7:
        errors.append("RESULT_QUOTE_OUTLINE must be >= 7 (#100)")
    m = re.search(
        r"RESULT_NAME_PLATE_MIN\s*:=\s*Vector2\(([0-9.]+),\s*([0-9.]+)\)",
        style,
    )
    if m is None or float(m.group(2)) < 96.0:
        errors.append("RESULT_NAME_PLATE_MIN height must be >= 96 (#100)")
    result_alpha = re.search(
        r"RESULT_NAME_PLATE\s*:=\s*Color\(\s*[0-9.]+,\s*[0-9.]+,\s*[0-9.]+,\s*([0-9.]+)\s*\)",
        style,
    )
    if result_alpha is None or float(result_alpha.group(1)) < 0.86:
        errors.append("RESULT_NAME_PLATE alpha must be >= 0.86 (#100)")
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
    m = re.search(r"DANGER_FLASH_ALPHA\s*:=\s*([0-9.]+)", style)
    if m is None or float(m.group(1)) < 0.3:
        errors.append("DANGER_FLASH_ALPHA must be >= 0.3 (#99 deepen)")
    m = re.search(
        r"DANGER_PLATE_MIN\s*:=\s*Vector2\(([0-9.]+),\s*([0-9.]+)\)",
        style,
    )
    if m is None or float(m.group(1)) < 200.0 or float(m.group(2)) < 44.0:
        errors.append("DANGER_PLATE_MIN must be at least 200x44 (#99)")
    m = re.search(r"THROW_FLASH_ALPHA\s*:=\s*([0-9.]+)", style)
    if m is None or float(m.group(1)) < 0.3:
        errors.append("THROW_FLASH_ALPHA must be >= 0.3 (#97 deepen)")
    m = re.search(
        r"THROW_PLATE_MIN\s*:=\s*Vector2\(([0-9.]+),\s*([0-9.]+)\)",
        style,
    )
    if m is None or float(m.group(1)) < 200.0 or float(m.group(2)) < 44.0:
        errors.append("THROW_PLATE_MIN must be at least 200x44 (#97)")

    m = re.search(r"COMBO_COUNT_SIZE\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 36:
        errors.append("hud_style.gd: COMBO_COUNT_SIZE must remain >= 36 (coexist with combo deepen)")
    m = re.search(r"COMBO_COUNT_OUTLINE\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 9:
        errors.append("hud_style.gd: COMBO_COUNT_OUTLINE must remain >= 9 (coexist with combo deepen)")
    m = re.search(r"COMBO_COUNT_SHOW_MIN\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 2:
        errors.append("hud_style.gd: COMBO_COUNT_SHOW_MIN must remain >= 2 (coexist with combo deepen)")
    if "COMBO_COUNT_FLASH_ALPHA" not in style:
        errors.append("hud_style.gd missing COMBO_COUNT_FLASH_ALPHA (coexist with combo deepen)")

    juice = JUICE.read_text(encoding="utf-8") if JUICE.is_file() else ""
    for needle in (
        "_poll_wakeup",
        "_trigger_wake_flash",
        "_any_wakeup",
        "WAKE_FLASH_ALPHA",
        "WAKE_FLASH_ALPHA_MAX",
        "WAKE_FG",
        "FighterState.WAKEUP",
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
        "wake_plate",
        "wake_label",
        "_tick_wake_cue",
        "_show_wake_cue",
        "_hide_wake_cue",
        "_fighter_wakeup",
        '"WAKE"',
        "apply_wake_plate",
        "apply_wake_label",
        "combo_plate",
        "apply_combo_count_plate",
        "_tick_combo_counter",
    ):
        if needle not in hud:
            errors.append(f"match_hud.gd missing {needle}")

    scene = HUD_SCENE.read_text(encoding="utf-8") if HUD_SCENE.is_file() else ""
    for needle in (
        'name="WakePlate"',
        'name="WakeLabel"',
        "WAKE",
        'name="ComboPlate"',
        'name="ComboLabel"',
    ):
        if needle not in scene:
            errors.append(f"match_hud.tscn missing {needle}")

    blob = "\n".join([style, juice, hud]).lower().replace(
        "re-tekken", ""
    ).replace("retekken", "")
    for ban in BANNED:
        if ban in blob:
            errors.append(f"banned IP string {ban!r}")

    if errors:
        print("check_wakeup_getup_flash: FAIL")
        for e in errors:
            print(f" - {e}")
        return 1
    print(
        "check_wakeup_getup_flash: OK "
        "(deepened soft WAKE ≤0.34; RESULT + STAGE_TILE + DANGER + THROW + SELECT coexist)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
