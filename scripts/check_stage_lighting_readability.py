#!/usr/bin/env python3
"""Smoke: stage lighting readability — higher key/fill contrast, no glow, Mobile-safe."""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GODOT = ROOT / "godot"
VISUAL = GODOT / "stages/stage_visual.gd"

STAGES = (
    "s01_saltglass_pier",
    "s02_quarry_lamp_bowl",
    "s03_iris_rail_cut",
)

BANNED = ("kazuya", "heihachi", "mishima", "electric wind")


def field(text: str, key: str) -> str | None:
    m = re.search(rf"^{re.escape(key)}\s*=\s*(.+)$", text, re.M)
    return m.group(1).strip() if m else None


def main() -> int:
    errors: list[str] = []
    if not VISUAL.is_file():
        print("check_stage_lighting_readability: FAIL")
        print(f" - missing {VISUAL.relative_to(ROOT)}")
        return 1

    visual = VISUAL.read_text(encoding="utf-8")
    for needle in (
        "MIN_KEY_ENERGY",
        "MIN_FILL_ENERGY",
        "MIN_KEY_FILL_RATIO",
        "MAX_TONEMAP_EXPOSURE",
        "glow_enabled = false",
        "fog_enabled = false",
        "TONE_MAPPER_FILMIC",
        "_apply_lights",
        "_apply_atmosphere",
    ):
        if needle not in visual:
            errors.append(f"stage_visual.gd missing {needle}")

    m = re.search(r"MIN_KEY_ENERGY\s*:=\s*([0-9.]+)", visual)
    if m is None or float(m.group(1)) < 1.3:
        errors.append("MIN_KEY_ENERGY must be >= 1.3 for phone fight-cam key")
    m = re.search(r"MIN_FILL_ENERGY\s*:=\s*([0-9.]+)", visual)
    if m is None or float(m.group(1)) < 0.4:
        errors.append("MIN_FILL_ENERGY must be >= 0.4")
    m = re.search(r"MIN_KEY_FILL_RATIO\s*:=\s*([0-9.]+)", visual)
    if m is None or float(m.group(1)) < 2.2:
        errors.append("MIN_KEY_FILL_RATIO must be >= 2.2 (key/fill contrast)")
    m = re.search(r"MAX_TONEMAP_EXPOSURE\s*:=\s*([0-9.]+)", visual)
    if m is None or float(m.group(1)) > 1.15:
        errors.append("MAX_TONEMAP_EXPOSURE must stay <= 1.15 (no wash/glow spam)")

    for folder in STAGES:
        path = GODOT / "stages" / folder / "stage_def.tres"
        if not path.is_file():
            errors.append(f"missing {path.relative_to(ROOT)}")
            continue
        text = path.read_text(encoding="utf-8")
        try:
            key_e = float(field(text, "key_energy") or "")
            fill_e = float(field(text, "fill_energy") or "")
            rim_e = float(field(text, "rim_energy") or "")
        except ValueError:
            errors.append(f"{folder}: bad energy fields")
            continue
        if key_e < 1.35:
            errors.append(f"{folder}: key_energy {key_e} < 1.35 phone floor")
        if fill_e < 0.42:
            errors.append(f"{folder}: fill_energy {fill_e} < 0.42 phone floor")
        if rim_e < 0.65:
            errors.append(f"{folder}: rim_energy {rim_e} < 0.65 phone floor")
        if fill_e > 0.0 and key_e / fill_e < 2.4:
            errors.append(
                f"{folder}: key/fill ratio {key_e / fill_e:.2f} < 2.4 (need stronger contrast)"
            )

    versus = (GODOT / "stages/local_versus.tscn").read_text(encoding="utf-8")
    if 'name="Sun"' not in versus or 'name="Fill"' not in versus or 'name="Rim"' not in versus:
        errors.append("local_versus.tscn missing Sun/Fill/Rim triad")
    if "glow" in versus.lower() and "glow_enabled = true" in versus.lower():
        errors.append("local_versus.tscn must not enable glow")

    blob = "\n".join(
        [
            visual,
            (GODOT / "stages/stage_def.gd").read_text(encoding="utf-8"),
        ]
    ).lower()
    for ban in BANNED:
        if ban in blob:
            errors.append(f"banned IP string {ban!r}")

    if errors:
        print("check_stage_lighting_readability: FAIL")
        for e in errors:
            print(f" - {e}")
        return 1
    print("check_stage_lighting_readability: OK (3-arena key/fill contrast floors)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
