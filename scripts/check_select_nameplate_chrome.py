#!/usr/bin/env python3
"""Smoke: select name min deepen + BUTTON_SIZE / BLOCK_PUNCH_FOV coexist."""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GODOT = ROOT / "godot"
STYLE = GODOT / "ui/hud/hud_style.gd"
PORTRAIT = GODOT / "ui/menus/character_portrait_stub.gd"
SELECT = GODOT / "ui/menus/character_select.gd"
SELECT_SCENE = GODOT / "ui/menus/character_select.tscn"
FIGHT_CAM = GODOT / "stages/fight_camera.gd"

BANNED = ("kazuya", "heihachi", "mishima", "jin kazama", "nina williams")

STYLE_MARKERS = [
    r"SELECT_NAME_MIN",
    r"SELECT_NAME_MAX",
    r"SELECT_SIDE_NAME_SIZE",
    r"SELECT_BIO_SIZE",
    r"SELECT_BIO_OUTLINE",
    r"SELECT_NAME_PLATE",
    r"SELECT_CELL_MIN",
    r"SELECT_SIDE_MIN",
    r"SELECT_BIO_FG",
    r"apply_select_side_name",
    r"apply_select_bio",
    r"apply_select_name_plate",
    # Shared floors stay co-present when select name min deepen touches hud_style.
    r"BUTTON_SIZE",
    r"SETUP_CTA_OUTLINE",
    r"SELECT_BIO_SIZE",
]

PORTRAIT_MARKERS = [
    r"_draw_name_plate",
    r"SELECT_NAME_PLATE",
    r"SELECT_NAME_PLATE_EDGE",
    r"SELECT_BIO_FG",
    r"SELECT_NAME_MIN",
]

SELECT_MARKERS = [
    r"apply_select_side_name",
    r"apply_select_bio",
    r"Pick a fighter",
    r"READY ·",
]

TSCN_MARKERS = [
    r'name="P1Name"',
    r'name="P2Name"',
    r'name="P1Meta"',
    r'name="P2Meta"',
    r"Vector2\(240,\s*300\)",
    r"font_size = 32",
    r"font_size = 22",
]


