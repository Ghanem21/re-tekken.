#!/usr/bin/env python3
"""Smoke: phone-readable training combo / input hints without clutter."""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GODOT = ROOT / "godot"

HINT = GODOT / "training/combo_hint.gd"
HUD = GODOT / "ui/hud/match_hud.gd"
HUD_SCENE = GODOT / "ui/hud/match_hud.tscn"
STYLE = GODOT / "ui/hud/hud_style.gd"
VERSUS = GODOT / "stages/local_versus.gd"

BANNED = ("kazuya", "heihachi", "mishima")

REQUIRED_FUNCS = [
    r"func input_label",
    r"func primary_line",
    r"func secondary_line",
]

REQUIRED_LABELS = [
    '"LP"',
    '"RP"',
    '"LK"',
    '"RK"',
    '"Down+LP"',
    '"Down+RK"',
    '"LP+LK"',
    "IDLE_LINE",
    "MAX_FOLLOWUPS",
]


def main() -> int:
    errors: list[str] = []
    for path in (HINT, HUD, HUD_SCENE, STYLE, VERSUS):
        if not path.is_file():
            errors.append(f"missing {path.relative_to(ROOT)}")

    hint = HINT.read_text(encoding="utf-8") if HINT.is_file() else ""
    for pat in REQUIRED_FUNCS:
        if re.search(pat, hint) is None:
            errors.append(f"combo_hint.gd missing /{pat}/")
    for lit in REQUIRED_LABELS:
        if lit not in hint:
            errors.append(f"combo_hint.gd missing {lit}")
    # No arrow-glyph clutter on phone tips.
    if "→" in hint or "↗" in hint or "↓+" in hint:
        errors.append("combo_hint.gd still uses glyph/arrow notation")
    m = re.search(r"MAX_FOLLOWUPS\s*:=\s*(\d+)", hint)
    if m is None or int(m.group(1)) > 3:
        errors.append("combo_hint.gd MAX_FOLLOWUPS should be <= 3 (no clutter)")

    style = STYLE.read_text(encoding="utf-8") if STYLE.is_file() else ""
    for needle in (
        "COMBO_HINT_SIZE",
        "COMBO_HINT_OUTLINE",
        "apply_combo_hint",
        "apply_combo_hint_sub",
        "apply_combo_hint_plate",
    ):
        if needle not in style:
            errors.append(f"hud_style.gd missing {needle}")
    m = re.search(r"COMBO_HINT_SIZE\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 24:
        errors.append("hud_style.gd: COMBO_HINT_SIZE must be >= 24")
    m = re.search(r"COMBO_HINT_OUTLINE\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 7:
        errors.append("hud_style.gd: COMBO_HINT_OUTLINE must be >= 7")
    m = re.search(r"COMBO_HINT_PLATE_MIN\s*:=\s*Vector2\(([0-9.]+),\s*([0-9.]+)\)", style)
    if m is None or float(m.group(1)) < 400.0 or float(m.group(2)) < 88.0:
        errors.append("hud_style.gd: COMBO_HINT_PLATE_MIN must be at least 400x88")
    if "PERFECT_FLASH_ALPHA" not in style:
        errors.append("hud_style.gd missing PERFECT_FLASH_ALPHA (must coexist with COMBO_HINT)")

    hud = HUD.read_text(encoding="utf-8") if HUD.is_file() else ""
    for needle in (
        "bind_combo_fighter",
        "_refresh_combo_hint",
        "ComboHint.primary_line",
        "ComboHintPlate",
        "ComboHintLabel",
        "ComboHintSub",
    ):
        if needle not in hud:
            errors.append(f"match_hud.gd missing {needle}")

    scene = HUD_SCENE.read_text(encoding="utf-8") if HUD_SCENE.is_file() else ""
    for node in ("ComboHintPlate", "ComboHintLabel", "ComboHintSub"):
        if f'name="{node}"' not in scene:
            errors.append(f"match_hud.tscn missing {node}")

    versus = VERSUS.read_text(encoding="utf-8") if VERSUS.is_file() else ""
    if "bind_combo_fighter" not in versus:
        errors.append("local_versus.gd should bind_combo_fighter(p1) in training")

    blob = "\n".join([hint, hud, style, versus]).lower().replace("re-tekken", "")
    for ban in BANNED:
        if ban in blob:
            errors.append(f"banned IP string: {ban!r}")
    if re.search(r"(?<!re-)tekken", blob):
        errors.append("banned IP token 'tekken'")

    if errors:
        print("check_combo_hint_readability: FAIL")
        for e in errors:
            print(f" - {e}")
        return 1
    print("check_combo_hint_readability: OK (training combo/input hints)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
