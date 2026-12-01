#!/usr/bin/env python3
"""Smoke: results CTA plate deepen + JUMP/HEALTH coexist floors."""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GODOT = ROOT / "godot"
STYLE = GODOT / "ui/hud/hud_style.gd"
HUD_TSCN = GODOT / "ui/hud/match_hud.tscn"
HUD_GD = GODOT / "ui/hud/match_hud.gd"

BANNED = ("kazuya", "heihachi", "mishima", "jin kazama", "nina williams")

STYLE_MARKERS = [
    r"REMATCH_MIN",
    r"QUIT_MIN",
    r"REMATCH_FONT",
    r"QUIT_FONT",
    r"REMATCH_OUTLINE",
    r"REMATCH_CAPTION",
    r"CONTINUE_CAPTION",
    r"RESULTS_SCRIM",
    r"RESULTS_CTA_PLATE",
    r"RESULTS_CTA_PLATE_MIN",
    r"func rematch_caption",
    r"func rematch_hint",
    r"apply_rematch_cta",
    r"apply_quit_cta",
    r"apply_results_scrim",
    r"apply_results_cta_plate",
    r"_apply_pause_cta",
    r"PAUSE_RESUME_MIN",
    r"PAUSE_QUIT_MIN",
    # Shared floors stay co-present when results CTA deepen touches hud_style.
    r"JUMP_LABEL_SIZE",
    r"JUMP_PLATE_MIN",
    r"JUMP_FLASH_ALPHA",
    r"HEALTH_PLATE",
    r"HEALTH_PLATE_MIN",
    r"BAR_HEIGHT",
]

TSCN_MARKERS = [
    r'name="ResultsCtaPlate"',
    r'name="RematchButton"',
    r'name="QuitMenuButton"',
    r'name="ResultsScrim"',
    r'text = "REMATCH"',
    r'text = "QUIT TO MENU"',
    r"Vector2\(340,\s*88\)",
    r"Vector2\(340,\s*80\)",
    r"Color\(0\.02,\s*0\.04,\s*0\.07,\s*0\.86\)",
    r"Color\(0\.01,\s*0\.02,\s*0\.05,\s*0\.86\)",
]

GD_MARKERS = [
    r"results_cta_plate",
    r"apply_results_cta_plate",
    r"apply_rematch_cta",
    r"apply_quit_cta",
    r"MatchDirector\.training_mode",
    r"apply_results_hint",
]


