#!/usr/bin/env python3
"""Smoke: stage lighting soft micro floors; BUTTON_SIZE + peer flash/FOV/tint coexist."""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GODOT = ROOT / "godot"
VISUAL = GODOT / "stages/stage_visual.gd"
STYLE = GODOT / "ui/hud/hud_style.gd"
CAM = GODOT / "stages/fight_camera.gd"

STAGES = (
    "s01_saltglass_pier",
    "s02_quarry_lamp_bowl",
    "s03_iris_rail_cut",
)

BANNED = ("kazuya", "heihachi", "mishima", "electric wind")


def field(text: str, key: str) -> str | None:
    m = re.search(rf"^{re.escape(key)}\s*=\s*(.+)$", text, re.M)
    return m.group(1).strip() if m else None


def main() -> int:
    errors: list[str] = []
    if not VISUAL.is_file():
        print("check_stage_lighting_readability: FAIL")
        print(f" - missing {VISUAL.relative_to(ROOT)}")
        return 1

    visual = VISUAL.read_text(encoding="utf-8")
    for needle in (
        "MIN_KEY_ENERGY",
        "MIN_FILL_ENERGY",
        "MIN_RIM_ENERGY",
        "MIN_AMBIENT_ENERGY",
        "MIN_KEY_FILL_RATIO",
        "MAX_TONEMAP_EXPOSURE",
        "glow_enabled = false",
        "fog_enabled = false",
        "TONE_MAPPER_FILMIC",
        "_apply_lights",
        "_apply_atmosphere",
    ):
        if needle not in visual:
            errors.append(f"stage_visual.gd missing {needle}")

    # Soft micro floors (leave tonemap alone).
    floors = {
        "MIN_KEY_ENERGY": (1.40, 1.40),
        "MIN_FILL_ENERGY": (0.42, 0.42),
        "MIN_RIM_ENERGY": (0.70, 0.70),
        "MIN_AMBIENT_ENERGY": (0.28, 0.28),
        "MIN_KEY_FILL_RATIO": (2.4, 2.4),
        "MAX_TONEMAP_EXPOSURE": (1.08, 1.08),
    }
    for key, (lo, hi) in floors.items():
        m = re.search(rf"{key}\s*:=\s*([0-9.]+)", visual)
        if m is None:
            errors.append(f"{key} missing numeric floor")
            continue
        val = float(m.group(1))
        if abs(val - lo) > 1e-6 or abs(val - hi) > 1e-6:
            errors.append(f"{key}={val} must remain {lo} (leave tonemap/defs policy)")

    # Arena defs left alone — still meet phone floors under new MINs.
    for folder in STAGES:
        path = GODOT / "stages" / folder / "stage_def.tres"
        if not path.is_file():
            errors.append(f"missing {path.relative_to(ROOT)}")
            continue
        text = path.read_text(encoding="utf-8")
        try:
            key_e = float(field(text, "key_energy") or "")
            fill_e = float(field(text, "fill_energy") or "")
            rim_e = float(field(text, "rim_energy") or "")
        except ValueError:
            errors.append(f"{folder}: bad energy fields")
            continue
        if key_e < 1.40:
            errors.append(f"{folder}: key_energy {key_e} < 1.40 (must stay above new MIN)")
        if fill_e < 0.42:
            errors.append(f"{folder}: fill_energy {fill_e} < 0.42 phone floor")
        if rim_e < 0.70:
            errors.append(f"{folder}: rim_energy {rim_e} < 0.70 (must stay above new MIN)")
        if fill_e > 0.0 and key_e / fill_e < 2.4:
            errors.append(
                f"{folder}: key/fill ratio {key_e / fill_e:.2f} < 2.4 (need stronger contrast)"
            )

    versus = (GODOT / "stages/local_versus.tscn").read_text(encoding="utf-8")
    if 'name="Sun"' not in versus or 'name="Fill"' not in versus or 'name="Rim"' not in versus:
        errors.append("local_versus.tscn missing Sun/Fill/Rim triad")
    if "glow" in versus.lower() and "glow_enabled = true" in versus.lower():
        errors.append("local_versus.tscn must not enable glow")

    # #132 BUTTON_SIZE coexistence + leave flash/cam/banner alone.
    style = STYLE.read_text(encoding="utf-8") if STYLE.is_file() else ""
    m = re.search(r"BUTTON_SIZE\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 20:
        errors.append("hud_style.gd: BUTTON_SIZE must remain >= 20 (#132 coexist)")
    m = re.search(r"BANNER_PLATE_TINT\s*:=\s*([0-9.]+)", style)
    if m is None or abs(float(m.group(1)) - 0.32) > 1e-6:
        errors.append("hud_style.gd: BANNER_PLATE_TINT must remain 0.32 (leave alone)")
    for key in ("HIT_FLASH_ALPHA_MIN", "FREEZE_FLASH_ALPHA_MIN", "BLOCK_FLASH_ALPHA"):
        m = re.search(rf"{key}\s*:=\s*([0-9.]+)", style)
        if m is None or abs(float(m.group(1)) - 0.32) > 1e-6:
            errors.append(f"hud_style.gd: {key} must remain 0.32 (leave alone)")
    if CAM.is_file():
        cam = CAM.read_text(encoding="utf-8")
        m = re.search(r"PUNCH_FOV_MAX\s*:=\s*([0-9.]+)", cam)
        if m is None or abs(float(m.group(1)) - 2.6) > 1e-6:
            errors.append("fight_camera.gd: PUNCH_FOV_MAX must remain 2.6 (leave alone)")
        m = re.search(r"BLOCK_PUNCH_FOV\s*:=\s*([0-9.]+)", cam)
        if m is None or abs(float(m.group(1)) - 1.0) > 1e-6:
            errors.append("fight_camera.gd: BLOCK_PUNCH_FOV must remain 1.0 (leave alone)")

    blob = "\n".join(
        [
            visual,
            (GODOT / "stages/stage_def.gd").read_text(encoding="utf-8"),
            style,
        ]
    ).lower()
    for ban in BANNED:
        if ban in blob:
            errors.append(f"banned IP string {ban!r}")

    if errors:
        print("check_stage_lighting_readability: FAIL")
        for e in errors:
            print(f" - {e}")
        return 1
    print(
        "check_stage_lighting_readability: OK "
        "(MIN_KEY 1.40 / RIM 0.70 / AMBIENT 0.28; BUTTON_SIZE≥20 coexist)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
