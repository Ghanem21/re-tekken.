#!/usr/bin/env python3
"""Smoke: ROUND_END decay peer 0.18; STAGE_TILE_CHIP + TAG coexist; soft α ≤0.34."""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GODOT = ROOT / "godot"
STYLE = GODOT / "ui/hud/hud_style.gd"
JUICE = GODOT / "vfx/combat_juice.gd"

BANNED = ("kazuya", "heihachi", "mishima", "electric wind")


def main() -> int:
    errors: list[str] = []
    for path in (STYLE, JUICE):
        if not path.is_file():
            errors.append(f"missing {path.relative_to(ROOT)}")

    style = STYLE.read_text(encoding="utf-8") if STYLE.is_file() else ""
    for needle in (
        "KO_FLASH_ALPHA",
        "TIME_FLASH_ALPHA",
        "ROUND_END_FLASH_ALPHA_MAX",
        "ROUND_END_FLASH_HOLD",
        "ROUND_END_FLASH_DECAY",
        "HIT_FLASH_ALPHA_MAX",
        "FREEZE_FLASH_ALPHA_MAX",
        # Prefer shared floors stay present when UI + visual both touch hud_style.
        "TIMER_SIZE",
        "TIMER_OUTLINE",
        "TIMER_PLATE_MIN",
        "TIMER_PLATE",
        "TIMER_PLATE_URGENT",
        "ROUND_SIZE",
        "ROUND_OUTLINE",
        "ROUND_PLATE_MIN",
        "ROUND_PLATE",
        "KD_FLASH_ALPHA",
        "KD_PLATE_MIN",
        "JUMP_FLASH_ALPHA",
        "JUMP_PLATE_MIN",
        "RESULTS_CTA_PLATE",
        "RESULTS_CTA_PLATE_MIN",
        "STAGE_TILE_CHIP_SIZE",
        "STAGE_TILE_TAG_MIN",
        "STAGE_SIZE",
        "STAGE_OUTLINE",
    ):
        if needle not in style:
            errors.append(f"hud_style.gd missing {needle}")

    floors = {
        # TIME deepen: raise soft band floor to match KO sibling (α 0.32).
        "TIME_FLASH_ALPHA": (0.3, 0.34),
        # KO already deepened — keep soft band, do not retune.
        "KO_FLASH_ALPHA": (0.3, 0.34),
        "ROUND_END_FLASH_ALPHA_MAX": (0.2, 0.34),
        "ROUND_END_FLASH_HOLD": (0.2, 0.5),
        "ROUND_END_FLASH_DECAY": (0.08, 0.22),
    }
    for key, (lo, hi) in floors.items():
        m = re.search(rf"{key}\s*:=\s*([0-9.]+)", style)
        if m is None:
            errors.append(f"{key} missing numeric floor")
            continue
        val = float(m.group(1))
        if val < lo or val > hi + 1e-6:
            errors.append(f"{key}={val} outside soft phone band [{lo}, {hi}]")

    m = re.search(r"ROUND_END_FLASH_ALPHA_MAX\s*:=\s*([0-9.]+)", style)
    if m is None or float(m.group(1)) > 0.34 + 1e-6:
        errors.append("ROUND_END_FLASH_ALPHA_MAX must be <= 0.34 (no wash)")

    # HOLD stays put; DECAY peers soft named-flash timing (≤0.22 smoke band).
    m = re.search(r"ROUND_END_FLASH_HOLD\s*:=\s*([0-9.]+)", style)
    if m is None or abs(float(m.group(1)) - 0.34) > 1e-6:
        errors.append("ROUND_END_FLASH_HOLD must remain 0.34 (shared with KO)")
    m = re.search(r"ROUND_END_FLASH_DECAY\s*:=\s*([0-9.]+)", style)
    if m is None or abs(float(m.group(1)) - 0.18) > 1e-6:
        errors.append("ROUND_END_FLASH_DECAY must be 0.18 (peer soft timing)")

    # #140 STAGE_OUTLINE + #139 STAGE_SIZE + #137 CHIP + #135 TAG coexistence.
    m = re.search(r"STAGE_OUTLINE\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 7:
        errors.append("STAGE_OUTLINE must remain >= 7 (#140 coexist)")
    m = re.search(r"STAGE_SIZE\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 20:
        errors.append("STAGE_SIZE must remain >= 20 (#139 coexist)")
    m = re.search(r"STAGE_TILE_CHIP_SIZE\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 16:
        errors.append("STAGE_TILE_CHIP_SIZE must remain >= 16 (#137 coexist)")
    m = re.search(r"STAGE_TILE_TAG_MIN\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 18:
        errors.append("STAGE_TILE_TAG_MIN must remain >= 18 (#135 coexist)")

    # TIMER_* / ROUND_* (#110) coexistence floors.
    m = re.search(r"TIMER_SIZE\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 52:
        errors.append("TIMER_SIZE must remain >= 52 (#110 coexist)")
    m = re.search(r"TIMER_OUTLINE\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 11:
        errors.append("TIMER_OUTLINE must remain >= 11 (#110 coexist)")
    m = re.search(
        r"TIMER_PLATE_MIN\s*:=\s*Vector2\(([0-9.]+),\s*([0-9.]+)\)",
        style,
    )
    if m is None or float(m.group(1)) < 176.0 or float(m.group(2)) < 104.0:
        errors.append("TIMER_PLATE_MIN must remain >= 176x104 (#110 coexist)")
    timer_alpha = re.search(
        r"TIMER_PLATE\s*:=\s*Color\(\s*[0-9.]+,\s*[0-9.]+,\s*[0-9.]+,\s*([0-9.]+)\s*\)",
        style,
    )
    if timer_alpha is None or float(timer_alpha.group(1)) < 0.86:
        errors.append("TIMER_PLATE alpha must remain >= 0.86 (#110 coexist)")
    m = re.search(r"ROUND_SIZE\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 26:
        errors.append("ROUND_SIZE must remain >= 26 (#110 coexist)")
    m = re.search(
        r"ROUND_PLATE_MIN\s*:=\s*Vector2\(([0-9.]+),\s*([0-9.]+)\)",
        style,
    )
    if m is None or float(m.group(1)) < 200.0 or float(m.group(2)) < 48.0:
        errors.append("ROUND_PLATE_MIN must remain >= 200x48 (#110 coexist)")
    round_alpha = re.search(
        r"ROUND_PLATE\s*:=\s*Color\(\s*[0-9.]+,\s*[0-9.]+,\s*[0-9.]+,\s*([0-9.]+)\s*\)",
        style,
    )
    if round_alpha is None or float(round_alpha.group(1)) < 0.86:
        errors.append("ROUND_PLATE alpha must remain >= 0.86 (#110 coexist)")

    # KD (#109) + JUMP (#107) + RESULTS_CTA (#108) coexistence floors.
    m = re.search(r"KD_FLASH_ALPHA\s*:=\s*([0-9.]+)", style)
    if m is None or float(m.group(1)) < 0.3:
        errors.append("KD_FLASH_ALPHA must remain >= 0.3 (#109 coexist)")
    m = re.search(
        r"KD_PLATE_MIN\s*:=\s*Vector2\(([0-9.]+),\s*([0-9.]+)\)",
        style,
    )
    if m is None or float(m.group(1)) < 200.0 or float(m.group(2)) < 44.0:
        errors.append("KD_PLATE_MIN must remain >= 200x44 (#109 coexist)")
    m = re.search(r"JUMP_FLASH_ALPHA\s*:=\s*([0-9.]+)", style)
    if m is None or float(m.group(1)) < 0.3:
        errors.append("JUMP_FLASH_ALPHA must remain >= 0.3 (#107 coexist)")
    m = re.search(
        r"JUMP_PLATE_MIN\s*:=\s*Vector2\(([0-9.]+),\s*([0-9.]+)\)",
        style,
    )
    if m is None or float(m.group(1)) < 200.0 or float(m.group(2)) < 44.0:
        errors.append("JUMP_PLATE_MIN must remain >= 200x44 (#107 coexist)")
    m = re.search(
        r"RESULTS_CTA_PLATE_MIN\s*:=\s*Vector2\(([0-9.]+),\s*([0-9.]+)\)",
        style,
    )
    if m is None or float(m.group(1)) < 400.0 or float(m.group(2)) < 260.0:
        errors.append("RESULTS_CTA_PLATE_MIN must remain >= 400x260 (#108 coexist)")
    cta_alpha = re.search(
        r"RESULTS_CTA_PLATE\s*:=\s*Color\(\s*[0-9.]+,\s*[0-9.]+,\s*[0-9.]+,\s*([0-9.]+)\s*\)",
        style,
    )
    if cta_alpha is None or float(cta_alpha.group(1)) < 0.86:
        errors.append("RESULTS_CTA_PLATE alpha must remain >= 0.86 (#108 coexist)")

    juice = JUICE.read_text(encoding="utf-8") if JUICE.is_file() else ""
    for needle in (
        "round_ended",
        "_on_round_ended",
        "_trigger_round_end_flash",
        "KO_FLASH_ALPHA",
        "TIME_FLASH_ALPHA",
        "ROUND_END_FLASH_ALPHA_MAX",
        "ROUND_END_FLASH_HOLD",
        "last_round_end_reason",
        "BANNER_KO",
        "BANNER_TIME",
    ):
        if needle not in juice:
            errors.append(f"combat_juice.gd missing {needle}")

    if "emission_enabled = true" in juice:
        errors.append("combat_juice.gd must not enable emission glow")
    if re.search(r"lerpf\(0\.32,\s*0\.34", juice) is None:
        errors.append("combat_juice.gd must keep soft hit flash lerpf(0.32, 0.34, …)")

    blob = "\n".join([style, juice]).lower()
    for ban in BANNED:
        if ban in blob:
            errors.append(f"banned IP string {ban!r}")

    if errors:
        print("check_ko_round_end_flash: FAIL")
        for e in errors:
            print(f" - {e}")
        return 1
    print(
        "check_ko_round_end_flash: OK "
        "(ROUND_END_FLASH_DECAY=0.18 peer; STAGE_OUTLINE 7 + SIZE 20 + CHIP 16 coexist)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
