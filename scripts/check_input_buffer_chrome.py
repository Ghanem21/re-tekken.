#!/usr/bin/env python3
"""Smoke: kid-readable training input-buffer strip + WAKE/RESULT coexist."""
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
    r"font_size = 24",
    r"outline_size = 7",
    r"Color\(0\.02,\s*0\.05,\s*0\.08,\s*0\.86\)",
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
    # Shared floors stay co-present when input-buffer deepen touches hud_style.
    r"WAKE_LABEL_SIZE",
    r"WAKE_PLATE_MIN",
    r"WAKE_FLASH_ALPHA",
    r"RESULT_NAME_SIZE",
    r"RESULT_QUOTE_SIZE",
    r"RESULT_NAME_PLATE",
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
    if m is None or int(m.group(1)) < 24:
        errors.append("hud_style.gd: INPUT_BUFFER_SIZE must be >= 24")
    m = re.search(r"INPUT_BUFFER_OUTLINE\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 7:
        errors.append("hud_style.gd: INPUT_BUFFER_OUTLINE must be >= 7")
    m = re.search(r"INPUT_BUFFER_MAX_EVENTS\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) > 8 or int(m.group(1)) < 4:
        errors.append("hud_style.gd: INPUT_BUFFER_MAX_EVENTS should be 4..8 (no clutter)")
    m = re.search(r"INPUT_BUFFER_PLATE_MIN\s*:=\s*Vector2\(([0-9.]+),\s*([0-9.]+)\)", style)
    if m is None or float(m.group(1)) < 400.0 or float(m.group(2)) < 64.0:
        errors.append("hud_style.gd: INPUT_BUFFER_PLATE_MIN must be at least 400x64")
    alpha_m = re.search(
        r"INPUT_BUFFER_PLATE\s*:=\s*Color\(\s*[0-9.]+,\s*[0-9.]+,\s*[0-9.]+,\s*([0-9.]+)\s*\)",
        style,
    )
    if alpha_m is None or float(alpha_m.group(1)) < 0.86:
        errors.append("hud_style.gd: INPUT_BUFFER_PLATE alpha must be >= 0.86")

    # WAKE_* (#101) + RESULT_* (#100) coexistence floors.
    m = re.search(r"WAKE_LABEL_SIZE\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 30:
        errors.append("hud_style.gd: WAKE_LABEL_SIZE must remain >= 30 (coexist)")
    m = re.search(r"WAKE_FLASH_ALPHA\s*:=\s*([0-9.]+)", style)
    if m is None or not (0.3 <= float(m.group(1)) <= 0.34):
        errors.append("hud_style.gd: WAKE_FLASH_ALPHA must stay soft in [0.3, 0.34] (coexist)")
    wake_a = re.search(
        r"WAKE_PLATE\s*:=\s*Color\(\s*[0-9.]+,\s*[0-9.]+,\s*[0-9.]+,\s*([0-9.]+)\s*\)",
        style,
    )
    if wake_a is None or float(wake_a.group(1)) < 0.86:
        errors.append("hud_style.gd: WAKE_PLATE alpha must remain >= 0.86 (coexist)")
    m = re.search(r"RESULT_NAME_SIZE\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 28:
        errors.append("hud_style.gd: RESULT_NAME_SIZE must remain >= 28 (coexist)")
    m = re.search(r"RESULT_QUOTE_SIZE\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 22:
        errors.append("hud_style.gd: RESULT_QUOTE_SIZE must remain >= 22 (coexist)")
    result_a = re.search(
        r"RESULT_NAME_PLATE\s*:=\s*Color\(\s*[0-9.]+,\s*[0-9.]+,\s*[0-9.]+,\s*([0-9.]+)\s*\)",
        style,
    )
    if result_a is None or float(result_a.group(1)) < 0.86:
        errors.append("hud_style.gd: RESULT_NAME_PLATE alpha must remain >= 0.86 (coexist)")

    # No arrow-glyph clutter on the training strip.
    if "→" in style or "↗" in style or "↓+" in style:
        errors.append("hud_style.gd input buffer should avoid arrow-glyph clutter")

    blob = (gd + "\n" + tscn + "\n" + style).lower()
    blob = blob.replace("re-tekken", "").replace("retekken", "")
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
    print(
        "check_input_buffer_chrome: OK "
        "(input 24/64h α0.86; WAKE_* + RESULT_* coexist)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
