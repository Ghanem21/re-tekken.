#!/usr/bin/env python3
"""Verify C09–C16 deeper MoveDefs: cancel windows, string_a/b, throw."""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "godot" / "characters"
FOLDERS = (
    "c09_sky_reed",
    "c10_trick_coin",
    "c11_wire_tech",
    "c12_glass_fang",
    "c13_bulwark",
    "c14_beast_jaw",
    "c15_hook_chain",
    "c16_tide_palm",
)
EXTRA = ("string_a", "string_b", "throw")
# Cross-check uniqueness against already-deepened C01–C08 names too.
ALSO_SCAN = (
    "c01_anchor_ash",
    "c02_rush_fox",
    "c03_spear_long",
    "c04_iron_hug",
    "c05_twin_stance",
    "c06_mirror_guard",
    "c07_arc_shot",
    "c08_boulder",
)


def _has_cancel_windows(text: str) -> bool:
    return "cancel_windows = PackedInt32Array(" in text and "PackedInt32Array()" not in text.split(
        "cancel_windows", 1
    )[-1].split("\n", 1)[0]


def _has_cancel_into(text: str) -> bool:
    return "cancel_into = PackedStringArray(" in text


def main() -> int:
    failed = 0
    names: dict[str, str] = {}

    for folder_name in ALSO_SCAN:
        for mid in EXTRA:
            path = ROOT / folder_name / "moves" / f"{mid}.tres"
            if not path.is_file():
                continue
            m = re.search(r'display_name\s*=\s*"(.*?)"', path.read_text(encoding="utf-8"))
            if m:
                names[m.group(1)] = f"{folder_name}/{mid}"

    for folder_name in FOLDERS:
        folder = ROOT / folder_name
        cdef = folder / "character_def.tres"
        if not cdef.is_file():
            print(f"missing {cdef}")
            failed += 1
            continue
        cdef_text = cdef.read_text(encoding="utf-8")
        for mid in EXTRA:
            path = folder / "moves" / f"{mid}.tres"
            if not path.is_file():
                print(f"{folder_name}: missing moves/{mid}.tres")
                failed += 1
                continue
            if f"moves/{mid}.tres" not in cdef_text:
                print(f"{folder_name}: character_def missing {mid}.tres ref")
                failed += 1
            text = path.read_text(encoding="utf-8")
            m = re.search(r'display_name\s*=\s*"(.*?)"', text)
            if not m:
                print(f"{folder_name}/{mid}: missing display_name")
                failed += 1
            else:
                dname = m.group(1)
                if dname in names:
                    print(
                        f"duplicate display_name '{dname}': {names[dname]} vs {folder_name}/{mid}"
                    )
                    failed += 1
                names[dname] = f"{folder_name}/{mid}"
            if mid == "throw" and "is_throw = true" not in text:
                print(f"{folder_name}/throw: is_throw not set")
                failed += 1
            if mid == "string_a" and not _has_cancel_into(text):
                print(f"{folder_name}/string_a: missing cancel_into")
                failed += 1
        for mid in ("lp", "rp", "lk"):
            path = folder / "moves" / f"{mid}.tres"
            text = path.read_text(encoding="utf-8")
            if not _has_cancel_windows(text):
                print(f"{folder_name}/{mid}: missing cancel_windows")
                failed += 1
            if not _has_cancel_into(text):
                print(f"{folder_name}/{mid}: missing cancel_into")
                failed += 1

    if failed:
        print(f"check_c09_c16_deep_kits: {failed} failure(s)")
        return 1
    print("check_c09_c16_deep_kits: OK (8 deep kits)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
