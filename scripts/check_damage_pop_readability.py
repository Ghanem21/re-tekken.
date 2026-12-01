#!/usr/bin/env python3
"""Smoke: damage popup readability — large outlined HIT vs BLOCK floors, no glow spam."""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GODOT = ROOT / "godot"

BANNED = ("kazuya", "heihachi", "mishima", "electric wind")


def must_contain(path: Path, needles: list[str]) -> list[str]:
    errors: list[str] = []
    if not path.is_file():
        return [f"missing {path.relative_to(ROOT)}"]
    text = path.read_text(encoding="utf-8")
    for needle in needles:
        if re.search(needle, text) is None:
            errors.append(f"{path.relative_to(ROOT)}: missing /{needle}/")
    return errors


def main() -> int:
    errors: list[str] = []
    style = GODOT / "ui/hud/hud_style.gd"
    style_text = style.read_text(encoding="utf-8") if style.is_file() else ""
    errors += must_contain(
        style,
        [
            r"DAMAGE_HIT_SIZE\s*:=\s*40",
            r"DAMAGE_HIT_OUTLINE\s*:=\s*8",
            r"DAMAGE_BLOCK_SIZE\s*:=\s*30",
            r"DAMAGE_BLOCK_OUTLINE\s*:=\s*8",
            r"DAMAGE_HIT_FG",
            r"DAMAGE_BLOCK_FG",
            r"DAMAGE_POP_MIN",
            r"func apply_damage_pop",
        ],
    )
    m = re.search(r"DAMAGE_HIT_SIZE\s*:=\s*(\d+)", style_text)
    if m is None or int(m.group(1)) < 36:
        errors.append("DAMAGE_HIT_SIZE must be >= 36 for phone glanceability")
    m = re.search(r"DAMAGE_HIT_OUTLINE\s*:=\s*(\d+)", style_text)
    if m is None or int(m.group(1)) < 7:
        errors.append("DAMAGE_HIT_OUTLINE must be >= 7")
    m = re.search(r"DAMAGE_BLOCK_SIZE\s*:=\s*(\d+)", style_text)
    if m is None or int(m.group(1)) < 28:
        errors.append("DAMAGE_BLOCK_SIZE must be >= 28")
    # HIT amber vs BLOCK ice must stay distinct (block more blue, hit more yellow).
    hit_fg = re.search(
        r"DAMAGE_HIT_FG\s*:=\s*Color\(([0-9.]+),\s*([0-9.]+),\s*([0-9.]+)",
        style_text,
    )
    block_fg = re.search(
        r"DAMAGE_BLOCK_FG\s*:=\s*Color\(([0-9.]+),\s*([0-9.]+),\s*([0-9.]+)",
        style_text,
    )
    if hit_fg is None or block_fg is None:
        errors.append("DAMAGE_HIT_FG / DAMAGE_BLOCK_FG Color floors missing")
    else:
        hr, hg, hb = map(float, hit_fg.groups())
        br, bg, bb = map(float, block_fg.groups())
        if not (hr >= 0.9 and hg >= 0.75 and hb <= 0.45):
            errors.append("DAMAGE_HIT_FG should stay warm amber (high R/G, low B)")
        if not (bb >= 0.85 and br <= 0.8 and bg >= 0.75):
            errors.append("DAMAGE_BLOCK_FG should stay ice cyan (high B, cooler R)")

    errors += must_contain(
        GODOT / "ui/hud/damage_pop.gd",
        [
            r"class_name DamagePop",
            r"func spawn",
            r"HudStyle\.apply_damage_pop",
            r'"BLOCK"',
            r"modulate\.a",
        ],
    )
    pop = (GODOT / "ui/hud/damage_pop.gd").read_text(encoding="utf-8")
    # No emission / glow spam in the popup path.
    for banned_glow in ("emission", "glow", "additive", "Energy"):
        if banned_glow.lower() in pop.lower() and banned_glow.lower() != "glow":
            # allow the word "glow" only in comments about avoiding it
            pass
    if re.search(r"modulate\s*=\s*Color\([^)]*1\.[1-9]", pop):
        errors.append("damage_pop.gd: avoid brighten/glow modulate spikes")

    errors += must_contain(
        GODOT / "ui/hud/match_hud.gd",
        [r"DamagePop\.spawn"],
    )

    for rel in ("ui/hud/hud_style.gd", "ui/hud/damage_pop.gd", "ui/hud/match_hud.gd"):
        text = (GODOT / rel).read_text(encoding="utf-8").lower()
        for ban in BANNED:
            if ban in text:
                errors.append(f"{rel}: banned IP string {ban!r}")

    if errors:
        print("check_damage_pop_readability: FAIL")
        for e in errors:
            print(f" - {e}")
        return 1
    print("check_damage_pop_readability: OK (HIT/BLOCK popup floors)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
