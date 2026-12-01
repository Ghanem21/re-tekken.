#!/usr/bin/env python3
"""Smoke: phone-readable stage select chrome + SELECT_* / THROW_* coexist floors."""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GODOT = ROOT / "godot"

STYLE = GODOT / "ui/hud/hud_style.gd"
TILE = GODOT / "ui/menus/stage_select_tile.gd"
SELECT = GODOT / "ui/menus/character_select.gd"
SELECT_TSCN = GODOT / "ui/menus/character_select.tscn"

BANNED = ("kazuya", "heihachi", "mishima", "king of iron", "devil within")

STYLE_MARKERS = [
    r"STAGE_TILE_MIN_HEIGHT",
    r"STAGE_TILE_NAME_MIN",
    r"STAGE_TILE_NAME_MAX",
    r"STAGE_TILE_TAG_MIN",
    r"STAGE_TILE_TAG_MAX",
    r"STAGE_TILE_CHIP_SIZE",
    r"STAGE_TILE_PLATE",
    r"STAGE_TITLE_SIZE",
    # Shared floors stay co-present when stage-select deepen touches hud_style.
    r"SELECT_SIDE_NAME_SIZE",
    r"SELECT_NAME_PLATE",
    r"SELECT_BIO_SIZE",
    r"THROW_LABEL_SIZE",
    r"THROW_PLATE_MIN",
    r"THROW_FLASH_ALPHA",
    r"THROW_BREAK_LABEL_SIZE",
    r"THROW_BREAK_FLASH_ALPHA",
]

TILE_MARKERS = [
    r"class_name StageSelectTile",
    r"set_venue_selected",
    r"_draw_backdrop_glyph",
    r'"pier"',
    r'"quarry"',
    r'"rail"',
    r"sky_color",
    r"floor_color",
    r"HudStyle\.STAGE_TILE_MIN_HEIGHT",
    r"HudStyle\.STAGE_TILE_NAME_MIN",
    r"HudStyle\.STAGE_TILE_PLATE",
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
    r"HudStyle\.STAGE_TITLE_SIZE",
]


def main() -> int:
    errors: list[str] = []
    for path in (STYLE, TILE, SELECT, SELECT_TSCN):
        if not path.is_file():
            errors.append(f"missing {path.relative_to(ROOT)}")

    style = STYLE.read_text(encoding="utf-8") if STYLE.is_file() else ""
    tile = TILE.read_text(encoding="utf-8") if TILE.is_file() else ""
    select = SELECT.read_text(encoding="utf-8") if SELECT.is_file() else ""
    tscn = SELECT_TSCN.read_text(encoding="utf-8") if SELECT_TSCN.is_file() else ""

    for pat in STYLE_MARKERS:
        if re.search(pat, style) is None:
            errors.append(f"hud_style.gd missing /{pat}/")
    for pat in TILE_MARKERS:
        if re.search(pat, tile) is None:
            errors.append(f"stage_select_tile.gd missing /{pat}/")
    for pat in SELECT_MARKERS:
        if re.search(pat, select) is None:
            errors.append(f"character_select.gd missing /{pat}/")

    m = re.search(r"STAGE_TILE_MIN_HEIGHT\s*:=\s*([0-9.]+)", style)
    if m is None or float(m.group(1)) < 144.0:
        errors.append("hud_style.gd: STAGE_TILE_MIN_HEIGHT must be >= 144")
    m = re.search(r"STAGE_TILE_NAME_MIN\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 24:
        errors.append("hud_style.gd: STAGE_TILE_NAME_MIN must be >= 24")
    m = re.search(r"STAGE_TILE_NAME_MAX\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 28:
        errors.append("hud_style.gd: STAGE_TILE_NAME_MAX must be >= 28")
    m = re.search(r"STAGE_TILE_TAG_MIN\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 16:
        errors.append("hud_style.gd: STAGE_TILE_TAG_MIN must be >= 16")
    m = re.search(r"STAGE_TILE_CHIP_SIZE\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 14:
        errors.append("hud_style.gd: STAGE_TILE_CHIP_SIZE must be >= 14")
    m = re.search(r"STAGE_TITLE_SIZE\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 24:
        errors.append("hud_style.gd: STAGE_TITLE_SIZE must be >= 24")
    alpha = re.search(
        r"STAGE_TILE_PLATE\s*:=\s*Color\(\s*[0-9.]+,\s*[0-9.]+,\s*[0-9.]+,\s*([0-9.]+)\s*\)",
        style,
    )
    if alpha is None or float(alpha.group(1)) < 0.86:
        errors.append("hud_style.gd: STAGE_TILE_PLATE alpha must be >= 0.86")

    # SELECT_* + THROW_* coexistence floors after #96 / #97.
    m = re.search(r"SELECT_SIDE_NAME_SIZE\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 32:
        errors.append("hud_style.gd: SELECT_SIDE_NAME_SIZE must remain >= 32 (coexist)")
    m = re.search(r"THROW_LABEL_SIZE\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 30:
        errors.append("hud_style.gd: THROW_LABEL_SIZE must remain >= 30 (coexist)")
    m = re.search(r"THROW_FLASH_ALPHA\s*:=\s*([0-9.]+)", style)
    if m is None or not (0.3 <= float(m.group(1)) <= 0.34):
        errors.append("hud_style.gd: THROW_FLASH_ALPHA must stay soft in [0.3, 0.34] (coexist)")
    m = re.search(r"THROW_BREAK_FLASH_ALPHA\s*:=\s*([0-9.]+)", style)
    if m is None or not (0.3 <= float(m.group(1)) <= 0.34):
        errors.append(
            "hud_style.gd: THROW_BREAK_FLASH_ALPHA must stay soft in [0.3, 0.34] (coexist)"
        )

    if 'name="StageTitle"' not in tscn:
        errors.append("character_select.tscn missing StageTitle")
    if "font_size = 24" not in tscn:
        errors.append("character_select.tscn StageTitle/heading should be >= 24")

    # Ensure all three original venue names remain referenced somewhere in tile/select path.
    if "public_name" not in tile:
        errors.append("stage tile must draw StageDef.public_name")

    if "for key in (" in tile:
        errors.append("stage_select_tile.gd: parenthesized tuple for-loop breaks Godot 4.3 parse")

    blob = (style + "\n" + tile + "\n" + select + "\n" + tscn).lower()
    blob = blob.replace("re-tekken", "").replace("retekken", "")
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

    print(
        "check_stage_select_chrome: OK "
        "(tile 144h/name 24/α0.86; SELECT_* + THROW_* coexist)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
