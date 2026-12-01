#!/usr/bin/env python3
"""Smoke: kid-readable training HUD dummy chrome (quiet plates + HudStyle floors)."""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GODOT = ROOT / "godot"
HUD_GD = GODOT / "ui/hud/match_hud.gd"
HUD_TSCN = GODOT / "ui/hud/match_hud.tscn"
HUD_STYLE = GODOT / "ui/hud/hud_style.gd"
DUMMY = GODOT / "training/training_dummy.gd"

BANNED = ("kazuya", "heihachi", "mishima", "jin kazama", "nina williams")

GD_MARKERS = [
    r"DummyPlate",
    r"DummyStatePlate",
    r"apply_dummy_cta",
    r"apply_dummy_plate",
    r"apply_dummy_state",
    r"apply_training_round",
    r"_show_dummy_chrome",
    r"_refresh_dummy_state",
    r"· Dummy",
]

TSCN_MARKERS = [
    r'name="DummyPlate"',
    r'name="DummyStatePlate"',
    r'name="DummyButton"',
    r"Vector2\(260,\s*80\)",
    r"TAP TO CYCLE",
    r"font_size = 26",
    r"font_size = 22",
]

STYLE_MARKERS = [
    r"DUMMY_CTA_MIN",
    r"DUMMY_CTA_FONT",
    r"DUMMY_CTA_OUTLINE",
    r"DUMMY_PLATE",
    r"DUMMY_PLATE_MIN",
    r"DUMMY_FILL",
    r"DUMMY_STATE_SIZE",
    r"DUMMY_STATE_PLATE",
    r"DUMMY_STATE_PLATE_MIN",
    r"COMBO_HINT_PLATE_MIN",
    r"COMBO_HINT_PLATE",
    r"TRAIN_ROUND_FG",
    r"apply_dummy_cta",
    r"apply_dummy_plate",
    r"apply_dummy_state_plate",
    r"apply_combo_hint_plate",
    r"apply_training_round",
    # Shared floors stay co-present when training HUD touches hud_style.
    r"MODE_HINT_SIZE",
    r"THROW_BREAK_FLASH_ALPHA",
    r"PERFECT_FLASH_ALPHA",
    r"PERFECT_PLATE",
]

DUMMY_MARKERS = [
    r"TAP TO CYCLE",
    r"hud_state_detail",
    r"Stand Still",
    r"Block High",
    r"Block Low",
    r"hud_button_text",
]


def main() -> int:
    errors: list[str] = []
    for path in (HUD_GD, HUD_TSCN, HUD_STYLE, DUMMY):
        if not path.is_file():
            errors.append(f"missing {path.relative_to(ROOT)}")

    gd = HUD_GD.read_text(encoding="utf-8") if HUD_GD.is_file() else ""
    tscn = HUD_TSCN.read_text(encoding="utf-8") if HUD_TSCN.is_file() else ""
    style = HUD_STYLE.read_text(encoding="utf-8") if HUD_STYLE.is_file() else ""
    dummy = DUMMY.read_text(encoding="utf-8") if DUMMY.is_file() else ""

    for pat in GD_MARKERS:
        if re.search(pat, gd) is None:
            errors.append(f"match_hud.gd missing /{pat}/")
    for pat in TSCN_MARKERS:
        if re.search(pat, tscn) is None:
            errors.append(f"match_hud.tscn missing /{pat}/")
    for pat in STYLE_MARKERS:
        if re.search(pat, style) is None:
            errors.append(f"hud_style.gd missing /{pat}/")
    for pat in DUMMY_MARKERS:
        if re.search(pat, dummy) is None:
            errors.append(f"training_dummy.gd missing /{pat}/")

    m = re.search(r"DUMMY_CTA_MIN\s*:=\s*Vector2\(([0-9.]+),\s*([0-9.]+)\)", style)
    if m is None or float(m.group(1)) < 260.0 or float(m.group(2)) < 80.0:
        errors.append("hud_style.gd: DUMMY_CTA_MIN must be at least 260x80")
    m = re.search(r"DUMMY_CTA_FONT\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 22:
        errors.append("hud_style.gd: DUMMY_CTA_FONT must be >= 22")
    m = re.search(r"DUMMY_CTA_OUTLINE\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 7:
        errors.append("hud_style.gd: DUMMY_CTA_OUTLINE must be >= 7")
    m = re.search(r"DUMMY_STATE_SIZE\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 26:
        errors.append("hud_style.gd: DUMMY_STATE_SIZE must be >= 26")
    m = re.search(r"DUMMY_STATE_PLATE_MIN\s*:=\s*Vector2\(([0-9.]+),\s*([0-9.]+)\)", style)
    if m is None or float(m.group(1)) < 260.0 or float(m.group(2)) < 80.0:
        errors.append("hud_style.gd: DUMMY_STATE_PLATE_MIN must be at least 260x80")
    alpha = re.search(
        r"DUMMY_PLATE\s*:=\s*Color\(\s*[0-9.]+,\s*[0-9.]+,\s*[0-9.]+,\s*([0-9.]+)\s*\)",
        style,
    )
    if alpha is None or float(alpha.group(1)) < 0.84:
        errors.append("hud_style.gd: DUMMY_PLATE alpha must be >= 0.84")
    alpha = re.search(
        r"COMBO_HINT_PLATE\s*:=\s*Color\(\s*[0-9.]+,\s*[0-9.]+,\s*[0-9.]+,\s*([0-9.]+)\s*\)",
        style,
    )
    if alpha is None or float(alpha.group(1)) < 0.84:
        errors.append("hud_style.gd: COMBO_HINT_PLATE alpha must be >= 0.84")
    m = re.search(r"COMBO_HINT_SIZE\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 24:
        errors.append("hud_style.gd: COMBO_HINT_SIZE must be >= 24")
    m = re.search(r"COMBO_HINT_PLATE_MIN\s*:=\s*Vector2\(([0-9.]+),\s*([0-9.]+)\)", style)
    if m is None or float(m.group(1)) < 400.0 or float(m.group(2)) < 84.0:
        errors.append("hud_style.gd: COMBO_HINT_PLATE_MIN must be at least 400x84")

    blob = (gd + "\n" + tscn + "\n" + dummy).lower().replace("re-tekken", "").replace("retekken", "")
    for ban in BANNED:
        if ban in blob:
            errors.append(f"banned IP string: {ban!r}")
    if "tekken" in blob:
        errors.append("banned IP token 'tekken'")

    if errors:
        print("check_training_hud_chrome: FAIL")
        for e in errors:
            print(f" - {e}")
        return 1
    print("check_training_hud_chrome: OK (training HUD deepen; MODE_HINT/THROW/PERFECT coexist)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
