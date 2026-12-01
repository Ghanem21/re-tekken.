#!/usr/bin/env python3
"""Smoke: kid-readable hit sparks — clear shapes, capped glow, no clutter."""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GODOT = ROOT / "godot"
BURST = GODOT / "vfx/hit_spark_burst.gd"
JUICE = GODOT / "vfx/combat_juice.gd"

BANNED = ("kazuya", "heihachi", "mishima", "electric wind")


def main() -> int:
    errors: list[str] = []
    for path in (BURST, JUICE):
        if not path.is_file():
            errors.append(f"missing {path.relative_to(ROOT)}")

    text = BURST.read_text(encoding="utf-8") if BURST.is_file() else ""
    for needle in (
        "MAX_HIT_EMISSION",
        "MAX_BLOCK_EMISSION",
        "ImpactRim",
        "CULL_FRONT",
        "HOLD_FRAC",
        "SHARD_SIZE",
    ):
        if needle not in text:
            errors.append(f"hit_spark_burst.gd missing {needle}")

    m = re.search(r"MAX_HIT_EMISSION\s*:=\s*([0-9.]+)", text)
    if m is None or float(m.group(1)) > 7.0:
        errors.append("MAX_HIT_EMISSION must be <= 7.0")
    m = re.search(r"MIN_HIT_EMISSION\s*:=\s*([0-9.]+)", text)
    if m is None or float(m.group(1)) < 5.0:
        errors.append("MIN_HIT_EMISSION must be >= 5.0")
    m = re.search(r"SHARD_COUNT\s*:=\s*(\d+)", text)
    if m is None or not (10 <= int(m.group(1)) <= 12):
        errors.append("SHARD_COUNT must stay 10–12")
    m = re.search(r"CORE_RADIUS\s*:=\s*([0-9.]+)", text)
    if m is None or float(m.group(1)) < 0.3:
        errors.append("CORE_RADIUS must be >= 0.3")
    m = re.search(r"HOLD_FRAC\s*:=\s*([0-9.]+)", text)
    if m is None or float(m.group(1)) < 0.45:
        errors.append("HOLD_FRAC must be >= 0.45")

    juice = JUICE.read_text(encoding="utf-8") if JUICE.is_file() else ""
    if "HudStyle.HIT_FLASH_ALPHA_MAX" not in juice and re.search(r"lerpf\(0\.32,\s*0\.34", juice) is None:
        errors.append("combat_juice hit flash should use soft alpha via HudStyle.HIT_FLASH_ALPHA_MAX")
    if "HudStyle.BLOCK_FLASH_ALPHA" not in juice and re.search(r"0\.24", juice) is None:
        errors.append("combat_juice block flash should use HudStyle.BLOCK_FLASH_ALPHA")

    blob = "\n".join([text, juice]).lower()
    for ban in BANNED:
        if ban in blob:
            errors.append(f"banned IP string: {ban!r}")

    if errors:
        print("check_hit_spark_readability: FAIL")
        for e in errors:
            print(f" - {e}")
        return 1
    print("check_hit_spark_readability: OK (shape-first sparks, capped glow)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
