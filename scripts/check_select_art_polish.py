#!/usr/bin/env python3
"""Smoke: select-screen portrait presence + material polish for kid readability."""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GODOT = ROOT / "godot"

BANNED = ("kazuya", "heihachi", "mishima", "jin kazama", "nina williams")

REQUIRED = [
    GODOT / "ui/menus/character_portrait_stub.gd",
    GODOT / "ui/menus/character_select_cell.gd",
    GODOT / "ui/menus/character_select.tscn",
    GODOT / "characters/_shared/silhouette_visual.gd",
]

PORTRAIT_MARKERS = [
    r"show_codename",
    r"compact",
    r"_draw_material_sheen",
    r"_draw_studio_wash",
    r"_draw_emissive_glow",
    r"_draw_empty",
    r"accent_roughness",
    r"accent_metallic",
    r"punch_emissive",
    r"body_w \* 1\.12",
    r"0\.78",
]

CELL_MARKERS = [
    r"compact\s*=\s*true",
    r"HudStyle\.apply_select_cell",
]

SILHOUETTE_MARKERS = [
    r"_boost_accent_contrast",
    r"_boost_punch_contrast",
    r"clearcoat_enabled",
    r"_rgb_distance",
    r"_attach_body_outline",
    r"OUTLINE_NAME",
    r"MIN_PUNCH_EMISSIVE",
    r"CULL_FRONT",
    r"OUTLINE_GROW",
]

SELECT_MARKERS = [
    r"show_codename\s*=\s*true",
    r"Vector2\(228,\s*288\)",
]


def main() -> int:
    errors: list[str] = []
    for path in REQUIRED:
        if not path.is_file():
            errors.append(f"missing {path.relative_to(ROOT)}")

    portrait = (GODOT / "ui/menus/character_portrait_stub.gd").read_text(encoding="utf-8")
    for pat in PORTRAIT_MARKERS:
        if re.search(pat, portrait) is None:
            errors.append(f"character_portrait_stub.gd missing /{pat}/")

    cell = (GODOT / "ui/menus/character_select_cell.gd").read_text(encoding="utf-8")
    for pat in CELL_MARKERS:
        if re.search(pat, cell) is None:
            errors.append(f"character_select_cell.gd missing /{pat}/")

    sil = (GODOT / "characters/_shared/silhouette_visual.gd").read_text(encoding="utf-8")
    for pat in SILHOUETTE_MARKERS:
        if re.search(pat, sil) is None:
            errors.append(f"silhouette_visual.gd missing /{pat}/")
    if "_rgb_distance" not in sil:
        errors.append("silhouette_visual.gd missing _rgb_distance helper (Godot 4.3 Color has no distance_to)")
    if re.search(r"(?<![_\w])\w+\.distance_to\(", sil) and "Vector3(" not in sil:
        pass

    select = (GODOT / "ui/menus/character_select.tscn").read_text(encoding="utf-8")
    for pat in SELECT_MARKERS:
        if re.search(pat, select) is None:
            errors.append(f"character_select.tscn missing /{pat}/")

    select_gd = (GODOT / "ui/menus/character_select.gd").read_text(encoding="utf-8")
    if "def.codename" not in select_gd:
        errors.append("character_select.gd should surface codename on side meta")

    # Hygiene scan on scripts only (scene UIDs / brand title may contain working-title slug).
    for path in [
        GODOT / "ui/menus/character_portrait_stub.gd",
        GODOT / "ui/menus/character_select_cell.gd",
        GODOT / "ui/menus/character_select.gd",
        GODOT / "characters/_shared/silhouette_visual.gd",
    ]:
        text = path.read_text(encoding="utf-8").lower().replace("re-tekken", "")
        for ban in BANNED:
            if ban in text:
                errors.append(f"{path.relative_to(ROOT)}: banned IP string {ban!r}")
        if re.search(r"(?<!re-)tekken", text):
            errors.append(f"{path.relative_to(ROOT)}: banned IP token 'tekken'")

    if errors:
        print("check_select_art_polish: FAIL")
        for e in errors:
            print(f" - {e}")
        return 1
    print("check_select_art_polish: OK (portrait presence + material polish)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
