#!/usr/bin/env python3
"""Smoke: impact freeze / hitstop flash — soft α ≤ ~0.34, hold during freeze, no wash."""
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
        "HIT_FLASH_ALPHA_MAX",
        "BLOCK_FLASH_ALPHA",
    ):
        if needle not in style_text:
            errors.append(f"hud_style.gd missing {needle}")

    m = re.search(r"FREEZE_FLASH_ALPHA_MAX\s*:=\s*([0-9.]+)", style_text)
    if m is None or float(m.group(1)) > 0.34 + 1e-6:
        errors.append("FREEZE_FLASH_ALPHA_MAX must be <= 0.34 (soft hit ceiling, no wash)")
    m = re.search(r"FREEZE_FLASH_ALPHA_MIN\s*:=\s*([0-9.]+)", style_text)
    if m is None or float(m.group(1)) < 0.15:
        errors.append("FREEZE_FLASH_ALPHA_MIN must be >= 0.15")
    m = re.search(r"FREEZE_FLASH_FOV_MAX\s*:=\s*([0-9.]+)", style_text)
    if m is None or float(m.group(1)) > 4.0:
        errors.append("FREEZE_FLASH_FOV_MAX must stay <= 4.0 (no FOV wash)")
    m = re.search(r"BLOCK_FLASH_ALPHA\s*:=\s*([0-9.]+)", style_text)
    if m is None or float(m.group(1)) > 0.34 + 1e-6:
        errors.append("BLOCK_FLASH_ALPHA must stay <= 0.34")

    juice_text = juice.read_text(encoding="utf-8") if juice.is_file() else ""
    for needle in (
        "_freeze_hold",
        "_freeze_hold_seconds",
        "FREEZE_FLASH_ALPHA_MAX",
        "HitFeel",
        "TICK_HZ",
        "lerpf(0.2, 0.34",
    ):
        if needle not in juice_text:
            errors.append(f"combat_juice.gd missing {needle}")
    if re.search(r"lerpf\(0\.2,\s*0\.34", juice_text) is None:
        errors.append("combat_juice.gd: soft hit flash must keep lerpf(0.2, 0.34, …)")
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
    print("check_hitstop_freeze_readability: OK (soft freeze flash ≤0.34)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
