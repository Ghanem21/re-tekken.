#!/usr/bin/env python3
"""Smoke: kid-readable training input-buffer / command-history strip."""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GODOT = ROOT / "godot"
HUD_GD = GODOT / "ui/hud/match_hud.gd"
HUD_TSCN = GODOT / "ui/hud/match_hud.tscn"
HUD_STYLE = GODOT / "ui/hud/hud_style.gd"

BANNED = ("kazuya", "heihachi", "mishima", "jin kazama", "nina williams")

GD_MARKERS = [
    r"InputBufferPlate",
    r"input_buffer_plate",
    r"input_buffer_label",
    r"apply_input_buffer_plate",
    r"apply_input_buffer_label",
    r"format_input_buffer_line",
    r"input_edge_labels",
    r"_refresh_input_buffer_strip",
    r"_set_input_buffer_visible",
    r"get_buffer\(0\)",
]

TSCN_MARKERS = [
    r'name="InputBufferPlate"',
    r'name="InputBufferLabel"',
    r"font_size = 22",
]

STYLE_MARKERS = [
    r"INPUT_BUFFER_SIZE",
    r"INPUT_BUFFER_OUTLINE",
    r"INPUT_BUFFER_FG",
    r"INPUT_BUFFER_PLATE_MIN",
    r"INPUT_BUFFER_PLATE",
    r"INPUT_BUFFER_MAX_EVENTS",
    r"INPUT_BUFFER_IDLE",
    r"input_edge_labels",
    r"format_input_buffer_line",
    r"apply_input_buffer_plate",
    r"apply_input_buffer_label",
]


def main() -> int:
    errors: list[str] = []
    for path in (HUD_GD, HUD_TSCN, HUD_STYLE):
        if not path.is_file():
            errors.append(f"missing {path.relative_to(ROOT)}")

    gd = HUD_GD.read_text(encoding="utf-8") if HUD_GD.is_file() else ""
    tscn = HUD_TSCN.read_text(encoding="utf-8") if HUD_TSCN.is_file() else ""
    style = HUD_STYLE.read_text(encoding="utf-8") if HUD_STYLE.is_file() else ""

    for pat in GD_MARKERS:
        if re.search(pat, gd) is None:
            errors.append(f"match_hud.gd missing /{pat}/")
    for pat in TSCN_MARKERS:
        if re.search(pat, tscn) is None:
            errors.append(f"match_hud.tscn missing /{pat}/")
    for pat in STYLE_MARKERS:
        if re.search(pat, style) is None:
            errors.append(f"hud_style.gd missing /{pat}/")

    m = re.search(r"INPUT_BUFFER_SIZE\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 22:
        errors.append("hud_style.gd: INPUT_BUFFER_SIZE must be >= 22")
    m = re.search(r"INPUT_BUFFER_OUTLINE\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 6:
        errors.append("hud_style.gd: INPUT_BUFFER_OUTLINE must be >= 6")
    m = re.search(r"INPUT_BUFFER_MAX_EVENTS\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) > 8 or int(m.group(1)) < 4:
        errors.append("hud_style.gd: INPUT_BUFFER_MAX_EVENTS should be 4..8 (no clutter)")
    m = re.search(r"INPUT_BUFFER_PLATE_MIN\s*:=\s*Vector2\(([0-9.]+),\s*([0-9.]+)\)", style)
    if m is None or float(m.group(1)) < 360.0 or float(m.group(2)) < 48.0:
        errors.append("hud_style.gd: INPUT_BUFFER_PLATE_MIN must be at least 360x48")
    alpha_m = re.search(
        r"INPUT_BUFFER_PLATE\s*:=\s*Color\(\s*[0-9.]+,\s*[0-9.]+,\s*[0-9.]+,\s*([0-9.]+)\s*\)",
        style,
    )
    if alpha_m is None or float(alpha_m.group(1)) < 0.8:
        errors.append("hud_style.gd: INPUT_BUFFER_PLATE alpha must be >= 0.8")

    # No arrow-glyph clutter on the training strip.
    if "→" in style or "↗" in style or "↓+" in style:
        errors.append("hud_style.gd input buffer should avoid arrow-glyph clutter")

    blob = (gd + "\n" + tscn).lower().replace("re-tekken", "").replace("retekken", "")
    for ban in BANNED:
        if ban in blob:
            errors.append(f"banned IP string: {ban!r}")
    if "tekken" in blob:
        errors.append("banned IP token 'tekken'")

    if errors:
        print("check_input_buffer_chrome: FAIL")
        for e in errors:
            print(f" - {e}")
        return 1
    print("check_input_buffer_chrome: OK (training input-buffer readability)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