def main() -> int:
    errors: list[str] = []
    for path in (STYLE, HUD_TSCN, HUD_GD):
        if not path.is_file():
            errors.append(f"missing {path.relative_to(ROOT)}")

    style = STYLE.read_text(encoding="utf-8") if STYLE.is_file() else ""
    tscn = HUD_TSCN.read_text(encoding="utf-8") if HUD_TSCN.is_file() else ""
    gd = HUD_GD.read_text(encoding="utf-8") if HUD_GD.is_file() else ""

    for pat in STYLE_MARKERS:
        if re.search(pat, style) is None:
            errors.append(f"hud_style.gd missing /{pat}/")
    for pat in TSCN_MARKERS:
        if re.search(pat, tscn) is None:
            errors.append(f"match_hud.tscn missing /{pat}/")
    for pat in GD_MARKERS:
        if re.search(pat, gd) is None:
            errors.append(f"match_hud.gd missing /{pat}/")

    m = re.search(r"REMATCH_MIN\s*:=\s*Vector2\(([0-9.]+),\s*([0-9.]+)\)", style)
    if m is None or float(m.group(1)) < 340.0 or float(m.group(2)) < 88.0:
        errors.append("hud_style.gd: REMATCH_MIN must be at least 340x88 (match pause)")
    m = re.search(r"QUIT_MIN\s*:=\s*Vector2\(([0-9.]+),\s*([0-9.]+)\)", style)
    if m is None or float(m.group(1)) < 340.0 or float(m.group(2)) < 80.0:
        errors.append("hud_style.gd: QUIT_MIN must be at least 340x80 (match pause)")
    m = re.search(r"RESULTS_CTA_PLATE_MIN\s*:=\s*Vector2\(([0-9.]+),\s*([0-9.]+)\)", style)
    if m is None or float(m.group(1)) < 400.0 or float(m.group(2)) < 260.0:
        errors.append("hud_style.gd: RESULTS_CTA_PLATE_MIN must be at least 400x260")
    alpha = re.search(
        r"RESULTS_CTA_PLATE\s*:=\s*Color\(\s*[0-9.]+,\s*[0-9.]+,\s*[0-9.]+,\s*([0-9.]+)\s*\)",
        style,
    )
    if alpha is None or float(alpha.group(1)) < 0.86:
        errors.append("hud_style.gd: RESULTS_CTA_PLATE alpha must be >= 0.86")
    scrim = re.search(
        r"RESULTS_SCRIM\s*:=\s*Color\(\s*[0-9.]+,\s*[0-9.]+,\s*[0-9.]+,\s*([0-9.]+)\s*\)",
        style,
    )
    if scrim is None or float(scrim.group(1)) < 0.86:
        errors.append("hud_style.gd: RESULTS_SCRIM alpha must be >= 0.86")
    m = re.search(r"REMATCH_OUTLINE\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 6:
        errors.append("hud_style.gd: REMATCH_OUTLINE must be >= 6")
    if 'CONTINUE_CAPTION := "CONTINUE"' not in style and "CONTINUE_CAPTION" not in style:
        errors.append("hud_style.gd missing CONTINUE_CAPTION")
    m = re.search(r"PAUSE_RESUME_MIN\s*:=\s*Vector2\(([0-9.]+),\s*([0-9.]+)\)", style)
    r = re.search(r"REMATCH_MIN\s*:=\s*Vector2\(([0-9.]+),\s*([0-9.]+)\)", style)
    if m and r and (m.group(1), m.group(2)) != (r.group(1), r.group(2)):
        errors.append("hud_style.gd: REMATCH_MIN should match PAUSE_RESUME_MIN floors")
    m = re.search(r"PAUSE_QUIT_MIN\s*:=\s*Vector2\(([0-9.]+),\s*([0-9.]+)\)", style)
    q = re.search(r"QUIT_MIN\s*:=\s*Vector2\(([0-9.]+),\s*([0-9.]+)\)", style)
    if m and q and (m.group(1), m.group(2)) != (q.group(1), q.group(2)):
        errors.append("hud_style.gd: QUIT_MIN should match PAUSE_QUIT_MIN floors")

    # JUMP_* (#107) + HEALTH_PLATE/BAR_HEIGHT (#106) coexistence floors.
    m = re.search(r"JUMP_LABEL_SIZE\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 30:
        errors.append("hud_style.gd: JUMP_LABEL_SIZE must remain >= 30 (coexist)")
    m = re.search(r"JUMP_FLASH_ALPHA\s*:=\s*([0-9.]+)", style)
    if m is None or not (0.3 <= float(m.group(1)) <= 0.34):
        errors.append("hud_style.gd: JUMP_FLASH_ALPHA must stay soft in [0.3, 0.34] (coexist)")
    jump_a = re.search(
        r"JUMP_PLATE\s*:=\s*Color\(\s*[0-9.]+,\s*[0-9.]+,\s*[0-9.]+,\s*([0-9.]+)\s*\)",
        style,
    )
    if jump_a is None or float(jump_a.group(1)) < 0.86:
        errors.append("hud_style.gd: JUMP_PLATE alpha must remain >= 0.86 (coexist)")
    m = re.search(r"BAR_HEIGHT\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 44:
        errors.append("hud_style.gd: BAR_HEIGHT must remain >= 44 (coexist)")
    m = re.search(r"HEALTH_PLATE_MIN\s*:=\s*Vector2\(([0-9.]+),\s*([0-9.]+)\)", style)
    if m is None or float(m.group(2)) < 104.0:
        errors.append("hud_style.gd: HEALTH_PLATE_MIN height must remain >= 104 (coexist)")
    health_a = re.search(
        r"HEALTH_PLATE\s*:=\s*Color\(\s*[0-9.]+,\s*[0-9.]+,\s*[0-9.]+,\s*([0-9.]+)\s*\)",
        style,
    )
    if health_a is None or float(health_a.group(1)) < 0.86:
        errors.append("hud_style.gd: HEALTH_PLATE alpha must remain >= 0.86 (coexist)")

    blob = (style + "\n" + tscn + "\n" + gd).lower().replace("re-tekken", "").replace("retekken", "")
    for ban in BANNED:
        if ban in blob:
            errors.append(f"banned IP string: {ban!r}")
    if "tekken" in blob:
        errors.append("banned IP token 'tekken'")

    if errors:
        print("check_results_cta_chrome: FAIL")
        for e in errors:
            print(f" - {e}")
        return 1
    print(
        "check_results_cta_chrome: OK "
        "(CTA plate 400×260 α0.86; JUMP_* + HEALTH/BAR coexist)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
