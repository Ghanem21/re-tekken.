#!/usr/bin/env python3
"""Smoke: block/stun readability — ice block rim/flash, distinct stun plate, no glow spam."""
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
    errors += must_contain(
        style,
        [
            r"STUN_LABEL_SIZE\s*:=\s*28",
            r"BLOCK_LABEL_SIZE\s*:=\s*26",
            r"STUN_LABEL_OUTLINE\s*:=\s*7",
            r"BLOCK_LABEL_OUTLINE\s*:=\s*7",
            r"BLOCK_FLASH_ALPHA\s*:=\s*0\.3",
            r"HIT_FLASH_ALPHA_MAX\s*:=\s*0\.34",
            r"func apply_stun_plate",
            r"func apply_stun_label",
            r"BLOCK_PLATE",
            r"STUN_PLATE",
        ],
    )
    m = re.search(
        r"BLOCK_FLASH_ALPHA\s*:=\s*([0-9.]+)",
        style.read_text(encoding="utf-8") if style.is_file() else "",
    )
    if m is None or float(m.group(1)) > 0.35:
        errors.append("BLOCK_FLASH_ALPHA must stay <= 0.35 (no glow spam)")
    m = re.search(
        r"HIT_FLASH_ALPHA_MAX\s*:=\s*([0-9.]+)",
        style.read_text(encoding="utf-8") if style.is_file() else "",
    )
    if m is None or float(m.group(1)) > 0.4:
        errors.append("HIT_FLASH_ALPHA_MAX must stay <= 0.4 (no glow spam)")

    juice = (GODOT / "vfx/combat_juice.gd").read_text(encoding="utf-8")
    if "HudStyle.BLOCK_FLASH_ALPHA" not in juice:
        errors.append("combat_juice.gd: block flash must use HudStyle.BLOCK_FLASH_ALPHA")
    # Hit stays on soft literal lerpf ceiling; block is a separate slower path.
    if re.search(r"lerpf\(0\.2,\s*0\.34", juice) is None and "HudStyle.HIT_FLASH_ALPHA_MAX" not in juice:
        errors.append("combat_juice.gd: hit flash must stay soft (lerpf 0.2→0.34)")
    if "_flash_decay" not in juice or "_trigger_flash" not in juice:
        errors.append("combat_juice.gd: missing _flash_decay / _trigger_flash block path")
    errors += must_contain(
        GODOT / "vfx/hit_spark_burst.gd",
        [
            r"ImpactRim",
            r"0\.18,\s*0\.55,\s*0\.78",
            r"blocked",
        ],
    )
    errors += must_contain(
        GODOT / "ui/hud/match_hud.gd",
        [
            r"stun_plate",
            r"_show_stun_cue",
            r"_hide_stun_cue",
            r"_tick_stun_cue",
            r'\"BLOCK\"',
            r'\"STUN\"',
            r"apply_stun_plate",
            r"apply_stun_label",
        ],
    )
    errors += must_contain(
        GODOT / "ui/hud/match_hud.tscn",
        [
            r'name="StunPlate"',
            r'name="StunLabel"',
        ],
    )
    # Damage popup BLOCK cue may use dedicated DAMAGE_BLOCK_* floors via apply_damage_pop.
    pop = (GODOT / "ui/hud/damage_pop.gd").read_text(encoding="utf-8")
    if "apply_damage_pop" not in pop and "BLOCK_LABEL_SIZE" not in pop and "DAMAGE_BLOCK" not in pop:
        errors.append("damage_pop.gd: BLOCK cue floors missing (apply_damage_pop / DAMAGE_BLOCK_*)")

    for rel in (
        "ui/hud/hud_style.gd",
        "ui/hud/match_hud.gd",
        "ui/hud/damage_pop.gd",
        "vfx/combat_juice.gd",
        "vfx/hit_spark_burst.gd",
    ):
        text = (GODOT / rel).read_text(encoding="utf-8").lower()
        for ban in BANNED:
            if ban in text:
                errors.append(f"{rel}: banned IP string {ban!r}")

    if errors:
        print("check_block_stun_readability: FAIL")
        for e in errors:
            print(f" - {e}")
        return 1
    print("check_block_stun_readability: OK (block rim/flash + stun plate floors)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
