#!/usr/bin/env python3
"""Static smoke for hit VFX / camera juice wiring."""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GODOT = ROOT / "godot"

REQUIRED = [
    GODOT / "vfx" / "hit_spark_burst.gd",
    GODOT / "vfx" / "hit_spark_pool.gd",
    GODOT / "vfx" / "combat_juice.gd",
    GODOT / "vfx" / "tests" / "hit_vfx_smoke.gd",
    GODOT / "combat" / "hit_feel.gd",
    GODOT / "combat" / "match_director.gd",
    GODOT / "stages" / "local_versus.gd",
    GODOT / "stages" / "local_versus.tscn",
]


def must_contain(path: Path, patterns: list[str]) -> list[str]:
    text = path.read_text(encoding="utf-8")
    missing = []
    for pat in patterns:
        if re.search(pat, text, re.MULTILINE) is None:
            missing.append(f"{path.relative_to(ROOT)}: missing /{pat}/")
    return missing


def main() -> int:
    errors: list[str] = []
    for path in REQUIRED:
        if not path.is_file():
            errors.append(f"missing file: {path.relative_to(ROOT)}")
    if errors:
        for e in errors:
            print(e, file=sys.stderr)
        return 1

    errors += must_contain(
        GODOT / "combat" / "hit_feel.gd",
        [r"class_name HitFeel", r"hitstop_ticks", r"BASE_HITSTOP"],
    )
    errors += must_contain(
        GODOT / "combat" / "match_director.gd",
        [r"HitFeel.hitstop_ticks", r"impact_point", r"_impact_point"],
    )
    errors += must_contain(
        GODOT / "vfx" / "hit_spark_burst.gd",
        [
            r"class_name HitSparkBurst",
            r"SHARD_COUNT",
            r"MIN_HIT_EMISSION",
            r"MIN_BLOCK_EMISSION",
            r"MAX_HIT_EMISSION",
            r"MAX_BLOCK_EMISSION",
            r"CORE_RADIUS",
            r"HOLD_FRAC",
            r"ImpactCore",
            r"ImpactRim",
            r"emission_energy_multiplier",
            r"SHADING_MODE_UNSHADED",
            r"no_depth_test",
            r"CULL_FRONT",
        ],
    )
    burst_text = (GODOT / "vfx" / "hit_spark_burst.gd").read_text(encoding="utf-8")
    m = re.search(r"MIN_HIT_EMISSION\s*:=\s*([0-9.]+)", burst_text)
    if m is None or float(m.group(1)) < 5.0:
        errors.append("hit_spark_burst.gd: MIN_HIT_EMISSION must be >= 5.0 for phone contrast")
    m = re.search(r"MIN_BLOCK_EMISSION\s*:=\s*([0-9.]+)", burst_text)
    if m is None or float(m.group(1)) < 3.8:
        errors.append("hit_spark_burst.gd: MIN_BLOCK_EMISSION must be >= 3.8")
    m = re.search(r"MAX_HIT_EMISSION\s*:=\s*([0-9.]+)", burst_text)
    if m is None or float(m.group(1)) > 7.0:
        errors.append("hit_spark_burst.gd: MAX_HIT_EMISSION must be <= 7.0 (no glow spam)")
    m = re.search(r"SHARD_COUNT\s*:=\s*(\d+)", burst_text)
    if m is None or int(m.group(1)) < 10 or int(m.group(1)) > 12:
        errors.append("hit_spark_burst.gd: SHARD_COUNT must be 10–12 (readable, not clutter)")
    m = re.search(r"CORE_RADIUS\s*:=\s*([0-9.]+)", burst_text)
    if m is None or float(m.group(1)) < 0.3:
        errors.append("hit_spark_burst.gd: CORE_RADIUS must be >= 0.3")
    m = re.search(r"HOLD_FRAC\s*:=\s*([0-9.]+)", burst_text)
    if m is None or float(m.group(1)) < 0.45:
        errors.append("hit_spark_burst.gd: HOLD_FRAC must be >= 0.45 for glance hold")
    m = re.search(r"SHARD_SIZE\s*:=\s*Vector3\(([0-9.]+)", burst_text)
    if m is None or float(m.group(1)) < 0.18:
        errors.append("hit_spark_burst.gd: SHARD_SIZE too thin for phone fight-cam")
    juice = (GODOT / "vfx" / "combat_juice.gd").read_text(encoding="utf-8")
    # Soft flash ceiling — avoid bright full-screen glow spam.
    if re.search(r"lerpf\(0\.30,\s*0\.34", juice) is None:
        errors.append("combat_juice.gd: hit flash alpha should stay soft (<= ~0.34)")
    errors += must_contain(
        GODOT / "vfx" / "combat_juice.gd",
        [r"class_name CombatJuice", r"hit_connected", r"consume_punch_offset", r"bind_presentation"],
    )
    errors += must_contain(
        GODOT / "stages" / "local_versus.gd",
        [r"CombatJuice", r"HitSparkPool", r"consume_punch_offset", r"FightCamera"],
    )
    errors += must_contain(
        GODOT / "stages" / "local_versus.tscn",
        [r'name="HitSparkPool"', r'name="CombatJuice"', r'name="HitFlash"'],
    )

    for rel in (
        "vfx/hit_spark_burst.gd",
        "vfx/combat_juice.gd",
        "combat/hit_feel.gd",
    ):
        text = (GODOT / rel).read_text(encoding="utf-8").lower()
        for banned in ("kazuya", "heihachi", "mishima", "tekken", "electric wind"):
            if banned in text:
                errors.append(f"{rel}: banned IP string '{banned}'")

    if errors:
        for e in errors:
            print(e, file=sys.stderr)
        print(f"check_hit_vfx: {len(errors)} failure(s)", file=sys.stderr)
        return 1

    print("check_hit_vfx: OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
