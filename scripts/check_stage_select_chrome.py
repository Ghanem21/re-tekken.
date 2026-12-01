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
    r"Vector2\(0,\s*108\)",
]

SELECT_MARKERS = [
    r"stage_select_tile\.gd",
    r"StageSelectTile",
    r"set_venue_selected",
    r"Venue:",
]


def main() -> int:
    errors: list[str] = []
    if not TILE.is_file():
        errors.append(f"missing {TILE.relative_to(ROOT)}")
    if not SELECT.is_file():
        errors.append(f"missing {SELECT.relative_to(ROOT)}")

    tile = TILE.read_text(encoding="utf-8") if TILE.is_file() else ""
    select = SELECT.read_text(encoding="utf-8") if SELECT.is_file() else ""

    for pat in TILE_MARKERS:
        if re.search(pat, tile) is None:
            errors.append(f"stage_select_tile.gd missing /{pat}/")
    for pat in SELECT_MARKERS:
        if re.search(pat, select) is None:
            errors.append(f"character_select.gd missing /{pat}/")

    # Ensure all three original venue names remain referenced somewhere in tile/select path.
    for name in ("Saltglass Pier", "Quarry Lamp Bowl", "Iris Rail Cut"):
        # Names live on StageDef resources; tile must still draw public_name.
        if "public_name" not in tile:
            errors.append("stage tile must draw StageDef.public_name")
            break

    blob = (tile + "\n" + select).lower().replace("re-tekken", "").replace("retekken", "")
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
        tile = (ROOT / "godot" / "ui" / "menus" / "stage_select_tile.gd").read_text(encoding="utf-8")
    if "for key in (" in tile:
        print(
            "stage_select_tile.gd: parenthesized tuple for-loop breaks Godot 4.3 parse",
            file=sys.stderr,
        )
        return 1

    print("check_stage_select_chrome: OK (3-arena venue picker chrome)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
