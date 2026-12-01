#!/usr/bin/env python3
"""Smoke: two selectable original stages with distinct color blocks."""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GODOT = ROOT / "godot"

REQUIRED = [
    GODOT / "stages/stage_def.gd",
    GODOT / "stages/stage_catalog.gd",
    GODOT / "stages/stage_visual.gd",
    GODOT / "stages/s01_saltglass_pier/stage_def.tres",
    GODOT / "stages/s02_quarry_lamp_bowl/stage_def.tres",
]

BANNED = [
    "tekken",
    "mishima",
    "heihachi",
    "kazuya",
    "jin ",
    "devil within",
    "king of iron",
]


def field(text: str, key: str) -> str | None:
    m = re.search(rf'^{re.escape(key)}\s*=\s*"([^"]*)"', text, re.M)
    if m:
        return m.group(1)
    m = re.search(rf"^{re.escape(key)}\s*=\s*(.+)$", text, re.M)
    return m.group(1).strip() if m else None


def color_rgb(line: str | None) -> tuple[float, float, float] | None:
    if not line:
        return None
    nums = [float(x) for x in re.findall(r"[-+]?\d*\.?\d+", line)]
    if len(nums) < 3:
        return None
    return nums[0], nums[1], nums[2]


def chroma(rgb: tuple[float, float, float]) -> float:
    return max(rgb) - min(rgb)


def main() -> int:
    errors: list[str] = []
    for path in REQUIRED:
        if not path.is_file():
            errors.append(f"missing {path.relative_to(ROOT)}")

    catalog = (GODOT / "stages/stage_catalog.gd").read_text(encoding="utf-8")
    for needle in ("s01_saltglass_pier", "s02_quarry_lamp_bowl"):
        if needle not in catalog:
            errors.append(f"StageCatalog missing {needle}")

    select = (GODOT / "ui/menus/character_select.gd").read_text(encoding="utf-8")
    if "StageCatalog" not in select or "_build_stage_row" not in select:
        errors.append("character_select.gd missing stage picker wiring")

    versus = (GODOT / "stages/local_versus.gd").read_text(encoding="utf-8")
    if "StageVisual.apply" not in versus:
        errors.append("local_versus.gd does not apply StageVisual")

    setup = (GODOT / "app/match_setup.gd").read_text(encoding="utf-8")
    if "var stage: StageDef" not in setup:
        errors.append("MatchSetup missing stage field")

    s01 = (GODOT / "stages/s01_saltglass_pier/stage_def.tres").read_text(encoding="utf-8")
    s02 = (GODOT / "stages/s02_quarry_lamp_bowl/stage_def.tres").read_text(encoding="utf-8")
    n1 = field(s01, "public_name")
    n2 = field(s02, "public_name")
    if n1 != "Saltglass Pier":
        errors.append(f"s01 public_name unexpected: {n1!r}")
    if n2 != "Quarry Lamp Bowl":
        errors.append(f"s02 public_name unexpected: {n2!r}")
    if field(s01, "backdrop_kind") == field(s02, "backdrop_kind"):
        errors.append("stages share backdrop_kind — must be visually distinct")

    c1 = color_rgb(field(s01, "floor_color"))
    c2 = color_rgb(field(s02, "floor_color"))
    if c1 is None or c2 is None:
        errors.append("missing floor_color")
    else:
        # Distinct value families: cool gray pier vs warm ochre quarry.
        if abs(c1[0] - c2[0]) + abs(c1[1] - c2[1]) + abs(c1[2] - c2[2]) < 0.35:
            errors.append("floor colors too similar for phone-readable stage swap")
        if chroma(c2) < 0.12:
            errors.append("quarry floor too muddy/gray")

    blob = (s01 + "\n" + s02 + "\n" + catalog).lower()
    for ban in BANNED:
        if ban in blob:
            errors.append(f"banned IP string present: {ban!r}")

    if errors:
        print("FAIL")
        for e in errors:
            print(f" - {e}")
        return 1
    print("OK: stage catalog smoke passed (2 original arenas, distinct looks)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
