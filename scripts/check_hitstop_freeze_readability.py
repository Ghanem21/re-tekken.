#!/usr/bin/env python3
"""Smoke: FREEZE FOV ceiling 4.0; STAGE_TILE_TAG_MIN + SELECT_NAME_MIN coexist."""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GODOT = ROOT / "godot"

BANNED = ("kazuya", "heihachi", "mishima", "electric wind")


def main() -> int:
    errors: list[str] = []
    style = GODOT / "ui/hud/hud_style.gd"
    juice = GODOT / "vfx/combat_juice.gd"
    feel = GODOT / "combat/hit_feel.gd"
    visual = GODOT / "stages/stage_visual.gd"
    cam = GODOT / "stages/fight_camera.gd"

    for path in (style, juice, feel):
        if not path.is_file():
            errors.append(f"missing {path.relative_to(ROOT)}")

    style_text = style.read_text(encoding="utf-8") if style.is_file() else ""
    for needle in (
        "FREEZE_FLASH_ALPHA_MIN",
        "FREEZE_FLASH_ALPHA_MAX",
        "FREEZE_FLASH_FOV_MAX",
        "FREEZE_FLASH_HOLD",
        "FREEZE_FLASH_DECAY",
        "HIT_FLASH_ALPHA_MIN",
        "HIT_FLASH_ALPHA_MAX",
        "BLOCK_FLASH_ALPHA",
        "STUN_FLASH_ALPHA",
        "PERFECT_FLASH_ALPHA",
        "FRAME_DATA_SUB_SIZE",
        "FRAME_DATA_SUB_OUTLINE",
        "PAUSE_SCRIM",
        "RESULT_HINT_SIZE",
        "RESULT_HINT_OUTLINE",
        "STAGE_TILE_TAG_MIN",
        "SELECT_NAME_MIN",
    ):
        if needle not in style_text:
            errors.append(f"hud_style.gd missing {needle}")

    floors = {
        "FREEZE_FLASH_ALPHA_MIN": (0.32, 0.32),
        "FREEZE_FLASH_ALPHA_MAX": (0.34, 0.34),
        "FREEZE_FLASH_FOV_MAX": (4.0, 4.0),
        "FREEZE_FLASH_HOLD": (0.16, 0.28),
        "FREEZE_FLASH_DECAY": (0.12, 0.25),
        "HIT_FLASH_ALPHA_MIN": (0.32, 0.32),
        "HIT_FLASH_ALPHA_MAX": (0.34, 0.34),
        "BLOCK_FLASH_ALPHA": (0.32, 0.34),
        "STUN_FLASH_ALPHA": (0.32, 0.34),
        "PERFECT_FLASH_ALPHA": (0.32, 0.34),
    }
    for key, (lo, hi) in floors.items():
        m = re.search(rf"{key}\s*:=\s*([0-9.]+)", style_text)
        if m is None:
            errors.append(f"{key} missing numeric floor")
            continue
        val = float(m.group(1))
        if val < lo or val > hi + 1e-6:
            errors.append(f"{key}={val} outside soft phone band [{lo}, {hi}]")

    m = re.search(r"FREEZE_FLASH_ALPHA_MAX\s*:=\s*([0-9.]+)", style_text)
    if m is None or abs(float(m.group(1)) - 0.34) > 1e-6:
        errors.append("FREEZE_FLASH_ALPHA_MAX must remain 0.34 (leave alone)")
    m = re.search(r"FREEZE_FLASH_FOV_MAX\s*:=\s*([0-9.]+)", style_text)
    if m is None or abs(float(m.group(1)) - 4.0) > 1e-6:
        errors.append("FREEZE_FLASH_FOV_MAX must be 4.0 (intentional leftover ceiling)")

    # #135 STAGE_TILE_TAG_MIN + #133 SELECT_NAME_MIN coexistence.
    m = re.search(r"STAGE_TILE_TAG_MIN\s*:=\s*(\d+)", style_text)
    if m is None or int(m.group(1)) < 18:
        errors.append("STAGE_TILE_TAG_MIN must remain >= 18 (#135 coexist)")
    m = re.search(r"SELECT_NAME_MIN\s*:=\s*(\d+)", style_text)
    if m is None or int(m.group(1)) < 20:
        errors.append("SELECT_NAME_MIN must remain >= 20 (#133 coexist)")

    # Named flash peers stay at 0.32.
    for key in ("BLOCK_FLASH_ALPHA", "STUN_FLASH_ALPHA", "PERFECT_FLASH_ALPHA"):
        m = re.search(rf"{key}\s*:=\s*([0-9.]+)", style_text)
        if m is None or abs(float(m.group(1)) - 0.32) > 1e-6:
            errors.append(f"{key} must remain 0.32 (named peers leave alone)")

    # #122 PAUSE_SCRIM + #124 RESULT_HINT coexistence.
    pause = re.search(
        r"PAUSE_SCRIM\s*:=\s*Color\(\s*[0-9.]+,\s*[0-9.]+,\s*[0-9.]+,\s*([0-9.]+)\s*\)",
        style_text,
    )
    if pause is None or float(pause.group(1)) < 0.86:
        errors.append("PAUSE_SCRIM alpha must remain >= 0.86 (#122 coexist)")
    m = re.search(r"RESULT_HINT_SIZE\s*:=\s*(\d+)", style_text)
    if m is None or int(m.group(1)) < 20:
        errors.append("RESULT_HINT_SIZE must remain >= 20 (#124 coexist)")
    m = re.search(r"RESULT_HINT_OUTLINE\s*:=\s*(\d+)", style_text)
    if m is None or int(m.group(1)) < 7:
        errors.append("RESULT_HINT_OUTLINE must remain >= 7 (#124 coexist)")

    # FRAME_DATA_SUB_* coexistence floors.
    m = re.search(r"FRAME_DATA_SUB_SIZE\s*:=\s*(\d+)", style_text)
    if m is None or int(m.group(1)) < 22:
        errors.append("FRAME_DATA_SUB_SIZE must remain >= 22 (coexist)")
    m = re.search(r"FRAME_DATA_SUB_OUTLINE\s*:=\s*(\d+)", style_text)
    if m is None or int(m.group(1)) < 7:
        errors.append("FRAME_DATA_SUB_OUTLINE must remain >= 7 (coexist)")

    juice_text = juice.read_text(encoding="utf-8") if juice.is_file() else ""
    for needle in (
        "_freeze_hold",
        "_freeze_hold_seconds",
        "FREEZE_FLASH_ALPHA_MAX",
        "FREEZE_FLASH_ALPHA_MIN",
        "HIT_FLASH_ALPHA_MIN",
        "HIT_FLASH_ALPHA_MAX",
        "FREEZE_FLASH_HOLD",
        "FREEZE_FLASH_DECAY",
        "FREEZE_FLASH_FOV_MAX",
        "HitFeel",
        "TICK_HZ",
        "lerpf(0.32, 0.34",
    ):
        if needle not in juice_text:
            errors.append(f"combat_juice.gd missing {needle}")
    if re.search(r"lerpf\(0\.32,\s*0\.34", juice_text) is None:
        errors.append("combat_juice.gd: soft hit flash must keep lerpf(0.32, 0.34, …)")
    if "HudStyle.HIT_FLASH_ALPHA_MIN" not in juice_text:
        errors.append("combat_juice.gd must wire HudStyle.HIT_FLASH_ALPHA_MIN")
    if "glow" in juice_text.lower() and "emission_enabled = true" in juice_text:
        errors.append("combat_juice.gd must not enable emission glow")

    # Stage lighting + punch FOV left alone.
    if visual.is_file():
        vis = visual.read_text(encoding="utf-8")
        m = re.search(r"MIN_KEY_ENERGY\s*:=\s*([0-9.]+)", vis)
        if m is None or abs(float(m.group(1)) - 1.40) > 1e-6:
            errors.append("stage_visual.gd: MIN_KEY_ENERGY must remain 1.40 (lighting micro coexist)")
    if cam.is_file():
        cam_text = cam.read_text(encoding="utf-8")
        m = re.search(r"PUNCH_FOV_MAX\s*:=\s*([0-9.]+)", cam_text)
        if m is None or not (2.55 <= float(m.group(1)) <= 2.6 + 1e-6):
            errors.append("fight_camera.gd: PUNCH_FOV_MAX must stay soft in [2.55, 2.6] (coexist)")

    feel_text = feel.read_text(encoding="utf-8") if feel.is_file() else ""
    for needle in ("BASE_HITSTOP", "BLOCK_HITSTOP", "MAX_HITSTOP", "hitstop_ticks"):
        if needle not in feel_text:
            errors.append(f"hit_feel.gd missing {needle}")

    blob = "\n".join([style_text, juice_text, feel_text]).lower()
    for ban in BANNED:
        if ban in blob:
            errors.append(f"banned IP string {ban!r}")

    if errors:
        print("check_hitstop_freeze_readability: FAIL")
        for e in errors:
            print(f" - {e}")
        return 1
    print(
        "check_hitstop_freeze_readability: OK "
        "(FREEZE_FLASH_FOV_MAX=4.0; STAGE_TILE_TAG_MIN 18 + SELECT_NAME_MIN 20 coexist)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
