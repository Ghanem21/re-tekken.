#!/usr/bin/env python3
"""Smoke: kid-readable results win-quote nameplate + STAGE_TILE/DANGER coexist."""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GODOT = ROOT / "godot"
WIN = GODOT / "training/win_quote.gd"
CHAR = GODOT / "combat/character_def.gd"
HUD_GD = GODOT / "ui/hud/match_hud.gd"
HUD_TSCN = GODOT / "ui/hud/match_hud.tscn"
HUD_STYLE = GODOT / "ui/hud/hud_style.gd"

BANNED = ("kazuya", "heihachi", "mishima", "jin kazama", "nina williams")

WIN_MARKERS = [
    r"class_name WinQuote",
    r"nameplate_for",
    r"quote_for",
    r"DRAW_NAME",
    r"keeps the Cup",
    r"takes the Circuit",
]

CHAR_MARKERS = [
    r"win_quote",
]

GD_MARKERS = [
    r"ResultsNamePlate",
    r"ResultsName",
    r"ResultsQuote",
    r"apply_results_name_plate",
    r"apply_results_name",
    r"apply_results_quote",
    r"WinQuote.nameplate_for",
    r"WinQuote.quote_for",
    r"_show_results_nameplate",
]

TSCN_MARKERS = [
    r'name="ResultsNamePlate"',
    r'name="ResultsName"',
    r'name="ResultsQuote"',
    r"Vector2\(0,\s*96\)",
    r"font_size = 28",
    r"font_size = 22",
]

STYLE_MARKERS = [
    r"RESULT_NAME_SIZE",
    r"RESULT_QUOTE_SIZE",
    r"RESULT_QUOTE_OUTLINE",
    r"RESULT_NAME_PLATE",
    r"RESULT_NAME_PLATE_BORDER",
    r"RESULT_NAME_PLATE_MIN",
    r"apply_results_name",
    r"apply_results_quote",
    r"apply_results_name_plate",
    # Shared floors stay co-present when results nameplate touches hud_style.
    r"STAGE_TILE_MIN_HEIGHT",
    r"STAGE_TILE_NAME_MIN",
    r"STAGE_TILE_PLATE",
    r"DANGER_LABEL_SIZE",
    r"DANGER_PLATE_MIN",
    r"DANGER_FLASH_ALPHA",
]


