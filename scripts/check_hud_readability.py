#!/usr/bin/env python3
"""Static smoke for phone-readable match HUD + audio stub wiring."""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GODOT = ROOT / "godot"

REQUIRED = [
    GODOT / "ui" / "hud" / "hud_style.gd",
    GODOT / "ui" / "hud" / "damage_pop.gd",
    GODOT / "ui" / "hud" / "match_hud.gd",
    GODOT / "ui" / "hud" / "match_hud.tscn",
    GODOT / "audio" / "combat_sfx.gd",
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
    for path in REQUIRED:
        if not path.is_file():
            errors.append(f"missing file: {path.relative_to(ROOT)}")
    if errors:
        for e in errors:
            print(e, file=sys.stderr)
        return 1

    errors += must_contain(
        GODOT / "ui" / "hud" / "hud_style.gd",
        [
            r"class_name HudStyle",
            r"apply_outlined_label",
            r"apply_health_bar",
            r"apply_banner",
            r"BANNER_SIZE",
            r"BANNER_KO",
            r"outline_size",
        ],
    )
    hud_style = (GODOT / "ui" / "hud" / "hud_style.gd").read_text(encoding="utf-8")
    m = re.search(r"BANNER_SIZE\s*:=\s*(\d+)", hud_style)
    if m is None or int(m.group(1)) < 52:
        errors.append("hud_style.gd: BANNER_SIZE must be >= 52 for phone shout readability")
    m = re.search(r"BANNER_OUTLINE\s*:=\s*(\d+)", hud_style)
    if m is None or int(m.group(1)) < 8:
        errors.append("hud_style.gd: BANNER_OUTLINE must be >= 8")
    errors += must_contain(
        GODOT / "ui" / "hud" / "damage_pop.gd",
        [r"class_name DamagePop", r"func spawn"],
    )
    errors += must_contain(
        GODOT / "ui" / "hud" / "match_hud.gd",
        [
            r"_apply_readability",
            r"DamagePop.spawn",
            r"CombatSfx",
            r"HudStyle",
            r"_show_banner",
            r"FIGHT!",
            r"ROUND",
            r"KO",
            r"BannerPlate",
        ],
    )
    errors += must_contain(
        GODOT / "ui" / "hud" / "match_hud.tscn",
        [r'name="HealthPlate"', r'name="BannerPlate"', r'name="CombatSfx"', r"combat_sfx.gd"],
    )
    errors += must_contain(
        GODOT / "audio" / "combat_sfx.gd",
        [r"class_name CombatSfx", r"play_hit", r"cue_requested"],
    )

    for rel in ("ui/hud/hud_style.gd", "ui/hud/match_hud.gd", "audio/combat_sfx.gd"):
        text = (GODOT / rel).read_text(encoding="utf-8").lower()
        for banned in ("kazuya", "heihachi", "mishima", "tekken", "electric wind"):
            if banned in text:
                errors.append(f"{rel}: banned IP string '{banned}'")

    if errors:
        for e in errors:
            print(e, file=sys.stderr)
        print(f"check_hud_readability: {len(errors)} failure(s)", file=sys.stderr)
        return 1
    print("check_hud_readability: OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
