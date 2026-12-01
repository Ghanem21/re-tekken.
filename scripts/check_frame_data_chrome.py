#!/usr/bin/env python3
"""Smoke: kid-readable training frame-data sub + STUN/DUMMY_STATE_SUB coexist."""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GODOT = ROOT / "godot"
HUD_GD = GODOT / "ui/hud/match_hud.gd"
HUD_TSCN = GODOT / "ui/hud/match_hud.tscn"
HUD_STYLE = GODOT / "ui/hud/hud_style.gd"

BANNED = ("kazuya", "heihachi", "mishima", "jin kazama", "nina williams")

GD_MARKERS = [
    r"FrameDataPlate",
    r"frame_data_plate",
    r"frame_data_label",
    r"frame_data_sub",
    r"apply_frame_data_plate",
    r"apply_frame_data_label",
    r"apply_frame_data_sub",
    r"format_frame_data_primary",
    r"format_frame_data_advantage",
    r"format_live_frame_advantage",
    r"_refresh_frame_data",
    r"_note_frame_data_connect",
    r"_set_frame_data_visible",
]

TSCN_MARKERS = [
    r'name="FrameDataPlate"',
    r'name="FrameDataLabel"',
    r'name="FrameDataSub"',
    r"font_size = 24",
    r"font_size = 22",
    r"Color\(0\.03,\s*0\.06,\s*0\.04,\s*0\.86\)",
]

STYLE_MARKERS = [
    r"FRAME_DATA_SIZE",
    r"FRAME_DATA_OUTLINE",
    r"FRAME_DATA_SUB_SIZE",
    r"FRAME_DATA_SUB_OUTLINE",
    r"FRAME_DATA_PLATE_MIN",
    r"FRAME_DATA_PLATE",
    r"FRAME_DATA_IDLE",
    r"format_frame_data_primary",
    r"format_frame_data_advantage",
    r"format_live_frame_advantage",
    r"format_signed_frames",
    r"apply_frame_data_plate",
    # Shared floors stay co-present when frame-data deepen touches hud_style.
    r"STUN_LABEL_SIZE",
    r"STUN_FLASH_ALPHA",
    r"STUN_PLATE",
    r"DUMMY_STATE_SUB_SIZE",
    r"DUMMY_STATE_SUB_OUTLINE",
]


