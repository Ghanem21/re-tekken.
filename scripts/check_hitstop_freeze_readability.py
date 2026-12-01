#!/usr/bin/env python3
"""Smoke: impact freeze / hitstop flash — deepened soft α ≤ ~0.34, no wash."""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GODOT = ROOT / "godot"

BANNED = ("kazuya", "heihachi", "mishima", "electric wind")


def main() -> int:
    errors: list[str] = []
    style = GODOT / "ui/hud/hud_style.gd"
    juice = GODOT / "vfx/combat_juice.gd"
    feel = GODOT / "combat/hit_feel.gd"

    for path in (style, juice, feel):
        if not path.is_file():
            errors.append(f"missing {path.relative_to(ROOT)}")

    style_text = style.read_text(encoding="utf-8") if style.is_file() else ""
    for needle in (
        "FREEZE_FLASH_ALPHA_MIN",
        "FREEZE_FLASH_ALPHA_MAX",
        "FREEZE_FLASH_FOV_MAX",
        "FREEZE_FLASH_HOLD",
        "FREEZE_FLASH_DECAY",
        "HIT_FLASH_ALPHA_MAX",
        "BLOCK_FLASH_ALPHA",
        "STUN_FLASH_ALPHA",
        "PERFECT_FLASH_ALPHA",
        "FRAME_DATA_SUB_SIZE",
        "FRAME_DATA_SUB_OUTLINE",
    ):
        if needle not in style_text:
            errors.append(f"hud_style.gd missing {needle}")

    floors = {
        "FREEZE_FLASH_ALPHA_MIN": (0.28, 0.32),
        "FREEZE_FLASH_ALPHA_MAX": (0.3, 0.34),
        "FREEZE_FLASH_FOV_MAX": (3.6, 4.0),
        "FREEZE_FLASH_HOLD": (0.16, 0.28),
        "FREEZE_FLASH_DECAY": (0.12, 0.25),
        "HIT_FLASH_ALPHA_MAX": (0.3, 0.34),
        "BLOCK_FLASH_ALPHA": (0.3, 0.34),
        "STUN_FLASH_ALPHA": (0.3, 0.34),
        "PERFECT_FLASH_ALPHA": (0.3, 0.34),
    }
    for key, (lo, hi) in floors.items():
        m = re.search(rf"{key}\s*:=\s*([0-9.]+)", style_text)
        if m is None:
            errors.append(f"{key} missing numeric floor")
            continue
        val = float(m.group(1))
        if val < lo or val > hi + 1e-6:
            errors.append(f"{key}={val} outside soft phone band [{lo}, {hi}]")

    m = re.search(r"FREEZE_FLASH_ALPHA_MAX\s*:=\s*([0-9.]+)", style_text)
    if m is None or float(m.group(1)) > 0.34 + 1e-6:
        errors.append("FREEZE_FLASH_ALPHA_MAX must be <= 0.34 (soft hit ceiling, no wash)")
    m = re.search(r"FREEZE_FLASH_FOV_MAX\s*:=\s*([0-9.]+)", style_text)
    if m is None or float(m.group(1)) > 4.0 + 1e-6:
        errors.append("FREEZE_FLASH_FOV_MAX must stay <= 4.0 (no FOV wash)")

    # STUN / BLOCK / PERFECT / HIT_FLASH_MAX stay put.
    m = re.search(r"HIT_FLASH_ALPHA_MAX\s*:=\s*([0-9.]+)", style_text)
    if m is None or abs(float(m.group(1)) - 0.34) > 1e-6:
        errors.append("HIT_FLASH_ALPHA_MAX must remain 0.34 (unchanged)")
    m = re.search(r"BLOCK_FLASH_ALPHA\s*:=\s*([0-9.]+)", style_text)
    if m is None or float(m.group(1)) < 0.3:
        errors.append("BLOCK_FLASH_ALPHA must remain >= 0.3 (unchanged peer)")
    m = re.search(r"STUN_FLASH_ALPHA\s*:=\s*([0-9.]+)", style_text)
    if m is None or float(m.group(1)) < 0.3:
        errors.append("STUN_FLASH_ALPHA must remain >= 0.3 (#115 coexist)")
    m = re.search(r"PERFECT_FLASH_ALPHA\s*:=\s*([0-9.]+)", style_text)
    if m is None or float(m.group(1)) < 0.3:
        errors.append("PERFECT_FLASH_ALPHA must remain >= 0.3 (unchanged peer)")

    # FRAME_DATA_SUB_* (#116) coexistence floors.
    m = re.search(r"FRAME_DATA_SUB_SIZE\s*:=\s*(\d+)", style_text)
    if m is None or int(m.group(1)) < 22:
        errors.append("FRAME_DATA_SUB_SIZE must remain >= 22 (#116 coexist)")
    m = re.search(r"FRAME_DATA_SUB_OUTLINE\s*:=\s*(\d+)", style_text)
    if m is None or int(m.group(1)) < 7:
        errors.append("FRAME_DATA_SUB_OUTLINE must remain >= 7 (#116 coexist)")

    juice_text = juice.read_text(encoding="utf-8") if juice.is_file() else ""
    for needle in (
        "_freeze_hold",
        "_freeze_hold_seconds",
        "FREEZE_FLASH_ALPHA_MAX",
        "FREEZE_FLASH_ALPHA_MIN",
        "FREEZE_FLASH_HOLD",
        "FREEZE_FLASH_DECAY",
        "FREEZE_FLASH_FOV_MAX",
        "HitFeel",
        "TICK_HZ",
        "lerpf(0.28, 0.34",
    ):
        if needle not in juice_text:
            errors.append(f"combat_juice.gd missing {needle}")
    if re.search(r"lerpf\(0\.28,\s*0\.34", juice_text) is None:
        errors.append("combat_juice.gd: soft hit flash must keep lerpf(0.28, 0.34, …)")
    if "glow" in juice_text.lower() and "emission_enabled = true" in juice_text:
        errors.append("combat_juice.gd must not enable emission glow")

    feel_text = feel.read_text(encoding="utf-8") if feel.is_file() else ""
    for needle in ("BASE_HITSTOP", "BLOCK_HITSTOP", "MAX_HITSTOP", "hitstop_ticks"):
        if needle not in feel_text:
            errors.append(f"hit_feel.gd missing {needle}")

    blob = "\n".join([style_text, juice_text, feel_text]).lower()
    for ban in BANNED:
        if ban in blob:
            errors.append(f"banned IP string {ban!r}")

    if errors:
        print("check_hitstop_freeze_readability: FAIL")
        for e in errors:
            print(f" - {e}")
        return 1
    print(
        "check_hitstop_freeze_readability: OK "
        "(FREEZE MIN≥0.28 FOV≥3.6; FRAME_DATA_SUB + STUN coexist)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
