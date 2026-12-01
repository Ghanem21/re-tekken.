#!/usr/bin/env python3
"""Smoke: light idle/focus motion on character select portraits."""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GODOT = ROOT / "godot"
PORTRAIT = GODOT / "ui/menus/character_portrait_stub.gd"
CELL = GODOT / "ui/menus/character_select_cell.gd"
SELECT = GODOT / "ui/menus/character_select.gd"

BANNED = ("kazuya", "heihachi", "mishima")

PORTRAIT_MARKERS = [
    r"var focused",
    r"func set_focused",
    r"_focus_pulse",
    r"func _idle_sway",
    r"func _draw_focus_halo",
    r"func _draw_ground_shadow",
    r"_focus_pulse",
]

CELL_MARKERS = [
    r"set_focused",
    r"mouse_entered",
    r"focus_entered",
    r"_sync_focus_from_state",
]


def main() -> int:
    errors: list[str] = []
    for path in (PORTRAIT, CELL, SELECT):
        if not path.is_file():
            errors.append(f"missing {path.relative_to(ROOT)}")

    portrait = PORTRAIT.read_text(encoding="utf-8") if PORTRAIT.is_file() else ""
    cell = CELL.read_text(encoding="utf-8") if CELL.is_file() else ""
    select = SELECT.read_text(encoding="utf-8") if SELECT.is_file() else ""

    for pat in PORTRAIT_MARKERS:
        if re.search(pat, portrait) is None:
            errors.append(f"character_portrait_stub.gd missing /{pat}/")
    for pat in CELL_MARKERS:
        if re.search(pat, cell) is None:
            errors.append(f"character_select_cell.gd missing /{pat}/")
    if "set_focused" not in select:
        errors.append("character_select.gd should focus side portraits when locked")

    blob = "\n".join([portrait, cell, select]).lower().replace("re-tekken", "")
    for ban in BANNED:
        if ban in blob:
            errors.append(f"banned IP string: {ban!r}")
    if re.search(r"(?<!re-)tekken", blob):
        errors.append("banned IP token 'tekken'")

    if errors:
        print("check_select_portrait_motion: FAIL")
        for e in errors:
            print(f" - {e}")
        return 1
    print("check_select_portrait_motion: OK (idle/focus motion)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