def main() -> int:
    errors: list[str] = []
    for path in (HUD_GD, HUD_TSCN, HUD_STYLE):
        if not path.is_file():
            errors.append(f"missing {path.relative_to(ROOT)}")

    gd = HUD_GD.read_text(encoding="utf-8") if HUD_GD.is_file() else ""
    tscn = HUD_TSCN.read_text(encoding="utf-8") if HUD_TSCN.is_file() else ""
    style = HUD_STYLE.read_text(encoding="utf-8") if HUD_STYLE.is_file() else ""

    for pat in GD_MARKERS:
        if re.search(pat, gd) is None:
            errors.append(f"match_hud.gd missing /{pat}/")
    for pat in TSCN_MARKERS:
        if re.search(pat, tscn) is None:
            errors.append(f"match_hud.tscn missing /{pat}/")
    for pat in STYLE_MARKERS:
        if re.search(pat, style) is None:
            errors.append(f"hud_style.gd missing /{pat}/")

    m = re.search(r"FRAME_DATA_SIZE\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 24:
        errors.append("hud_style.gd: FRAME_DATA_SIZE must be >= 24")
    m = re.search(r"FRAME_DATA_OUTLINE\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 7:
        errors.append("hud_style.gd: FRAME_DATA_OUTLINE must be >= 7")
    m = re.search(r"FRAME_DATA_SUB_SIZE\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 22:
        errors.append("hud_style.gd: FRAME_DATA_SUB_SIZE must be >= 22")
    m = re.search(r"FRAME_DATA_SUB_OUTLINE\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 7:
        errors.append("hud_style.gd: FRAME_DATA_SUB_OUTLINE must be >= 7")
    m = re.search(r"FRAME_DATA_PLATE_MIN\s*:=\s*Vector2\(([0-9.]+),\s*([0-9.]+)\)", style)
    if m is None or float(m.group(1)) < 400.0 or float(m.group(2)) < 96.0:
        errors.append("hud_style.gd: FRAME_DATA_PLATE_MIN must be at least 400x96")
    alpha_m = re.search(
        r"FRAME_DATA_PLATE\s*:=\s*Color\(\s*[0-9.]+,\s*[0-9.]+,\s*[0-9.]+,\s*([0-9.]+)\s*\)",
        style,
    )
    if alpha_m is None or float(alpha_m.group(1)) < 0.86:
        errors.append("hud_style.gd: FRAME_DATA_PLATE alpha must be >= 0.86")

    # Scene mirror: FrameDataSub outline ships at deepened floor.
    sub_block = re.search(
        r'\[node name="FrameDataSub"[^\]]*\].*?(?=\n\[node |\Z)',
        tscn,
        re.S,
    )
    if sub_block is None:
        errors.append("match_hud.tscn: FrameDataSub block missing")
    else:
        fs = re.search(r"font_size\s*=\s*(\d+)", sub_block.group(0))
        if fs is None or int(fs.group(1)) < 22:
            errors.append("match_hud.tscn: FrameDataSub font_size must be >= 22")
        ol = re.search(r"outline_size\s*=\s*(\d+)", sub_block.group(0))
        if ol is None or int(ol.group(1)) < 7:
            errors.append("match_hud.tscn: FrameDataSub outline_size must be >= 7")

    # STUN_* (#115) + DUMMY_STATE_SUB (#114) coexistence floors.
    m = re.search(r"STUN_LABEL_SIZE\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 30:
        errors.append("hud_style.gd: STUN_LABEL_SIZE must remain >= 30 (coexist)")
    m = re.search(r"STUN_FLASH_ALPHA\s*:=\s*([0-9.]+)", style)
    if m is None or not (0.3 <= float(m.group(1)) <= 0.34):
        errors.append("hud_style.gd: STUN_FLASH_ALPHA must stay soft in [0.3, 0.34] (coexist)")
    stun_a = re.search(
        r"STUN_PLATE\s*:=\s*Color\(\s*[0-9.]+,\s*[0-9.]+,\s*[0-9.]+,\s*([0-9.]+)\s*\)",
        style,
    )
    if stun_a is None or float(stun_a.group(1)) < 0.86:
        errors.append("hud_style.gd: STUN_PLATE alpha must remain >= 0.86 (coexist)")
    m = re.search(r"DUMMY_STATE_SUB_SIZE\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 22:
        errors.append("hud_style.gd: DUMMY_STATE_SUB_SIZE must remain >= 22 (coexist)")
    m = re.search(r"DUMMY_STATE_SUB_OUTLINE\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 7:
        errors.append("hud_style.gd: DUMMY_STATE_SUB_OUTLINE must remain >= 7 (coexist)")

    # Prefer compact S·A·R words over dense spreadsheet chrome.
    if "S%d · A%d · R%d" not in style and r"S%d · A%d · R%d" not in style:
        if "S%d" not in style:
            errors.append("hud_style.gd missing S·A·R primary format")

    blob = (gd + "\n" + tscn + "\n" + style).lower()
    blob = blob.replace("re-tekken", "").replace("retekken", "")
    for ban in BANNED:
        if ban in blob:
            errors.append(f"banned IP string: {ban!r}")
    if "tekken" in blob:
        errors.append("banned IP token 'tekken'")

    if errors:
        print("check_frame_data_chrome: FAIL")
        for e in errors:
            print(f" - {e}")
        return 1
    print(
        "check_frame_data_chrome: OK "
        "(frames sub outline 7 / size 22; STUN_* + DUMMY_STATE_SUB coexist)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
