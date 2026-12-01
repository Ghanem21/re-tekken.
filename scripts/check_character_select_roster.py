#!/usr/bin/env python3
"""Smoke: character select catalog paths + bible public names + color fields."""

from __future__ import annotations

import csv
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GODOT = ROOT / "godot"
CSV_PATH = ROOT / "design" / "roster.csv"

FOLDERS = [
    "c01_anchor_ash",
    "c02_rush_fox",
    "c03_spear_long",
    "c04_iron_hug",
    "c05_twin_stance",
    "c06_mirror_guard",
    "c07_arc_shot",
    "c08_boulder",
    "c09_sky_reed",
    "c10_trick_coin",
    "c11_wire_tech",
    "c12_glass_fang",
    "c13_bulwark",
    "c14_beast_jaw",
    "c15_hook_chain",
    "c16_tide_palm",
    "c17_ember_crown",
    "c18_frost_needle",
    "c19_drum_pulse",
    "c20_clay_forge",
    "c21_sovereign_veil",
    "c22_depth_coil",
    "c23_root_judge",
    "c24_ghost_frame",
    "c25_mask_lottery",
]

REQUIRED_UI = [
    GODOT / "ui/menus/character_select.tscn",
    GODOT / "ui/menus/character_select.gd",
    GODOT / "ui/menus/character_select_cell.gd",
    GODOT / "ui/menus/character_portrait_stub.gd",
    GODOT / "characters/_shared/silhouette_visual.gd",
    GODOT / "characters/_shared/roster_catalog.gd",
    GODOT / "app/match_setup.gd",
]

REQUIRED_SELECT_MARKERS = [
    (GODOT / "ui/menus/character_select.tscn", [r'name="CpuToggle"', r"CheckButton"]),
    (GODOT / "app/match_setup.gd", [r"p2_is_cpu"]),
]


def parse_tres_field(text: str, key: str) -> str | None:
    m = re.search(rf'^{re.escape(key)}\s*=\s*"([^"]*)"', text, re.M)
    if m:
        return m.group(1)
    m = re.search(rf"^{re.escape(key)}\s*=\s*(.+)$", text, re.M)
    return m.group(1).strip() if m else None


def color_is_muddy_gray(color_line: str | None) -> bool:
    if not color_line:
        return True
    nums = [float(x) for x in re.findall(r"[-+]?\d*\.?\d+", color_line)]
    if len(nums) < 3:
        return True
    r, g, b = nums[0], nums[1], nums[2]
    # Reject near-neutral mid grays with low chroma (muddy capsule look).
    chroma = max(r, g, b) - min(r, g, b)
    mid = (r + g + b) / 3.0
    return chroma < 0.08 and 0.25 <= mid <= 0.65


def main() -> int:
    errors: list[str] = []
    for path in REQUIRED_UI:
        if not path.is_file():
            errors.append(f"missing UI file: {path.relative_to(ROOT)}")

    boot = (GODOT / "app/boot.gd").read_text(encoding="utf-8")
    menu = (GODOT / "ui/menus/main_menu.gd").read_text(encoding="utf-8")
    if "main_menu.tscn" not in boot:
        errors.append("boot.gd does not route to main_menu.tscn")
    if "character_select.tscn" not in menu:
        errors.append("main_menu.gd does not route to character_select.tscn")

    project = (GODOT / "project.godot").read_text(encoding="utf-8")
    if "MatchSetup=" not in project:
        errors.append("project.godot missing MatchSetup autoload")

    with CSV_PATH.open(newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    if len(rows) != 25:
        errors.append(f"roster.csv expected 25 rows, got {len(rows)}")

    by_id = {r["id"].lower(): r for r in rows}
    for folder in FOLDERS:
        cid = folder.split("_", 1)[0]
        tres_path = GODOT / "characters" / folder / "character_def.tres"
        if not tres_path.is_file():
            errors.append(f"missing {tres_path.relative_to(ROOT)}")
            continue
        text = tres_path.read_text(encoding="utf-8")
        public_name = parse_tres_field(text, "public_name")
        expected = by_id.get(cid, {}).get("public_name")
        if expected and public_name != expected:
            errors.append(f"{cid}: public_name {public_name!r} != bible/csv {expected!r}")
        for key in ("base_color", "accent_color", "punch_color", "silhouette_kind"):
            if parse_tres_field(text, key) is None:
                errors.append(f"{cid}: missing {key}")
        if color_is_muddy_gray(parse_tres_field(text, "base_color")) and color_is_muddy_gray(
            parse_tres_field(text, "accent_color")
        ):
            errors.append(f"{cid}: base+accent look muddy gray (visual mandate fail)")

    catalog = (GODOT / "characters/_shared/roster_catalog.gd").read_text(encoding="utf-8")
    for folder in FOLDERS:
        if folder not in catalog:
            errors.append(f"RosterCatalog missing folder {folder}")

    for path, patterns in REQUIRED_SELECT_MARKERS:
        text = path.read_text(encoding="utf-8")
        for pat in patterns:
            if re.search(pat, text, re.M) is None:
                errors.append(f"{path.relative_to(ROOT)}: missing /{pat}/")

    if errors:
        print("FAIL")
        for e in errors:
            print(f" - {e}")
        return 1
    print("OK: character select roster smoke passed (25 defs, UI wiring, colors)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