def main() -> int:
    errors: list[str] = []
    for path in (STYLE, PORTRAIT, SELECT, SELECT_SCENE, FIGHT_CAM):
        if not path.is_file():
            errors.append(f"missing {path.relative_to(ROOT)}")

    style = STYLE.read_text(encoding="utf-8") if STYLE.is_file() else ""
    portrait = PORTRAIT.read_text(encoding="utf-8") if PORTRAIT.is_file() else ""
    select = SELECT.read_text(encoding="utf-8") if SELECT.is_file() else ""
    scene = SELECT_SCENE.read_text(encoding="utf-8") if SELECT_SCENE.is_file() else ""
    cam = FIGHT_CAM.read_text(encoding="utf-8") if FIGHT_CAM.is_file() else ""

    for pat in STYLE_MARKERS:
        if re.search(pat, style) is None:
            errors.append(f"hud_style.gd missing /{pat}/")
    for pat in PORTRAIT_MARKERS:
        if re.search(pat, portrait) is None:
            errors.append(f"character_portrait_stub.gd missing /{pat}/")
    for pat in SELECT_MARKERS:
        if re.search(pat, select) is None:
            errors.append(f"character_select.gd missing /{pat}/")
    for pat in TSCN_MARKERS:
        if re.search(pat, scene) is None:
            errors.append(f"character_select.tscn missing /{pat}/")

    m = re.search(r"SELECT_NAME_MIN\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 20:
        errors.append("hud_style.gd: SELECT_NAME_MIN must be >= 20")
    m = re.search(r"SELECT_SIDE_NAME_SIZE\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 32:
        errors.append("hud_style.gd: SELECT_SIDE_NAME_SIZE must be >= 32")
    m = re.search(r"SELECT_BIO_SIZE\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 22:
        errors.append("hud_style.gd: SELECT_BIO_SIZE must be >= 22")
    m = re.search(r"SELECT_BIO_OUTLINE\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 7:
        errors.append("hud_style.gd: SELECT_BIO_OUTLINE must be >= 7")
    m = re.search(r"SELECT_CELL_MIN\s*:=\s*Vector2\(([0-9.]+),\s*([0-9.]+)\)", style)
    if m is None or float(m.group(1)) < 148.0 or float(m.group(2)) < 176.0:
        errors.append("hud_style.gd: SELECT_CELL_MIN must be at least 148x176")
    m = re.search(r"SELECT_SIDE_MIN\s*:=\s*Vector2\(([0-9.]+),\s*([0-9.]+)\)", style)
    if m is None or float(m.group(1)) < 240.0 or float(m.group(2)) < 300.0:
        errors.append("hud_style.gd: SELECT_SIDE_MIN must be at least 240x300")
    alpha = re.search(
        r"SELECT_NAME_PLATE\s*:=\s*Color\(\s*[0-9.]+,\s*[0-9.]+,\s*[0-9.]+,\s*([0-9.]+)\s*\)",
        style,
    )
    if alpha is None or float(alpha.group(1)) < 0.86:
        errors.append("hud_style.gd: SELECT_NAME_PLATE alpha must be >= 0.86")
    edge_a = re.search(
        r"SELECT_NAME_PLATE_EDGE\s*:=\s*Color\(\s*[0-9.]+,\s*[0-9.]+,\s*[0-9.]+,\s*([0-9.]+)\s*\)",
        style,
    )
    if edge_a is None or float(edge_a.group(1)) < 0.55:
        errors.append("hud_style.gd: SELECT_NAME_PLATE_EDGE alpha must be >= 0.55")
    if edge_a is not None and float(edge_a.group(1)) > 0.86:
        errors.append("hud_style.gd: SELECT_NAME_PLATE_EDGE alpha must stay under soft-wash ≤0.86")
    # #145 BAR_BORDER + #144 BAR_BORDER_WIDTH coexistence floors.
    bar_a = re.search(
        r"BAR_BORDER\s*:=\s*Color\(\s*[0-9.]+,\s*[0-9.]+,\s*[0-9.]+,\s*([0-9.]+)\s*\)",
        style,
    )
    if bar_a is None or float(bar_a.group(1)) < 0.55:
        errors.append("hud_style.gd: BAR_BORDER alpha must remain >= 0.55 (coexist)")
    m = re.search(r"BAR_BORDER_WIDTH\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 4:
        errors.append("hud_style.gd: BAR_BORDER_WIDTH must remain >= 4 (coexist)")

    # Scene mirror: P1Meta / P2Meta ship at deepened bio floor.
    for node in ("P1Meta", "P2Meta"):
        block = re.search(
            rf'\[node name="{node}"[^\]]*\].*?(?=\n\[node |\Z)',
            scene,
            re.S,
        )
        if block is None:
            errors.append(f"character_select.tscn: {node} block missing")
            continue
        fs = re.search(r"font_size\s*=\s*(\d+)", block.group(0))
        if fs is None or int(fs.group(1)) < 22:
            errors.append(f"character_select.tscn: {node} font_size must be >= 22")

    # #132 BUTTON_SIZE + #131 BLOCK_PUNCH_FOV coexistence floors.
    m = re.search(r"BUTTON_SIZE\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 20:
        errors.append("hud_style.gd: BUTTON_SIZE must remain >= 20 (coexist)")
    m = re.search(r"BLOCK_PUNCH_FOV\s*:=\s*([0-9.]+)", cam)
    if m is None or abs(float(m.group(1)) - 1.0) > 1e-6:
        errors.append("fight_camera.gd: BLOCK_PUNCH_FOV must remain 1.0 (coexist)")

    # No card-y StyleBox panels for name plates — quiet wash only.
    if "StyleBoxFlat" in portrait and "name_plate" in portrait.lower():
        errors.append("portrait name plate should stay a quiet rect, not StyleBox card chrome")

    blob = (style + "\n" + portrait + "\n" + select + "\n" + scene + "\n" + cam).lower()
    blob = blob.replace("re-tekken", "").replace("retekken", "")
    for ban in BANNED:
        if ban in blob:
            errors.append(f"banned IP string: {ban!r}")
    if "tekken" in blob:
        errors.append("banned IP token 'tekken'")

    if errors:
        print("check_select_nameplate_chrome: FAIL")
        for e in errors:
            print(f" - {e}")
        return 1
    print(
        "check_select_nameplate_chrome: OK "
        "(SELECT_NAME_PLATE_EDGE α0.55; BAR_BORDER α0.55 + BAR_BORDER_WIDTH 4 coexist)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
