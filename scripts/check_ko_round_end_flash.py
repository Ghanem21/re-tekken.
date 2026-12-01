#!/usr/bin/env python3
"""Smoke: KO / round-end flash — soft α ≤ ~0.34, distinct KO vs TIME, no wash."""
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
    ):
        if needle not in style:
            errors.append(f"hud_style.gd missing {needle}")

    floors = {
        "KO_FLASH_ALPHA": (0.2, 0.34),
        "TIME_FLASH_ALPHA": (0.2, 0.34),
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
    if re.search(r"lerpf\(0\.2,\s*0\.34", juice) is None:
        errors.append("combat_juice.gd must keep soft hit flash lerpf(0.2, 0.34, …)")

    blob = "\n".join([style, juice]).lower()
    for ban in BANNED:
        if ban in blob:
            errors.append(f"banned IP string {ban!r}")

    if errors:
        print("check_ko_round_end_flash: FAIL")
        for e in errors:
            print(f" - {e}")
        return 1
    print("check_ko_round_end_flash: OK (soft KO/TIME flash ≤0.34)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
