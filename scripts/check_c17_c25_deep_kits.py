#!/usr/bin/env python3
"""Verify C17–C25 deeper MoveDefs: cancel windows, string_a/b, throw."""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "godot" / "characters"
FOLDERS = (
    "c17_ember_crown",
    "c18_frost_needle",
    "c19_drum_pulse",
    "c20_clay_forge",
    "c21_sovereign_veil",
    "c22_depth_coil",
    "c23_root_judge",
    "c24_ghost_frame",
    "c25_mask_lottery",
)
EXTRA = ("string_a", "string_b", "throw")
BANNED = ("kazuya", "heihachi", "mishima", "tekken", "electric wind", "devil gene")


def _has_cancel_windows(text: str) -> bool:
    line = text.split("cancel_windows", 1)[-1].split("\n", 1)[0] if "cancel_windows" in text else ""
    return "cancel_windows = PackedInt32Array(" in text and "PackedInt32Array()" not in line


def _has_cancel_into(text: str) -> bool:
    return "cancel_into = PackedStringArray(" in text


def main() -> int:
    failed = 0
    names: dict[str, str] = {}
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
            low = text.lower()
            for banned in BANNED:
                if banned in low:
                    print(f"{folder_name}/{mid}: banned IP string '{banned}'")
                    failed += 1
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
        print(f"check_c17_c25_deep_kits: {failed} failure(s)")
        return 1
    print("check_c17_c25_deep_kits: OK (9 deep kits)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
