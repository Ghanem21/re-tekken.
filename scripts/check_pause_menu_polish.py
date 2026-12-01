#!/usr/bin/env python3
"""Smoke: phone-readable pause/resume chrome without clutter."""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GODOT = ROOT / "godot"

STYLE = GODOT / "ui/menus/pause_style.gd"
MENU_GD = GODOT / "ui/menus/pause_menu.gd"
MENU_TSCN = GODOT / "ui/menus/pause_menu.tscn"
VERSUS_GD = GODOT / "stages/local_versus.gd"
VERSUS_TSCN = GODOT / "stages/local_versus.tscn"
DIRECTOR = GODOT / "combat/match_director.gd"
HUD_GD = GODOT / "ui/hud/match_hud.gd"
HUD_TSCN = GODOT / "ui/hud/match_hud.tscn"
PROJECT = GODOT / "project.godot"

BANNED = ("kazuya", "heihachi", "mishima", "jin kazama", "nina williams")

STYLE_MARKERS = [
    r"class_name PauseStyle",
    r"TITLE_SIZE",
    r"BUTTON_MIN",
    r"apply_resume_button",
    r"apply_quit_button",
    r"apply_pause_resume_cta",
    r"PAUSED",
]

MENU_MARKERS = [
    r"open_pause",
    r"close_pause",
    r"toggle_pause",
    r"set_match_paused",
    r"abort_to_idle",
    r"%ResumeButton",
    r"%QuitButton",
    r"PROCESS_MODE_ALWAYS",
]

TSCN_MARKERS = [
    r'name="PauseMenu"',
    r'name="ResumeButton"',
    r'name="QuitButton"',
    r'text = "PAUSED"',
    r'text = "RESUME"',
    r'text = "QUIT TO MENU"',
    r"Vector2\(340,\s*88\)",
]


def must_contain(path: Path, patterns: list[str]) -> list[str]:
    text = path.read_text(encoding="utf-8") if path.is_file() else ""
    missing = []
    for pat in patterns:
        if re.search(pat, text) is None:
            missing.append(f"{path.relative_to(ROOT)}: missing /{pat}/")
    return missing


def main() -> int:
    errors: list[str] = []
    for path in (STYLE, MENU_GD, MENU_TSCN, VERSUS_GD, VERSUS_TSCN, DIRECTOR, HUD_GD, HUD_TSCN, PROJECT):
        if not path.is_file():
            errors.append(f"missing {path.relative_to(ROOT)}")

    errors += must_contain(STYLE, STYLE_MARKERS)
    errors += must_contain(MENU_GD, MENU_MARKERS)
    errors += must_contain(MENU_TSCN, TSCN_MARKERS)
    errors += must_contain(
        VERSUS_GD,
        [r"PauseMenu", r"bind_pause", r"toggle_pause"],
    )
    errors += must_contain(VERSUS_TSCN, [r"pause_menu\.tscn", r'name="PauseMenu"'])
    errors += must_contain(
        DIRECTOR,
        [r"match_paused", r"set_match_paused", r"abort_to_idle"],
    )
    errors += must_contain(HUD_GD, [r"bind_pause", r"PauseButton", r"_on_pause_pressed"])
    errors += must_contain(HUD_TSCN, [r'name="PauseButton"', r'text = "PAUSE"'])
    errors += must_contain(PROJECT, [r"(?m)^pause=\{"])

    style = STYLE.read_text(encoding="utf-8") if STYLE.is_file() else ""
    m = re.search(r"TITLE_SIZE\s*:=\s*(\d+)", style)
    if m is None or int(m.group(1)) < 48:
        errors.append("pause_style.gd: TITLE_SIZE must be >= 48")
    if "HudStyle.apply_pause_resume_cta" not in style:
        errors.append("pause_style.gd should delegate resume CTA to HudStyle floors")
    m = re.search(r"BUTTON_FONT\s*:=\s*HudStyle\.PAUSE_RESUME_FONT|BUTTON_FONT\s*:=\s*(\d+)", style)
    if m is None:
        errors.append("pause_style.gd: BUTTON_FONT floor missing")
    elif m.lastindex and m.group(1) is not None and int(m.group(1)) < 28:
        errors.append("pause_style.gd: BUTTON_FONT must be >= 28")
    m = re.search(
        r"BUTTON_MIN\s*:=\s*HudStyle\.PAUSE_RESUME_MIN|BUTTON_MIN\s*:=\s*Vector2\(([0-9.]+),\s*([0-9.]+)\)",
        style,
    )
    if m is None:
        errors.append("pause_style.gd: BUTTON_MIN floor missing")
    elif m.lastindex and m.group(1) is not None:
        if float(m.group(1)) < 340.0 or float(m.group(2)) < 88.0:
            errors.append("pause_style.gd: BUTTON_MIN must be at least 340x88 for phone thumbs")

    blob = ""
    for path in (STYLE, MENU_GD, MENU_TSCN):
        if path.is_file():
            blob += "\n" + path.read_text(encoding="utf-8")
    blob = blob.lower().replace("re-tekken", "").replace("retekken", "")
    for ban in BANNED:
        if ban in blob:
            errors.append(f"banned IP string: {ban!r}")
    if "tekken" in blob:
        errors.append("banned IP token 'tekken'")

    if errors:
        print("check_pause_menu_polish: FAIL")
        for e in errors:
            print(f" - {e}")
        return 1
    print("check_pause_menu_polish: OK (pause/resume chrome)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
