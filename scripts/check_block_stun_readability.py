#!/usr/bin/env python3
"""Smoke: block/stun readability — deepened ice BLOCK flash, distinct stun plate."""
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
BURST = GODOT / "vfx/hit_spark_burst.gd"
POP = GODOT / "ui/hud/damage_pop.gd"

BANNED = ("kazuya", "heihachi", "mishima", "electric wind")


def main() -> int:
    errors: list[str] = []
    for path in (STYLE, JUICE, HUD, HUD_SCENE, BURST, POP):
        if not path.is_file():
            errors.append(f"missing {path.relative_to(ROOT)}")

    style = STYLE.read_text(encoding="utf-8") if STYLE.is_file() else ""
    for needle in (
        "STUN_LABEL_SIZE",
        "STUN_LABEL_OUTLINE",
        "BLOCK_LABEL_SIZE",
        "BLOCK_LABEL_OUTLINE",
        "BLOCK_FG",
        "BLOCK_PLATE",
        "BLOCK_PLATE_MIN",
        "BLOCK_FLASH_ALPHA",
        "HIT_FLASH_ALPHA_MAX",
        "STUN_PLATE",
        "func apply_stun_plate",
        "func apply_stun_label",
        # Prefer shared floors stay present when UI + visual both touch hud_style.
        "COMBO_HINT_SUB_SIZE",
        "COMBO_HINT_SUB_OUTLINE",
        "COMBO_HINT_PLATE_MIN",
        "TIME_FLASH_ALPHA",
        "TIMER_PLATE_MIN",
        "TIMER_PLATE",
        "ROUND_PLATE_MIN",
        "ROUND_PLATE",
        "ROUND_SIZE",
        "PERFECT_FLASH_ALPHA",
        "PERFECT_PLATE_MIN",
        "FREEZE_FLASH_ALPHA_MAX",
    ):
        if needle not in style:
            errors.append(f"hud_style.gd missing {needle}")

    floors = {
        "BLOCK_FLASH_ALPHA": (0.3, 0.34),
        "BLOCK_LABEL_SIZE": (28, 34),
        "BLOCK_LABEL_OUTLINE": (7, 9),
        # STUN / PERFECT / freeze stay first-pass or already-deepened — do not retune.
        "STUN_LABEL_SIZE": (26, 30),
        "STUN_LABEL_OUTLINE": (6, 8),
        "HIT_FLASH_ALPHA_MAX": (0.3, 0.34),
        "PERFECT_FLASH_ALPHA": (0.3, 0.34),
        "FREEZE_FLASH_ALPHA_MAX": (0.3, 0.34),
    }
    for key, (lo, hi) in floors.items():
        m = re.search(rf"{key}\s*:=\s*([0-9.]+)", style)
        if m is None:
            errors.append(f"{key} missing numeric floor")
            continue
        val = float(m.group(1))
        if val < lo or val > hi + 1e-6:
            errors.append(f"{key}={val} outside soft phone band [{lo}, {hi}]")

    m = re.search(r"BLOCK_FLASH_ALPHA\s*:=\s*([0-9.]+)", style)
    if m is None or float(m.group(1)) > 0.34 + 1e-6:
        errors.append("BLOCK_FLASH_ALPHA must be <= 0.34 (no wash)")

    m = re.search(
        r"BLOCK_PLATE_MIN\s*:=\s*Vector2\(([0-9.]+),\s*([0-9.]+)\)",
        style,
    )
    if m is None or float(m.group(1)) < 200.0 or float(m.group(2)) < 44.0:
        errors.append("BLOCK_PLATE_MIN must be at least 200x44")
    block_alpha = re.search(
        r"BLOCK_PLATE\s*:=\s*Color\(\s*[0-9.]+,\s*[0-9.]+,\s*[0-9.]+,\s*([0-9.]+)\s*\)",
        style,
    )
    if block_alpha is None or float(block_alpha.group(1)) < 0.86:
        errors.append("BLOCK_PLATE alpha must be >= 0.86")

    # STUN plate stays first-pass wash (distinct amber from deepened ice BLOCK).
    stun_alpha = re.search(
        r"STUN_PLATE\s*:=\s*Color\(\s*[0-9.]+,\s*[0-9.]+,\s*[0-9.]+,\s*([0-9.]+)\s*\)",
        style,
    )
    if stun_alpha is None or abs(float(stun_alpha.group(1)) - 0.82) > 1e-6:
        errors.append("STUN_PLATE alpha must remain 0.82 (leave STUN unchanged)")

    # COMBO_HINT_SUB_* (#112) coexistence floors.
    m = re.search(r"COMBO_HINT_SUB_SIZE\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 22:
        errors.append("COMBO_HINT_SUB_SIZE must remain >= 22 (#112 coexist)")
    m = re.search(r"COMBO_HINT_SUB_OUTLINE\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 7:
        errors.append("COMBO_HINT_SUB_OUTLINE must remain >= 7 (#112 coexist)")

    # TIME (#111) + TIMER/ROUND (#110) coexistence floors.
    m = re.search(r"TIME_FLASH_ALPHA\s*:=\s*([0-9.]+)", style)
    if m is None or float(m.group(1)) < 0.3:
        errors.append("TIME_FLASH_ALPHA must remain >= 0.3 (#111 coexist)")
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

    # PERFECT already deepened — keep co-present, do not retune.
    m = re.search(r"PERFECT_FLASH_ALPHA\s*:=\s*([0-9.]+)", style)
    if m is None or float(m.group(1)) < 0.3:
        errors.append("PERFECT_FLASH_ALPHA must remain >= 0.3 (coexist)")
    m = re.search(
        r"PERFECT_PLATE_MIN\s*:=\s*Vector2\(([0-9.]+),\s*([0-9.]+)\)",
        style,
    )
    if m is None or float(m.group(1)) < 200.0 or float(m.group(2)) < 44.0:
        errors.append("PERFECT_PLATE_MIN must remain >= 200x44 (coexist)")

    juice = JUICE.read_text(encoding="utf-8") if JUICE.is_file() else ""
    for needle in (
        "HudStyle.BLOCK_FLASH_ALPHA",
        "_flash_decay",
        "_trigger_flash",
        "lerpf(0.2, 0.34",
    ):
        if needle not in juice:
            errors.append(f"combat_juice.gd missing {needle}")
    if re.search(r"lerpf\(0\.2,\s*0\.34", juice) is None:
        errors.append("combat_juice.gd must keep soft hit flash lerpf(0.2, 0.34, …)")
    if "emission_enabled = true" in juice:
        errors.append("combat_juice.gd must not enable emission glow")

    burst = BURST.read_text(encoding="utf-8") if BURST.is_file() else ""
    for needle in ("ImpactRim", "blocked"):
        if needle not in burst:
            errors.append(f"hit_spark_burst.gd missing {needle}")
    if re.search(r"0\.18,\s*0\.55,\s*0\.78", burst) is None:
        errors.append("hit_spark_burst.gd missing ice ImpactRim color")

    hud = HUD.read_text(encoding="utf-8") if HUD.is_file() else ""
    for needle in (
        "stun_plate",
        "_show_stun_cue",
        "_hide_stun_cue",
        "_tick_stun_cue",
        '"BLOCK"',
        '"STUN"',
        "apply_stun_plate",
        "apply_stun_label",
    ):
        if needle not in hud:
            errors.append(f"match_hud.gd missing {needle}")

    scene = HUD_SCENE.read_text(encoding="utf-8") if HUD_SCENE.is_file() else ""
    for needle in ('name="StunPlate"', 'name="StunLabel"'):
        if needle not in scene:
            errors.append(f"match_hud.tscn missing {needle}")

    pop = POP.read_text(encoding="utf-8") if POP.is_file() else ""
    if "apply_damage_pop" not in pop and "BLOCK_LABEL_SIZE" not in pop and "DAMAGE_BLOCK" not in pop:
        errors.append("damage_pop.gd: BLOCK cue floors missing (apply_damage_pop / DAMAGE_BLOCK_*)")

    blob = "\n".join([style, juice, hud, burst, pop]).lower()
    for ban in BANNED:
        if ban in blob:
            errors.append(f"banned IP string {ban!r}")

    if errors:
        print("check_block_stun_readability: FAIL")
        for e in errors:
            print(f" - {e}")
        return 1
    print(
        "check_block_stun_readability: OK "
        "(deepened soft BLOCK ≤0.34; COMBO_HINT_SUB + TIME/TIMER/ROUND coexist)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
