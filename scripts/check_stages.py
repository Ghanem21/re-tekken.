#!/usr/bin/env python3
"""Smoke: three selectable original stages with distinct color blocks."""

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
    GODOT / "stages/s03_iris_rail_cut/stage_def.tres",
]

EXPECTED = {
    "s01_saltglass_pier": ("Saltglass Pier", "pier"),
    "s02_quarry_lamp_bowl": ("Quarry Lamp Bowl", "quarry"),
    "s03_iris_rail_cut": ("Iris Rail Cut", "rail"),
}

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


def dist(a: tuple[float, float, float], b: tuple[float, float, float]) -> float:
    return abs(a[0] - b[0]) + abs(a[1] - b[1]) + abs(a[2] - b[2])


def main() -> int:
    errors: list[str] = []
    for path in REQUIRED:
        if not path.is_file():
            errors.append(f"missing {path.relative_to(ROOT)}")

    catalog = (GODOT / "stages/stage_catalog.gd").read_text(encoding="utf-8")
    visual = (GODOT / "stages/stage_visual.gd").read_text(encoding="utf-8")
    for folder in EXPECTED:
        if folder not in catalog:
            errors.append(f"StageCatalog missing {folder}")
    if '_build_rail' not in visual or '"rail"' not in visual:
        errors.append("StageVisual missing rail backdrop recipe")

    select = (GODOT / "ui/menus/character_select.gd").read_text(encoding="utf-8")
    if "StageCatalog" not in select or "_build_stage_row" not in select:
        errors.append("character_select.gd missing stage picker wiring")
    if "stage_select_tile.gd" not in select:
        errors.append("character_select.gd missing StageSelectTile chrome")
    tile = GODOT / "ui/menus/stage_select_tile.gd"
    if not tile.is_file():
        errors.append("missing ui/menus/stage_select_tile.gd")

    versus = (GODOT / "stages/local_versus.gd").read_text(encoding="utf-8")
    if "StageVisual.apply" not in versus:
        errors.append("local_versus.gd does not apply StageVisual")

    setup = (GODOT / "app/match_setup.gd").read_text(encoding="utf-8")
    if "var stage: StageDef" not in setup:
        errors.append("MatchSetup missing stage field")

    floors: dict[str, tuple[float, float, float]] = {}
    kinds: set[str] = set()
    names: set[str] = set()
    blobs: list[str] = [catalog]
    for folder, (public_name, kind) in EXPECTED.items():
        path = GODOT / "stages" / folder / "stage_def.tres"
        if not path.is_file():
            continue
        text = path.read_text(encoding="utf-8")
        blobs.append(text)
        got_name = field(text, "public_name")
        got_kind = field(text, "backdrop_kind")
        if got_name != public_name:
            errors.append(f"{folder}: public_name {got_name!r} != {public_name!r}")
        if got_kind != kind:
            errors.append(f"{folder}: backdrop_kind {got_kind!r} != {kind!r}")
        if got_name:
            if got_name in names:
                errors.append(f"duplicate public_name {got_name!r}")
            names.add(got_name)
        if got_kind:
            kinds.add(got_kind)
        rgb = color_rgb(field(text, "floor_color"))
        if rgb is None:
            errors.append(f"{folder}: missing floor_color")
        else:
            floors[folder] = rgb

    if len(kinds) < 3:
        errors.append(f"expected 3 distinct backdrop_kind values, got {sorted(kinds)}")

    # Pier may stay cool-neutral; quarry + rail must read saturated and pairwise distinct.
    for folder in ("s02_quarry_lamp_bowl", "s03_iris_rail_cut"):
        rgb = floors.get(folder)
        if rgb is not None and chroma(rgb) < 0.12:
            errors.append(f"{folder}: floor chroma too low for phone readability")

    folders = list(floors.keys())
    for i in range(len(folders)):
        for j in range(i + 1, len(folders)):
            a, b = floors[folders[i]], floors[folders[j]]
            if dist(a, b) < 0.35:
                errors.append(
                    f"floor colors too similar: {folders[i]} vs {folders[j]} (phone-readable stage swap)"
                )

    blob = "\n".join(blobs).lower()
    for ban in BANNED:
        if ban in blob:
            errors.append(f"banned IP string present: {ban!r}")

    if errors:
        print("FAIL")
        for e in errors:
            print(f" - {e}")
        return 1
    print("OK: stage catalog smoke passed (3 original arenas, distinct looks)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
