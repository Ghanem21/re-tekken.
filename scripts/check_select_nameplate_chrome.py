#!/usr/bin/env python3
"""Smoke: kid-readable select name/bio plates via HudStyle floors (no card clutter)."""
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

BANNED = ("kazuya", "heihachi", "mishima", "jin kazama", "nina williams")

STYLE_MARKERS = [
    r"SELECT_NAME_MIN",
    r"SELECT_NAME_MAX",
    r"SELECT_SIDE_NAME_SIZE",
    r"SELECT_BIO_SIZE",
    r"SELECT_NAME_PLATE",
    r"SELECT_BIO_FG",
    r"apply_select_side_name",
    r"apply_select_bio",
    r"apply_select_name_plate",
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
    r"font_size = 28",
    r"font_size = 18",
]


def main() -> int:
    errors: list[str] = []
    for path in (STYLE, PORTRAIT, SELECT, SELECT_SCENE):
        if not path.is_file():
            errors.append(f"missing {path.relative_to(ROOT)}")

    style = STYLE.read_text(encoding="utf-8") if STYLE.is_file() else ""
    portrait = PORTRAIT.read_text(encoding="utf-8") if PORTRAIT.is_file() else ""
    select = SELECT.read_text(encoding="utf-8") if SELECT.is_file() else ""
    scene = SELECT_SCENE.read_text(encoding="utf-8") if SELECT_SCENE.is_file() else ""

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
    if m is None or int(m.group(1)) < 16:
        errors.append("hud_style.gd: SELECT_NAME_MIN must be >= 16")
    m = re.search(r"SELECT_SIDE_NAME_SIZE\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 28:
        errors.append("hud_style.gd: SELECT_SIDE_NAME_SIZE must be >= 28")
    m = re.search(r"SELECT_BIO_SIZE\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 18:
        errors.append("hud_style.gd: SELECT_BIO_SIZE must be >= 18")

    # No card-y StyleBox panels for name plates — quiet wash only.
    if "StyleBoxFlat" in portrait and "name_plate" in portrait.lower():
        errors.append("portrait name plate should stay a quiet rect, not StyleBox card chrome")

    blob = (style + "\n" + portrait + "\n" + select + "\n" + scene).lower()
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
    print("check_select_nameplate_chrome: OK (select name/bio plate floors)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
