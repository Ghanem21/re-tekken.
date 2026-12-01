#!/usr/bin/env python3
"""Smoke: training menu entry + dummy options wiring."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GODOT = ROOT / "godot"

REQUIRED = [
    GODOT / "ui/menus/main_menu.gd",
    GODOT / "ui/menus/main_menu.tscn",
    GODOT / "training/training_dummy.gd",
    GODOT / "training/training_dummy_controller.gd",
    GODOT / "stages/local_versus.gd",
    GODOT / "app/boot.gd",
    GODOT / "app/match_setup.gd",
    GODOT / "combat/match_director.gd",
]

BANNED = ["tekken", "mishima", "heihachi", "kazuya"]


def main() -> int:
    errors: list[str] = []
    for path in REQUIRED:
        if not path.is_file():
            errors.append(f"missing {path.relative_to(ROOT)}")

    boot = (GODOT / "app/boot.gd").read_text(encoding="utf-8")
    if "main_menu.tscn" not in boot:
        errors.append("boot.gd does not route to main_menu.tscn")

    setup = (GODOT / "app/match_setup.gd").read_text(encoding="utf-8")
    for needle in ("MODE_TRAINING", "dummy_mode", "is_training", "cycle_dummy_mode"):
        if needle not in setup:
            errors.append(f"MatchSetup missing {needle}")

    dummy = (GODOT / "training/training_dummy.gd").read_text(encoding="utf-8")
    for mode in ("stand", "stand_block", "crouch_block", "jump", "cpu_simple"):
        if mode not in dummy:
            errors.append(f"TrainingDummy missing mode {mode}")

    versus = (GODOT / "stages/local_versus.gd").read_text(encoding="utf-8")
    if "TrainingDummyController" not in versus or "cycle_dummy_mode" not in versus:
        errors.append("local_versus missing training dummy wiring")

    director = (GODOT / "combat/match_director.gd").read_text(encoding="utf-8")
    if "training_mode" not in director or "_training_reset" not in director:
        errors.append("MatchDirector missing training KO/timer hooks")

    select = (GODOT / "ui/menus/character_select.gd").read_text(encoding="utf-8")
    if "PRACTICE" not in select or "_build_dummy_row" not in select:
        errors.append("character_select missing training chrome")

    menu = (GODOT / "ui/menus/main_menu.gd").read_text(encoding="utf-8")
    if "set_training" not in menu or "set_versus" not in menu:
        errors.append("main_menu missing versus/training entry")

    # Scan training-facing sources; strip working-title "re-tekken" before ban check.
    scan_paths = [
        GODOT / "training/training_dummy.gd",
        GODOT / "training/training_dummy_controller.gd",
        GODOT / "ui/menus/main_menu.gd",
        GODOT / "app/match_setup.gd",
        GODOT / "combat/match_director.gd",
        GODOT / "stages/local_versus.gd",
        GODOT / "ui/menus/character_select.gd",
    ]
    blob = "\n".join(
        p.read_text(encoding="utf-8").lower().replace("re-tekken", "")
        for p in scan_paths
        if p.is_file()
    )
    for ban in BANNED:
        if ban in blob:
            errors.append(f"banned IP string: {ban!r}")

    if errors:
        print("FAIL")
        for e in errors:
            print(f" - {e}")
        return 1
    print("OK: training mode smoke passed (menu entry + dummy options)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
