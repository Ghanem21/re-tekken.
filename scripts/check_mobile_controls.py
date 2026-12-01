#!/usr/bin/env python3
"""Static smoke for mobile controls / input layer (no Godot binary required)."""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GODOT = ROOT / "godot"

REQUIRED_FILES = [
    GODOT / "input" / "input_adapter.gd",
    GODOT / "input" / "input_buffer.gd",
    GODOT / "input" / "leniency_presets.gd",
    GODOT / "input" / "command_recognizer.gd",
    GODOT / "input" / "tests" / "input_mobile_smoke.gd",
    GODOT / "ui" / "virtual_pad" / "virtual_pad.gd",
    GODOT / "ui" / "virtual_pad" / "virtual_pad.tscn",
    GODOT / "ui" / "virtual_pad" / "pad_style.gd",
    GODOT / "app" / "settings_stub.gd",
    ROOT / "docs" / "control-schemes.md",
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
    for path in REQUIRED_FILES:
        if not path.is_file():
            errors.append(f"missing file: {path.relative_to(ROOT)}")

    if errors:
        for e in errors:
            print(e, file=sys.stderr)
        return 1

    errors += must_contain(
        GODOT / "input" / "leniency_presets.gd",
        [r"PRESET_MOBILE", r"down_hold_frames", r"stick_gate"],
    )
    errors += must_contain(
        GODOT / "input" / "command_recognizer.gd",
        [r"class_name CommandRecognizer", r"_matches_qcf", r"simplified_specials"],
    )
    errors += must_contain(
        GODOT / "input" / "input_adapter.gd",
        [
            r"SCHEME_SIMPLIFIED",
            r"apply_settings",
            r"_apply_touch_leniency",
            r"set_virtual_action",
            r"get_actions",
        ],
    )
    errors += must_contain(
        GODOT / "ui" / "virtual_pad" / "virtual_pad.gd",
        [r"StickArea", r"btn_block", r"virtual_pad_opacity", r"_layout_pad", r"PadStyle"],
    )
    errors += must_contain(
        GODOT / "ui" / "virtual_pad" / "pad_style.gd",
        [
            r"class_name PadStyle",
            r"MIN_ATTACK_BTN",
            r"MIN_STICK",
            r"MIN_OPACITY",
            r"MIN_BLOCK_BTN",
            r"MIN_DASH_BTN",
            r"apply_attack_button",
            r"apply_readable_captions",
            r'CAP_LP := "LP"',
            r"BLOCK",
            r"Down\+LP",
            r"Down\+RK",
            r"MIN_ATTACK_LABEL",
            r"CAPTION_OUTLINE",
        ],
    )
    pad_style = (GODOT / "ui" / "virtual_pad" / "pad_style.gd").read_text(encoding="utf-8")
    m = re.search(r"MIN_ATTACK_BTN\s*:=\s*([0-9.]+)", pad_style)
    if m is None or float(m.group(1)) < 136.0:
        errors.append("pad_style.gd: MIN_ATTACK_BTN must be >= 136 for kid/phone hit targets")
    m = re.search(r"MIN_ATTACK_LABEL\s*:=\s*(\d+)", pad_style)
    if m is None or int(m.group(1)) < 30:
        errors.append("pad_style.gd: MIN_ATTACK_LABEL must be >= 30 for LP/RP glanceability")
    m = re.search(r"CAPTION_OUTLINE\s*:=\s*(\d+)", pad_style)
    if m is None or int(m.group(1)) < 7:
        errors.append("pad_style.gd: CAPTION_OUTLINE must be >= 7")
    if "L PUNCH" in pad_style or "R PUNCH" in pad_style:
        errors.append("pad_style.gd: legacy spelled-out punch captions still present")
    m = re.search(r"MIN_STICK\s*:=\s*([0-9.]+)", pad_style)
    if m is None or float(m.group(1)) < 280.0:
        errors.append("pad_style.gd: MIN_STICK must be >= 280")
    m = re.search(r"MIN_OPACITY\s*:=\s*([0-9.]+)", pad_style)
    if m is None or float(m.group(1)) < 0.7:
        errors.append("pad_style.gd: MIN_OPACITY must be >= 0.7")
    errors += must_contain(
        GODOT / "ui" / "virtual_pad" / "virtual_pad.gd",
        [r"apply_readable_captions", r"MIN_BLOCK_BTN", r"MIN_DASH_BTN"],
    )

    settings = (GODOT / "app" / "settings_stub.gd").read_text(encoding="utf-8")
    m = re.search(r"virtual_pad_opacity:\s*float\s*=\s*([0-9.]+)", settings)
    if m is None or float(m.group(1)) < 0.7:
        errors.append("settings_stub.gd: default virtual_pad_opacity must be >= 0.7")

    errors += must_contain(
        GODOT / "ui" / "virtual_pad" / "virtual_pad.tscn",
        [r'uid="uid://virtualpadstub01"', r'name="LP"', r'name="Block"', r'name="Knob"'],
    )
    errors += must_contain(
        GODOT / "app" / "settings_stub.gd",
        [r"leniency_preset", r"simplified_specials", r"virtual_pad_opacity"],
    )
    errors += must_contain(
        GODOT / "project.godot",
        [r'InputAdapter="\*res://input/input_adapter.gd"', r"orientation=4"],
    )
    # Desktop map still present — do not regress keyboard/gamepad.
    errors += must_contain(
        GODOT / "project.godot",
        [r"p1_lp=", r"p1_block=", r"JoypadButton", r"p2_lp="],
    )

    blob = "\n".join(
        (GODOT / rel).read_text(encoding="utf-8").lower()
        for rel in (
            "ui/virtual_pad/virtual_pad.gd",
            "ui/virtual_pad/pad_style.gd",
            "app/settings_stub.gd",
        )
    )
    for banned in ("kazuya", "heihachi", "mishima", "tekken", "soulcalibur"):
        if banned in blob:
            errors.append(f"banned IP string '{banned}'")

    if errors:
        for e in errors:
            print(e, file=sys.stderr)
        print(f"check_mobile_controls: {len(errors)} failure(s)", file=sys.stderr)
        return 1

    print("check_mobile_controls: OK (pad readability floors)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
