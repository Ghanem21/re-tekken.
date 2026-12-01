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
    for needle in (
        "_apply_atmosphere",
        "ATMOSPHERE_NAME",
        "MIN_KEY_ENERGY",
        "MIN_FILL_ENERGY",
        "MIN_RIM_ENERGY",
        "MIN_AMBIENT_ENERGY",
        "BG_COLOR",
        "AMBIENT_SOURCE_COLOR",
    ):
        if needle not in visual:
            errors.append(f"StageVisual missing phone atmosphere wiring: {needle}")
    m = re.search(r"MIN_KEY_ENERGY\s*:=\s*([0-9.]+)", visual)
    if m is None or float(m.group(1)) < 1.3:
        errors.append("StageVisual: MIN_KEY_ENERGY must be >= 1.3")
    m = re.search(r"MIN_FILL_ENERGY\s*:=\s*([0-9.]+)", visual)
    if m is None or float(m.group(1)) < 0.4:
        errors.append("StageVisual: MIN_FILL_ENERGY must be >= 0.4")
    m = re.search(r"MIN_RIM_ENERGY\s*:=\s*([0-9.]+)", visual)
    if m is None or float(m.group(1)) < 0.6:
        errors.append("StageVisual: MIN_RIM_ENERGY must be >= 0.6")
    m = re.search(r"MIN_AMBIENT_ENERGY\s*:=\s*([0-9.]+)", visual)
    if m is None or float(m.group(1)) < 0.25:
        errors.append("StageVisual: MIN_AMBIENT_ENERGY must be >= 0.25")
    if "MIN_KEY_FILL_RATIO" not in visual:
        errors.append("StageVisual missing MIN_KEY_FILL_RATIO contrast floor")
    if "glow_enabled = false" not in visual:
        errors.append("StageVisual must keep glow_enabled = false (Mobile, no glow spam)")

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
    skies: dict[str, tuple[float, float, float]] = {}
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
        sky = color_rgb(field(text, "sky_color"))
        if sky is None:
            errors.append(f"{folder}: missing sky_color for atmosphere")
        else:
            skies[folder] = sky
        for energy_key, floor in (
            ("key_energy", 1.35),
            ("fill_energy", 0.42),
            ("rim_energy", 0.65),
        ):
            raw = field(text, energy_key)
            if raw is None:
                errors.append(f"{folder}: missing {energy_key}")
                continue
            try:
                val = float(raw)
            except ValueError:
                errors.append(f"{folder}: bad {energy_key} {raw!r}")
                continue
            if val < floor:
                errors.append(f"{folder}: {energy_key} {val} < phone floor {floor}")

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
    sky_folders = list(skies.keys())
    for i in range(len(sky_folders)):
        for j in range(i + 1, len(sky_folders)):
            a, b = skies[sky_folders[i]], skies[sky_folders[j]]
            if dist(a, b) < 0.4:
                errors.append(
                    f"sky colors too similar: {sky_folders[i]} vs {sky_folders[j]} (atmosphere swap)"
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
    print("OK: stage catalog smoke passed (3 original arenas, atmosphere floors)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
