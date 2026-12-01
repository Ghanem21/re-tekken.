#!/usr/bin/env python3
"""Smoke: phone-readable stage select chrome for the 3 Circuit arenas."""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GODOT = ROOT / "godot"

TILE = GODOT / "ui/menus/stage_select_tile.gd"
SELECT = GODOT / "ui/menus/character_select.gd"
SELECT_TSCN = GODOT / "ui/menus/character_select.tscn"

BANNED = ("kazuya", "heihachi", "mishima", "king of iron", "devil within")

TILE_MARKERS = [
    r"class_name StageSelectTile",
    r"set_venue_selected",
    r"_draw_backdrop_glyph",
    r'"pier"',
    r'"quarry"',
    r'"rail"',
    r"sky_color",
    r"floor_color",
    r"TILE_MIN_HEIGHT",
    r"NAME_SIZE_MIN",
    r"_focused",
    r"focus_entered",
    r"SELECTED",
]

SELECT_MARKERS = [
    r"stage_select_tile\.gd",
    r"StageSelectTile",
    r"set_venue_selected",
    r"Venue:",
    r"_style_stage_heading",
    r"_style_stage_hint_label",
]


def main() -> int:
    errors: list[str] = []
    for path in (TILE, SELECT, SELECT_TSCN):
        if not path.is_file():
            errors.append(f"missing {path.relative_to(ROOT)}")

    tile = TILE.read_text(encoding="utf-8") if TILE.is_file() else ""
    select = SELECT.read_text(encoding="utf-8") if SELECT.is_file() else ""
    tscn = SELECT_TSCN.read_text(encoding="utf-8") if SELECT_TSCN.is_file() else ""

    for pat in TILE_MARKERS:
        if re.search(pat, tile) is None:
            errors.append(f"stage_select_tile.gd missing /{pat}/")
    for pat in SELECT_MARKERS:
        if re.search(pat, select) is None:
            errors.append(f"character_select.gd missing /{pat}/")

    m = re.search(r"TILE_MIN_HEIGHT\s*:=\s*([0-9.]+)", tile)
    if m is None or float(m.group(1)) < 128.0:
        errors.append("stage_select_tile.gd: TILE_MIN_HEIGHT must be >= 128")
    m = re.search(r"NAME_SIZE_MIN\s*:=\s*(\d+)", tile)
    if m is None or int(m.group(1)) < 22:
        errors.append("stage_select_tile.gd: NAME_SIZE_MIN must be >= 22")

    if 'name="StageTitle"' not in tscn:
        errors.append("character_select.tscn missing StageTitle")
    if "font_size = 22" not in tscn:
        errors.append("character_select.tscn StageTitle/heading should be >= 22")

    # Ensure all three original venue names remain referenced somewhere in tile/select path.
    if "public_name" not in tile:
        errors.append("stage tile must draw StageDef.public_name")

    if "for key in (" in tile:
        errors.append("stage_select_tile.gd: parenthesized tuple for-loop breaks Godot 4.3 parse")

    blob = (tile + "\n" + select + "\n" + tscn).lower().replace("re-tekken", "").replace("retekken", "")
    for ban in BANNED:
        if ban in blob:
            errors.append(f"banned IP string: {ban!r}")
    if "tekken" in blob:
        errors.append("banned IP token 'tekken' outside working title")

    if errors:
        print("check_stage_select_chrome: FAIL")
        for e in errors:
            print(f" - {e}")
        return 1

    print("check_stage_select_chrome: OK (3-arena venue picker chrome)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
