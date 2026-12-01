#!/usr/bin/env python3
"""Static smoke for Simple CPU opponent wiring (no Godot binary required)."""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GODOT = ROOT / "godot"

REQUIRED = [
    GODOT / "ai" / "simple_cpu_brain.gd",
    GODOT / "ai" / "simple_cpu_controller.gd",
    GODOT / "ai" / "tests" / "simple_cpu_smoke.gd",
    GODOT / "app" / "match_setup.gd",
    GODOT / "stages" / "local_versus.gd",
    GODOT / "stages" / "local_versus.tscn",
    GODOT / "ui" / "menus" / "character_select.gd",
    GODOT / "ui" / "menus" / "character_select.tscn",
    GODOT / "ui" / "hud" / "match_hud.gd",
    GODOT / "ui" / "hud" / "match_hud.tscn",
]


def must_contain(path: Path, patterns: list[str]) -> list[str]:
    text = path.read_text(encoding="utf-8")
    missing = []
    for pat in patterns:
        if re.search(pat, text, re.MULTILINE) is None:
            missing.append(f"{path.relative_to(ROOT)}: missing /{pat}/")
    return missing


def main() -> int:
    errors: list[str] = []
    for path in REQUIRED:
        if not path.is_file():
            errors.append(f"missing file: {path.relative_to(ROOT)}")
    if errors:
        for e in errors:
            print(e, file=sys.stderr)
        return 1

    errors += must_contain(
        GODOT / "ai" / "simple_cpu_brain.gd",
        [r"class_name SimpleCpuBrain", r"Intent", r"APPROACH", r"BLOCK", r"POKE", r"SPECIAL"],
    )
    errors += must_contain(
        GODOT / "ai" / "simple_cpu_controller.gd",
        [r"class_name SimpleCpuController", r"InputAdapter", r"set_virtual_action", r"set_device_muted"],
    )
    errors += must_contain(
        GODOT / "app" / "match_setup.gd",
        [r"p2_is_cpu"],
    )
    errors += must_contain(
        GODOT / "input" / "input_adapter.gd",
        [r"set_device_muted", r"_device_muted"],
    )
    errors += must_contain(
        GODOT / "stages" / "local_versus.gd",
        [r"SimpleCpuController", r"set_cpu_enabled", r"_configure_cpu"],
    )
    errors += must_contain(
        GODOT / "stages" / "local_versus.tscn",
        [r'name="SimpleCpu"', r"simple_cpu_controller.gd"],
    )
    errors += must_contain(
        GODOT / "ui" / "menus" / "character_select.gd",
        [r"CpuToggle", r"p2_is_cpu", r"_on_cpu_toggled"],
    )
    errors += must_contain(
        GODOT / "ui" / "menus" / "character_select.tscn",
        [r'name="CpuToggle"', r"CheckButton"],
    )
    errors += must_contain(
        GODOT / "ui" / "hud" / "match_hud.gd",
        [r"bind_cpu_toggle", r"CpuToggle", r"_on_cpu_toggle_pressed"],
    )
    # Must not invent Tekken IP in AI layer.
    for rel in ("ai/simple_cpu_brain.gd", "ai/simple_cpu_controller.gd"):
        text = (GODOT / rel).read_text(encoding="utf-8").lower()
        for banned in ("kazuya", "heihachi", "mishima", "tekken", "devil gene"):
            if banned in text:
                errors.append(f"{rel}: banned IP string '{banned}'")

    if errors:
        for e in errors:
            print(e, file=sys.stderr)
        print(f"check_simple_cpu: {len(errors)} failure(s)", file=sys.stderr)
        return 1

    print("check_simple_cpu: OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