def main() -> int:
    errors: list[str] = []
    for path in (WIN, CHAR, HUD_GD, HUD_TSCN, HUD_STYLE):
        if not path.is_file():
            errors.append(f"missing {path.relative_to(ROOT)}")

    win = WIN.read_text(encoding="utf-8") if WIN.is_file() else ""
    char = CHAR.read_text(encoding="utf-8") if CHAR.is_file() else ""
    gd = HUD_GD.read_text(encoding="utf-8") if HUD_GD.is_file() else ""
    tscn = HUD_TSCN.read_text(encoding="utf-8") if HUD_TSCN.is_file() else ""
    style = HUD_STYLE.read_text(encoding="utf-8") if HUD_STYLE.is_file() else ""

    for pat in WIN_MARKERS:
        if re.search(pat, win) is None:
            errors.append(f"win_quote.gd missing /{pat}/")
    for pat in CHAR_MARKERS:
        if re.search(pat, char) is None:
            errors.append(f"character_def.gd missing /{pat}/")
    for pat in GD_MARKERS:
        if re.search(pat, gd) is None:
            errors.append(f"match_hud.gd missing /{pat}/")
    for pat in TSCN_MARKERS:
        if re.search(pat, tscn) is None:
            errors.append(f"match_hud.tscn missing /{pat}/")
    for pat in STYLE_MARKERS:
        if re.search(pat, style) is None:
            errors.append(f"hud_style.gd missing /{pat}/")

    m = re.search(r"RESULT_NAME_SIZE\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 28:
        errors.append("hud_style.gd: RESULT_NAME_SIZE must be >= 28")
    m = re.search(r"RESULT_QUOTE_SIZE\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 22:
        errors.append("hud_style.gd: RESULT_QUOTE_SIZE must be >= 22")
    m = re.search(r"RESULT_QUOTE_OUTLINE\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 7:
        errors.append("hud_style.gd: RESULT_QUOTE_OUTLINE must be >= 7")
    m = re.search(r"RESULT_NAME_PLATE_MIN\s*:=\s*Vector2\(([0-9.]+),\s*([0-9.]+)\)", style)
    if m is None or float(m.group(2)) < 96.0:
        errors.append("hud_style.gd: RESULT_NAME_PLATE_MIN height must be >= 96")
    alpha = re.search(
        r"RESULT_NAME_PLATE\s*:=\s*Color\(\s*[0-9.]+,\s*[0-9.]+,\s*[0-9.]+,\s*([0-9.]+)\s*\)",
        style,
    )
    if alpha is None or float(alpha.group(1)) < 0.86:
        errors.append("hud_style.gd: RESULT_NAME_PLATE alpha must be >= 0.86")
    border_a = re.search(
        r"RESULT_NAME_PLATE_BORDER\s*:=\s*Color\(\s*[0-9.]+,\s*[0-9.]+,\s*[0-9.]+,\s*([0-9.]+)\s*\)",
        style,
    )
    if border_a is None or float(border_a.group(1)) < 0.55:
        errors.append("hud_style.gd: RESULT_NAME_PLATE_BORDER alpha must be >= 0.55")
    if border_a is not None and float(border_a.group(1)) > 0.86:
        errors.append(
            "hud_style.gd: RESULT_NAME_PLATE_BORDER alpha must stay under soft-wash ≤0.86"
        )
    # #146 SELECT_NAME_PLATE_EDGE + #145 BAR_BORDER coexistence floors.
    edge_a = re.search(
        r"SELECT_NAME_PLATE_EDGE\s*:=\s*Color\(\s*[0-9.]+,\s*[0-9.]+,\s*[0-9.]+,\s*([0-9.]+)\s*\)",
        style,
    )
    if edge_a is None or float(edge_a.group(1)) < 0.55:
        errors.append("hud_style.gd: SELECT_NAME_PLATE_EDGE alpha must remain >= 0.55 (coexist)")
    bar_a = re.search(
        r"BAR_BORDER\s*:=\s*Color\(\s*[0-9.]+,\s*[0-9.]+,\s*[0-9.]+,\s*([0-9.]+)\s*\)",
        style,
    )
    if bar_a is None or float(bar_a.group(1)) < 0.55:
        errors.append("hud_style.gd: BAR_BORDER alpha must remain >= 0.55 (coexist)")

    # STAGE_TILE_* (#98) + DANGER_* (#99) coexistence floors.
    m = re.search(r"STAGE_TILE_MIN_HEIGHT\s*:=\s*([0-9.]+)", style)
    if m is None or float(m.group(1)) < 144.0:
        errors.append("hud_style.gd: STAGE_TILE_MIN_HEIGHT must remain >= 144 (coexist)")
    m = re.search(r"STAGE_TILE_NAME_MIN\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 24:
        errors.append("hud_style.gd: STAGE_TILE_NAME_MIN must remain >= 24 (coexist)")
    stage_a = re.search(
        r"STAGE_TILE_PLATE\s*:=\s*Color\(\s*[0-9.]+,\s*[0-9.]+,\s*[0-9.]+,\s*([0-9.]+)\s*\)",
        style,
    )
    if stage_a is None or float(stage_a.group(1)) < 0.86:
        errors.append("hud_style.gd: STAGE_TILE_PLATE alpha must remain >= 0.86 (coexist)")
    m = re.search(r"DANGER_LABEL_SIZE\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 30:
        errors.append("hud_style.gd: DANGER_LABEL_SIZE must remain >= 30 (coexist)")
    m = re.search(r"DANGER_FLASH_ALPHA\s*:=\s*([0-9.]+)", style)
    if m is None or not (0.3 <= float(m.group(1)) <= 0.34):
        errors.append("hud_style.gd: DANGER_FLASH_ALPHA must stay soft in [0.3, 0.34] (coexist)")
    danger_a = re.search(
        r"DANGER_PLATE\s*:=\s*Color\(\s*[0-9.]+,\s*[0-9.]+,\s*[0-9.]+,\s*([0-9.]+)\s*\)",
        style,
    )
    if danger_a is None or float(danger_a.group(1)) < 0.86:
        errors.append("hud_style.gd: DANGER_PLATE alpha must remain >= 0.86 (coexist)")

    # Quiet plate only — no extra badge/sticker clutter on results.
    if "ResultsBadge" in gd or "ResultsBadge" in tscn:
        errors.append("results nameplate should stay one quiet plate, no badge clutter")

    blob = (win + "\n" + gd + "\n" + tscn + "\n" + style).lower()
    blob = blob.replace("re-tekken", "").replace("retekken", "")
    for ban in BANNED:
        if ban in blob:
            errors.append(f"banned IP string: {ban!r}")
    if "tekken" in blob:
        errors.append("banned IP token 'tekken'")

    if errors:
        print("check_results_nameplate_chrome: FAIL")
        for e in errors:
            print(f" - {e}")
        return 1
    print(
        "check_results_nameplate_chrome: OK "
        "(RESULT_NAME_PLATE_BORDER α0.55; SELECT_NAME_PLATE_EDGE + BAR_BORDER α0.55 coexist)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
