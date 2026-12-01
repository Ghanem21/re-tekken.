#!/usr/bin/env python3
"""Smoke: glanceable LP/RP/LK/RK virtual-pad captions + PadStyle floors."""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GODOT = ROOT / "godot"

STYLE = GODOT / "ui/virtual_pad/pad_style.gd"
PAD = GODOT / "ui/virtual_pad/virtual_pad.gd"
SCENE = GODOT / "ui/virtual_pad/virtual_pad.tscn"

BANNED = ("kazuya", "heihachi", "mishima")

CAPTIONS = ('CAP_LP := "LP"', 'CAP_RP := "RP"', 'CAP_LK := "LK"', 'CAP_RK := "RK"')


def main() -> int:
    errors: list[str] = []
    for path in (STYLE, PAD, SCENE):
        if not path.is_file():
            errors.append(f"missing {path.relative_to(ROOT)}")

    style = STYLE.read_text(encoding="utf-8") if STYLE.is_file() else ""
    for lit in CAPTIONS:
        if lit not in style:
            errors.append(f"pad_style.gd missing {lit}")
    for needle in (
        "TIP_LP",
        "TIP_RK",
        "Down+LP",
        "Down+RK",
        "MIN_ATTACK_LABEL",
        "MIN_UTILITY_LABEL",
        "CAPTION_OUTLINE",
        "apply_readable_captions",
    ):
        if needle not in style:
            errors.append(f"pad_style.gd missing {needle}")
    # No arrow-glyph clutter on captions.
    if "→" in style or "↓" in style or "↗" in style:
        errors.append("pad_style.gd still uses arrow glyphs")
    if "L PUNCH" in style or "R KICK" in style:
        errors.append("legacy long punch/kick captions still present")
    m = re.search(r"MIN_ATTACK_LABEL\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 30:
        errors.append("MIN_ATTACK_LABEL must be >= 30")
    m = re.search(r"CAPTION_OUTLINE\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 7:
        errors.append("CAPTION_OUTLINE must be >= 7")
    m = re.search(r"MIN_ATTACK_BTN\s*:=\s*([0-9.]+)", style)
    if m is None or float(m.group(1)) < 136.0:
        errors.append("MIN_ATTACK_BTN must be >= 136")

    pad = PAD.read_text(encoding="utf-8") if PAD.is_file() else ""
    if "apply_readable_captions" not in pad:
        errors.append("virtual_pad.gd must call apply_readable_captions")

    scene = SCENE.read_text(encoding="utf-8") if SCENE.is_file() else ""
    for cap in ('text = "LP"', 'text = "RP"', 'text = "LK"', 'text = "RK"'):
        if cap not in scene:
            errors.append(f"virtual_pad.tscn missing {cap}")
    if 'text = "L PUNCH"' in scene:
        errors.append("virtual_pad.tscn still has L PUNCH")

    blob = "\n".join([style, pad]).lower().replace("re-tekken", "")
    for ban in BANNED:
        if ban in blob:
            errors.append(f"banned IP string: {ban!r}")
    if re.search(r"(?<!re-)tekken", blob):
        errors.append("banned IP token 'tekken'")

    if errors:
        print("check_virtual_pad_captions: FAIL")
        for e in errors:
            print(f" - {e}")
        return 1
    print("check_virtual_pad_captions: OK (LP/RP captions + PadStyle floors)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
