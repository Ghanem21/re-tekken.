#!/usr/bin/env python3
"""Smoke: kid-readable practice dummy STATE + BLOCK/COMBO_HINT_SUB coexist."""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GODOT = ROOT / "godot"
DUMMY = GODOT / "training/training_dummy.gd"
HUD_GD = GODOT / "ui/hud/match_hud.gd"
HUD_TSCN = GODOT / "ui/hud/match_hud.tscn"
HUD_STYLE = GODOT / "ui/hud/hud_style.gd"

BANNED = ("kazuya", "heihachi", "mishima", "jin kazama", "nina williams")

DUMMY_MARKERS = [
    r"func hud_state_detail",
    r"TAP TO CYCLE",
    r"Free hits · stands still",
    r"Standing guard · highs",
    r"Crouch guard · lows",
    r"Stand Still",
    r"Block High",
]

GD_MARKERS = [
    r"DummyStatePlate",
    r"DummyStateLabel",
    r"DummyStateSub",
    r"apply_dummy_state_plate",
    r"apply_dummy_state",
    r"apply_dummy_state_sub",
    r"_refresh_dummy_state",
    r"hud_state_detail",
    r"hud_label_for",
]

TSCN_MARKERS = [
    r'name="DummyStatePlate"',
    r'name="DummyStateLabel"',
    r'name="DummyStateSub"',
    r"Vector2\(260,\s*80\)",
    r"font_size = 26",
    r"font_size = 22",
    r"TAP TO CYCLE",
]

STYLE_MARKERS = [
    r"DUMMY_STATE_SIZE",
    r"DUMMY_STATE_OUTLINE",
    r"DUMMY_STATE_SUB_SIZE",
    r"DUMMY_STATE_SUB_OUTLINE",
    r"DUMMY_STATE_PLATE",
    r"DUMMY_STATE_PLATE_BORDER",
    r"DUMMY_STATE_PLATE_MIN",
    r"COMBO_HINT_PLATE_MIN",
    r"COMBO_HINT_SUB_SIZE",
    r"COMBO_HINT_SUB_OUTLINE",
    r"PERFECT_FLASH_ALPHA",
    r"BLOCK_LABEL_SIZE",
    r"BLOCK_FLASH_ALPHA",
    r"BLOCK_PLATE",
    r"apply_dummy_state",
    r"apply_dummy_state_sub",
    r"apply_dummy_state_plate",
]


