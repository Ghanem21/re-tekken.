#!/usr/bin/env python3
"""Smoke: clearer phone-readable training dummy HUD / select labels."""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GODOT = ROOT / "godot"

DUMMY = GODOT / "training/training_dummy.gd"
HUD = GODOT / "ui/hud/match_hud.gd"
SELECT = GODOT / "ui/menus/character_select.gd"
VERSUS = GODOT / "stages/local_versus.gd"

BANNED = ("kazuya", "heihachi", "mishima")

REQUIRED_FUNCS = [
    r"func hud_label_for",
    r"func select_label_for",
    r"func hint_for",
    r"func hud_state_detail",
    r"func hud_button_text",
]

REQUIRED_LABELS = [
    '"Stand Still"',
    '"Block High"',
    '"Block Low"',
    '"Jump"',
    '"Simple CPU"',
]


def main() -> int:
    errors: list[str] = []
    for path in (DUMMY, HUD, SELECT, VERSUS):
        if not path.is_file():
            errors.append(f"missing {path.relative_to(ROOT)}")

    dummy = DUMMY.read_text(encoding="utf-8") if DUMMY.is_file() else ""
    for pat in REQUIRED_FUNCS:
        if re.search(pat, dummy) is None:
            errors.append(f"training_dummy.gd missing /{pat}/")
    for lit in REQUIRED_LABELS:
        if lit not in dummy:
            errors.append(f"training_dummy.gd missing clear label {lit}")
    # Select chips must reuse HUD wording (no arrow-glyph clutter).
    if "return hud_label_for(mode)" not in dummy:
        errors.append("select_label_for should reuse hud_label_for (unified wording)")
    if "Block↑" in dummy or "Block↓" in dummy or '"Hop"' in dummy or '"Idle"' in dummy:
        errors.append("legacy short/glyph dummy labels still present")

    versus = VERSUS.read_text(encoding="utf-8") if VERSUS.is_file() else ""
    if "hud_button_text" not in versus:
        errors.append("local_versus.gd should bind TrainingDummy.hud_button_text")

    hud = HUD.read_text(encoding="utf-8") if HUD.is_file() else ""
    if "_refresh_dummy_state" not in hud:
        errors.append("match_hud.gd missing dummy state refresh helper")
    if "apply_dummy_cta" not in hud and "Vector2(260, 80)" not in hud:
        errors.append("match_hud.gd dummy CTA should use HudStyle floors (>=260x80)")
    if "DummyPlate" not in hud:
        errors.append("match_hud.gd should wire DummyPlate chrome")
    if "DummyStatePlate" not in hud:
        errors.append("match_hud.gd should wire DummyStatePlate chrome")
    if "TAP TO CYCLE" not in dummy:
        errors.append("training_dummy.gd hud_button_text should be TAP TO CYCLE")

    select = SELECT.read_text(encoding="utf-8") if SELECT.is_file() else ""
    if "select_label_for" not in select or "hint_for" not in select:
        errors.append("character_select.gd missing select/hint dummy labels")
    if "_refresh_dummy_hint" not in select:
        errors.append("character_select.gd missing dummy hint refresh")
    if "_style_dummy_chip" not in select:
        errors.append("character_select.gd missing dummy chip chrome helper")
    if "Vector2(132, 58)" not in select:
        errors.append("character_select.gd dummy chips should be at least 132x58")

    blob = "\n".join([dummy, hud, select, versus]).lower().replace("re-tekken", "")
    for ban in BANNED:
        if ban in blob:
            errors.append(f"banned IP string: {ban!r}")

    if errors:
        print("check_training_hud_labels: FAIL")
        for e in errors:
            print(f" - {e}")
        return 1
    print("check_training_hud_labels: OK (clear dummy mode labels)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
