#!/usr/bin/env python3
"""Smoke: larger select-grid tiles/labels + HudStyle focus floors, no clutter."""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GODOT = ROOT / "godot"

STYLE = GODOT / "ui/hud/hud_style.gd"
CELL = GODOT / "ui/menus/character_select_cell.gd"
PORTRAIT = GODOT / "ui/menus/character_portrait_stub.gd"
SELECT = GODOT / "ui/menus/character_select.gd"
SELECT_SCENE = GODOT / "ui/menus/character_select.tscn"

BANNED = ("kazuya", "heihachi", "mishima")


def main() -> int:
    errors: list[str] = []
    for path in (STYLE, CELL, PORTRAIT, SELECT, SELECT_SCENE):
        if not path.is_file():
            errors.append(f"missing {path.relative_to(ROOT)}")

    style = STYLE.read_text(encoding="utf-8") if STYLE.is_file() else ""
    for needle in (
        "SELECT_CELL_MIN",
        "SELECT_SIDE_MIN",
        "SELECT_NAME_MIN",
        "SELECT_NAME_MAX",
        "SELECT_SIDE_NAME_SIZE",
        "SELECT_FOCUS_BORDER",
        "SELECT_GRID_SEP",
        "SELECT_FOCUS_HALO",
        "apply_select_cell",
        "apply_select_side_name",
    ):
        if needle not in style:
            errors.append(f"hud_style.gd missing {needle}")
    m = re.search(r"SELECT_CELL_MIN\s*:=\s*Vector2\((\d+),\s*(\d+)\)", style)
    if m is None or int(m.group(1)) < 140 or int(m.group(2)) < 168:
        errors.append("hud_style.gd: SELECT_CELL_MIN must be >= 140x168")
    m = re.search(r"SELECT_SIDE_MIN\s*:=\s*Vector2\((\d+),\s*(\d+)\)", style)
    if m is None or int(m.group(1)) < 228 or int(m.group(2)) < 288:
        errors.append("hud_style.gd: SELECT_SIDE_MIN must be >= 228x288")
    m = re.search(r"SELECT_NAME_MIN\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 20:
        errors.append("hud_style.gd: SELECT_NAME_MIN must be >= 20")
    m = re.search(r"SELECT_SIDE_NAME_SIZE\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 28:
        errors.append("hud_style.gd: SELECT_SIDE_NAME_SIZE must be >= 28")
    m = re.search(r"SELECT_FOCUS_BORDER\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 5:
        errors.append("hud_style.gd: SELECT_FOCUS_BORDER must be >= 5")
    m = re.search(r"SELECT_FOCUS_HALO\s*:=\s*([0-9.]+)", style)
    if m is None or float(m.group(1)) < 3.2:
        errors.append("hud_style.gd: SELECT_FOCUS_HALO must be >= 3.2")
    m = re.search(r"SELECT_GRID_SEP\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 10:
        errors.append("hud_style.gd: SELECT_GRID_SEP must be >= 10")
    # #141 MATCH_NAME_PLATE_BORDER + #140 STAGE_OUTLINE coexistence floors.
    name_a = re.search(
        r"MATCH_NAME_PLATE_BORDER\s*:=\s*Color\(\s*[0-9.]+,\s*[0-9.]+,\s*[0-9.]+,\s*([0-9.]+)\s*\)",
        style,
    )
    if name_a is None or float(name_a.group(1)) < 0.42:
        errors.append("hud_style.gd: MATCH_NAME_PLATE_BORDER alpha must remain >= 0.42 (coexist)")
    m = re.search(r"STAGE_OUTLINE\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 7:
        errors.append("hud_style.gd: STAGE_OUTLINE must remain >= 7 (coexist)")

    cell = CELL.read_text(encoding="utf-8") if CELL.is_file() else ""
    if "HudStyle.apply_select_cell" not in cell:
        errors.append("character_select_cell.gd should apply HudStyle.apply_select_cell")
    if "Vector2(124, 148)" in cell:
        errors.append("legacy 124x148 cell size still present")

    portrait = PORTRAIT.read_text(encoding="utf-8") if PORTRAIT.is_file() else ""
    for needle in ("HudStyle.SELECT_NAME_MIN", "HudStyle.SELECT_FOCUS_HALO", "_draw_focus_halo"):
        if needle not in portrait:
            errors.append(f"character_portrait_stub.gd missing {needle}")

    select = SELECT.read_text(encoding="utf-8") if SELECT.is_file() else ""
    for needle in (
        "_apply_select_readability",
        "HudStyle.SELECT_GRID_SEP",
        "HudStyle.apply_select_side_name",
        "HudStyle.SELECT_SIDE_MIN",
    ):
        if needle not in select:
            errors.append(f"character_select.gd missing {needle}")

    scene = SELECT_SCENE.read_text(encoding="utf-8") if SELECT_SCENE.is_file() else ""
    if "Vector2(240, 300)" not in scene:
        errors.append("character_select.tscn side portraits should be 240x300")
    if "h_separation = 10" not in scene:
        errors.append("character_select.tscn grid h_separation should be 10")

    blob = "\n".join([style, cell, portrait, select]).lower().replace("re-tekken", "")
    for ban in BANNED:
        if ban in blob:
            errors.append(f"banned IP string: {ban!r}")
    if re.search(r"(?<!re-)tekken", blob):
        errors.append("banned IP token 'tekken'")

    if errors:
        print("check_select_grid_readability: FAIL")
        for e in errors:
            print(f" - {e}")
        return 1
    print(
        "check_select_grid_readability: OK "
        "(SELECT_FOCUS_HALO 3.2; SELECT_FOCUS_BORDER 5 + MATCH_NAME_PLATE_BORDER α0.42 coexist)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
