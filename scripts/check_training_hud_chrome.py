#!/usr/bin/env python3
"""Smoke: phone-readable training HUD dummy chrome (plates + HudStyle floors)."""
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
    r"Vector2\(240,\s*72\)",
    r"TAP TO CYCLE",
]

STYLE_MARKERS = [
    r"DUMMY_CTA_MIN",
    r"DUMMY_CTA_FONT",
    r"DUMMY_PLATE",
    r"DUMMY_FILL",
    r"DUMMY_STATE_SIZE",
    r"DUMMY_STATE_PLATE",
    r"TRAIN_ROUND_FG",
    r"apply_dummy_cta",
    r"apply_dummy_plate",
    r"apply_dummy_state_plate",
    r"apply_training_round",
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
    if m is None or float(m.group(1)) < 240.0 or float(m.group(2)) < 72.0:
        errors.append("hud_style.gd: DUMMY_CTA_MIN must be at least 240x72")
    m = re.search(r"DUMMY_CTA_FONT\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 20:
        errors.append("hud_style.gd: DUMMY_CTA_FONT must be >= 20")
    m = re.search(r"DUMMY_STATE_SIZE\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 24:
        errors.append("hud_style.gd: DUMMY_STATE_SIZE must be >= 24")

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
    print("check_training_hud_chrome: OK (training dummy HUD chrome)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
