#!/usr/bin/env python3
"""Smoke: results REMATCH/QUIT CTAs match pause HudStyle floors."""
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
    r"RESULTS_SCRIM",
    r"apply_rematch_cta",
    r"apply_quit_cta",
    r"apply_results_scrim",
    r"_apply_pause_cta",
    r"PAUSE_RESUME_MIN",
    r"PAUSE_QUIT_MIN",
]

TSCN_MARKERS = [
    r'name="RematchButton"',
    r'name="QuitMenuButton"',
    r'name="ResultsScrim"',
    r'text = "REMATCH"',
    r'text = "QUIT TO MENU"',
    r"Vector2\(340,\s*88\)",
    r"Vector2\(340,\s*80\)",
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
    if "apply_rematch_cta" not in gd or "apply_quit_cta" not in gd:
        errors.append("match_hud.gd should wire rematch/quit HudStyle CTAs")

    m = re.search(r"REMATCH_MIN\s*:=\s*Vector2\(([0-9.]+),\s*([0-9.]+)\)", style)
    if m is None or float(m.group(1)) < 340.0 or float(m.group(2)) < 88.0:
        errors.append("hud_style.gd: REMATCH_MIN must be at least 340x88 (match pause)")
    m = re.search(r"QUIT_MIN\s*:=\s*Vector2\(([0-9.]+),\s*([0-9.]+)\)", style)
    if m is None or float(m.group(1)) < 340.0 or float(m.group(2)) < 80.0:
        errors.append("hud_style.gd: QUIT_MIN must be at least 340x80 (match pause)")
    m = re.search(r"PAUSE_RESUME_MIN\s*:=\s*Vector2\(([0-9.]+),\s*([0-9.]+)\)", style)
    r = re.search(r"REMATCH_MIN\s*:=\s*Vector2\(([0-9.]+),\s*([0-9.]+)\)", style)
    if m and r and (m.group(1), m.group(2)) != (r.group(1), r.group(2)):
        errors.append("hud_style.gd: REMATCH_MIN should match PAUSE_RESUME_MIN floors")
    m = re.search(r"PAUSE_QUIT_MIN\s*:=\s*Vector2\(([0-9.]+),\s*([0-9.]+)\)", style)
    q = re.search(r"QUIT_MIN\s*:=\s*Vector2\(([0-9.]+),\s*([0-9.]+)\)", style)
    if m and q and (m.group(1), m.group(2)) != (q.group(1), q.group(2)):
        errors.append("hud_style.gd: QUIT_MIN should match PAUSE_QUIT_MIN floors")
    if "0.01, 0.02, 0.05, 0.84" not in style.replace(" ", ""):
        # tolerate spacing variants
        if re.search(r"RESULTS_SCRIM\s*:=\s*Color\(0\.01,\s*0\.02,\s*0\.05,\s*0\.84\)", style) is None:
            errors.append("hud_style.gd: RESULTS_SCRIM should match quiet pause scrim")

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
    print("check_results_cta_chrome: OK (REMATCH/QUIT match pause floors)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