def main() -> int:
    errors: list[str] = []
    for path in (DUMMY, HUD_GD, HUD_TSCN, HUD_STYLE):
        if not path.is_file():
            errors.append(f"missing {path.relative_to(ROOT)}")

    dummy = DUMMY.read_text(encoding="utf-8") if DUMMY.is_file() else ""
    gd = HUD_GD.read_text(encoding="utf-8") if HUD_GD.is_file() else ""
    tscn = HUD_TSCN.read_text(encoding="utf-8") if HUD_TSCN.is_file() else ""
    style = HUD_STYLE.read_text(encoding="utf-8") if HUD_STYLE.is_file() else ""

    for pat in DUMMY_MARKERS:
        if re.search(pat, dummy) is None:
            errors.append(f"training_dummy.gd missing /{pat}/")
    for pat in GD_MARKERS:
        if re.search(pat, gd) is None:
            errors.append(f"match_hud.gd missing /{pat}/")
    for pat in TSCN_MARKERS:
        if re.search(pat, tscn) is None:
            errors.append(f"match_hud.tscn missing /{pat}/")
    for pat in STYLE_MARKERS:
        if re.search(pat, style) is None:
            errors.append(f"hud_style.gd missing /{pat}/")

    m = re.search(r"DUMMY_STATE_SIZE\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 26:
        errors.append("hud_style.gd: DUMMY_STATE_SIZE must be >= 26")
    m = re.search(r"DUMMY_STATE_OUTLINE\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 8:
        errors.append("hud_style.gd: DUMMY_STATE_OUTLINE must be >= 8")
    m = re.search(r"DUMMY_STATE_SUB_SIZE\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 22:
        errors.append("hud_style.gd: DUMMY_STATE_SUB_SIZE must be >= 22")
    m = re.search(r"DUMMY_STATE_SUB_OUTLINE\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 7:
        errors.append("hud_style.gd: DUMMY_STATE_SUB_OUTLINE must be >= 7")
    m = re.search(r"DUMMY_STATE_PLATE_MIN\s*:=\s*Vector2\(([0-9.]+),\s*([0-9.]+)\)", style)
    if m is None or float(m.group(1)) < 260.0 or float(m.group(2)) < 80.0:
        errors.append("hud_style.gd: DUMMY_STATE_PLATE_MIN must be at least 260x80")
    border_a = re.search(
        r"DUMMY_STATE_PLATE_BORDER\s*:=\s*Color\(\s*[0-9.]+,\s*[0-9.]+,\s*[0-9.]+,\s*([0-9.]+)\s*\)",
        style,
    )
    if border_a is None or float(border_a.group(1)) < 0.55:
        errors.append("hud_style.gd: DUMMY_STATE_PLATE_BORDER alpha must be >= 0.55")
    if border_a is not None and float(border_a.group(1)) > 0.86:
        errors.append(
            "hud_style.gd: DUMMY_STATE_PLATE_BORDER alpha must stay under soft-wash ≤0.86"
        )
    # #150 QUIT / PAUSE_QUIT border coexistence floors.
    quit_a = re.search(
        r"QUIT_BORDER\s*:=\s*Color\(\s*[0-9.]+,\s*[0-9.]+,\s*[0-9.]+,\s*([0-9.]+)\s*\)",
        style,
    )
    if quit_a is None or float(quit_a.group(1)) < 0.55:
        errors.append("hud_style.gd: QUIT_BORDER alpha must remain >= 0.55 (coexist)")
    pause_quit_a = re.search(
        r"PAUSE_QUIT_BORDER\s*:=\s*Color\(\s*[0-9.]+,\s*[0-9.]+,\s*[0-9.]+,\s*([0-9.]+)\s*\)",
        style,
    )
    if pause_quit_a is None or float(pause_quit_a.group(1)) < 0.55:
        errors.append("hud_style.gd: PAUSE_QUIT_BORDER alpha must remain >= 0.55 (coexist)")
    m = re.search(r"DUMMY_CTA_MIN\s*:=\s*Vector2\(([0-9.]+),\s*([0-9.]+)\)", style)
    if m is None or float(m.group(1)) < 260.0 or float(m.group(2)) < 80.0:
        errors.append("hud_style.gd: DUMMY_CTA_MIN must be at least 260x80")

    # Scene mirror: DummyStateSub ships at deepened floors.
    sub_block = re.search(
        r'\[node name="DummyStateSub"[^\]]*\].*?(?=\n\[node |\Z)',
        tscn,
        re.S,
    )
    if sub_block is None:
        errors.append("match_hud.tscn: DummyStateSub block missing")
    else:
        fs = re.search(r"font_size\s*=\s*(\d+)", sub_block.group(0))
        if fs is None or int(fs.group(1)) < 22:
            errors.append("match_hud.tscn: DummyStateSub font_size must be >= 22")
        ol = re.search(r"outline_size\s*=\s*(\d+)", sub_block.group(0))
        if ol is None or int(ol.group(1)) < 7:
            errors.append("match_hud.tscn: DummyStateSub outline_size must be >= 7")

    # BLOCK_* (#113) + COMBO_HINT_SUB (#112) coexistence floors.
    m = re.search(r"BLOCK_LABEL_SIZE\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 30:
        errors.append("hud_style.gd: BLOCK_LABEL_SIZE must remain >= 30 (coexist)")
    m = re.search(r"BLOCK_FLASH_ALPHA\s*:=\s*([0-9.]+)", style)
    if m is None or not (0.3 <= float(m.group(1)) <= 0.34):
        errors.append("hud_style.gd: BLOCK_FLASH_ALPHA must stay soft in [0.3, 0.34] (coexist)")
    block_a = re.search(
        r"BLOCK_PLATE\s*:=\s*Color\(\s*[0-9.]+,\s*[0-9.]+,\s*[0-9.]+,\s*([0-9.]+)\s*\)",
        style,
    )
    if block_a is None or float(block_a.group(1)) < 0.86:
        errors.append("hud_style.gd: BLOCK_PLATE alpha must remain >= 0.86 (coexist)")
    m = re.search(r"COMBO_HINT_SUB_SIZE\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 22:
        errors.append("hud_style.gd: COMBO_HINT_SUB_SIZE must remain >= 22 (coexist)")
    m = re.search(r"COMBO_HINT_SUB_OUTLINE\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 7:
        errors.append("hud_style.gd: COMBO_HINT_SUB_OUTLINE must remain >= 7 (coexist)")

    # No glyph clutter on kid-facing state labels / details.
    for lit in ('"Block↑"', '"Block↓"', "return \"Hop\"", "return \"Idle\""):
        if lit in dummy:
            errors.append(f"legacy glyph/short dummy label still present: {lit}")
    if "hud_state_detail" in dummy:
        detail_block = dummy.split("func hud_state_detail", 1)[-1].split("static func", 1)[0]
        if "↑" in detail_block or "↓" in detail_block:
            errors.append("hud_state_detail still uses glyph/arrow notation")

    blob = (dummy + "\n" + gd + "\n" + tscn + "\n" + style).lower()
    blob = blob.replace("re-tekken", "").replace("retekken", "")
    for ban in BANNED:
        if ban in blob:
            errors.append(f"banned IP string: {ban!r}")
    if "tekken" in blob:
        errors.append("banned IP token 'tekken'")

    if errors:
        print("check_training_dummy_state: FAIL")
        for e in errors:
            print(f" - {e}")
        return 1
    print(
        "check_training_dummy_state: OK "
        "(DUMMY_STATE_PLATE_BORDER α0.55; QUIT + PAUSE_QUIT borders α0.55 coexist)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
