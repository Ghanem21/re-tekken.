#!/usr/bin/env python3
"""Smoke: deepened match combo HIT counter + soft amber flash α ≤ ~0.34."""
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
    r"ComboPlate",
    r"combo_plate",
    r"combo_label",
    r"apply_combo_count_plate",
    r"apply_combo_count_label",
    r"format_combo_count",
    r"_note_combo_hit",
    r"_tick_combo_counter",
    r"_refresh_combo_counter",
    r"_trigger_combo_count_flash",
    r"_tick_combo_count_flash",
    r"_apply_combo_count_flash_visual",
    r"combo_count_flash_alpha",
    r"COMBO_COUNT_FLASH_ALPHA",
    r"COMBO_COUNT_FLASH_HOLD",
    r"COMBO_COUNT_FLASH_DECAY",
]

TSCN_MARKERS = [
    r'name="ComboPlate"',
    r'name="ComboLabel"',
    r"font_size = 40",
    r"outline_size = 10",
]

STYLE_MARKERS = [
    r"COMBO_COUNT_SIZE",
    r"COMBO_COUNT_OUTLINE",
    r"COMBO_COUNT_FG",
    r"COMBO_COUNT_PLATE_MIN",
    r"COMBO_COUNT_PLATE",
    r"COMBO_COUNT_FLASH_ALPHA",
    r"COMBO_COUNT_FLASH_ALPHA_MAX",
    r"COMBO_COUNT_FLASH_HOLD",
    r"COMBO_COUNT_FLASH_DECAY",
    r"COMBO_COUNT_SHOW_MIN",
    r"format_combo_count",
    r"apply_combo_count_plate",
    r"apply_combo_count_label",
    r"combo_count_flash_alpha",
    r"%d HITS",
    # Shared floors stay co-present when combo deepen touches hud_style.
    r"MODE_TILE_MIN",
    r"MODE_HINT_PLATE_MIN",
    r"LAUNCH_FLASH_ALPHA",
    r"JUGGLE_FLASH_ALPHA",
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

    m = re.search(r"COMBO_COUNT_SIZE\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 40:
        errors.append("hud_style.gd: COMBO_COUNT_SIZE must be >= 40")
    m = re.search(r"COMBO_COUNT_OUTLINE\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 10:
        errors.append("hud_style.gd: COMBO_COUNT_OUTLINE must be >= 10")
    m = re.search(r"COMBO_COUNT_SHOW_MIN\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 2:
        errors.append("hud_style.gd: COMBO_COUNT_SHOW_MIN must be >= 2")
    m = re.search(r"COMBO_COUNT_PLATE_MIN\s*:=\s*Vector2\(([0-9.]+),\s*([0-9.]+)\)", style)
    if m is None or float(m.group(1)) < 248.0 or float(m.group(2)) < 72.0:
        errors.append("hud_style.gd: COMBO_COUNT_PLATE_MIN must be at least 248x72")
    alpha_m = re.search(
        r"COMBO_COUNT_PLATE\s*:=\s*Color\(\s*[0-9.]+,\s*[0-9.]+,\s*[0-9.]+,\s*([0-9.]+)\s*\)",
        style,
    )
    if alpha_m is None or float(alpha_m.group(1)) < 0.86:
        errors.append("hud_style.gd: COMBO_COUNT_PLATE alpha must be >= 0.86")

    floors = {
        "COMBO_COUNT_FLASH_ALPHA": (0.3, 0.34),
        "COMBO_COUNT_FLASH_ALPHA_MAX": (0.3, 0.34),
        "COMBO_COUNT_FLASH_HOLD": (0.16, 0.28),
        "COMBO_COUNT_FLASH_DECAY": (0.12, 0.25),
    }
    for key, (lo, hi) in floors.items():
        m = re.search(rf"{key}\s*:=\s*([0-9.]+)", style)
        if m is None:
            errors.append(f"{key} missing numeric floor")
            continue
        val = float(m.group(1))
        if val < lo or val > hi + 1e-6:
            errors.append(f"{key}={val} outside deepened phone band [{lo}, {hi}]")

    for key in ("COMBO_COUNT_FLASH_ALPHA", "COMBO_COUNT_FLASH_ALPHA_MAX"):
        m = re.search(rf"{key}\s*:=\s*([0-9.]+)", style)
        if m is None or float(m.group(1)) > 0.34 + 1e-6:
            errors.append(f"{key} must be <= 0.34 (no wash)")

    if "minf(a, 0.34)" not in gd and "minf(_combo_flash_alpha, HudStyle.COMBO_COUNT_FLASH_ALPHA_MAX)" not in gd:
        errors.append("match_hud.gd must clamp combo flash α ≤ 0.34")

    blob = (gd + "\n" + tscn).lower().replace("re-tekken", "").replace("retekken", "")
    for ban in BANNED:
        if ban in blob:
            errors.append(f"banned IP string: {ban!r}")
    if "tekken" in blob:
        errors.append("banned IP token 'tekken'")

    if errors:
        print("check_combo_counter_chrome: FAIL")
        for e in errors:
            print(f" - {e}")
        return 1
    print(
        "check_combo_counter_chrome: OK "
        "(deepened HIT counter + soft flash ≤0.34; MODE + LAUNCH + JUGGLE coexist)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
