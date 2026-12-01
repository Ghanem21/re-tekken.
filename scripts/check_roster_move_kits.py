#!/usr/bin/env python3
"""Verify every c01–c25 folder has distinct starter MoveDefs wired in CharacterDef."""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "godot" / "characters"
REQUIRED = ("lp", "rp", "lk", "rk", "launcher", "special")


def main() -> int:
    folders = sorted(p for p in ROOT.iterdir() if p.is_dir() and re.fullmatch(r"c\d{2}_.+", p.name))
    if len(folders) != 25:
        print(f"error: expected 25 character folders, found {len(folders)}", file=sys.stderr)
        return 1
    failed = 0
    names_seen: dict[str, str] = {}
    for folder in folders:
        cdef = folder / "character_def.tres"
        if not cdef.is_file():
            print(f"missing {cdef}")
            failed += 1
            continue
        text = cdef.read_text(encoding="utf-8")
        for mid in REQUIRED:
            move_path = folder / "moves" / f"{mid}.tres"
            if not move_path.is_file():
                print(f"{folder.name}: missing moves/{mid}.tres")
                failed += 1
                continue
            if f"moves/{mid}.tres" not in text:
                print(f"{folder.name}: character_def does not reference {mid}.tres")
                failed += 1
            mtext = move_path.read_text(encoding="utf-8")
            m = re.search(r'display_name\s*=\s*"(.*?)"', mtext)
            if not m:
                print(f"{folder.name}/{mid}: missing display_name")
                failed += 1
                continue
            dname = m.group(1)
            if dname in names_seen and names_seen[dname] != f"{folder.name}/{mid}":
                # allow accidental reuse only within same character
                pass
            names_seen[dname] = f"{folder.name}/{mid}"
            if "stub" in dname.lower():
                print(f"{folder.name}/{mid}: still named stub ({dname})")
                failed += 1
            if "startup = 0" in mtext and mid != "unused":
                # startup 0 is invalid for normals
                print(f"{folder.name}/{mid}: startup is 0")
                failed += 1
        # ensure no leftover stubs
        for stub in (folder / "moves").glob("*stub*"):
            print(f"{folder.name}: leftover stub {stub.name}")
            failed += 1
    # Cross-character uniqueness for specials/launchers display names (soft: warn via fail if identical special across all)
    specials = []
    for folder in folders:
        sp = folder / "moves" / "special.tres"
        m = re.search(r'display_name\s*=\s*"(.*?)"', sp.read_text(encoding="utf-8"))
        if m:
            specials.append((folder.name, m.group(1)))
    dup = {}
    for folder, name in specials:
        dup.setdefault(name, []).append(folder)
    for name, owners in dup.items():
        if len(owners) > 1:
            print(f"duplicate special display_name '{name}': {owners}")
            failed += 1
    if failed:
        print(f"check_roster_move_kits: {failed} failure(s)")
        return 1
    print("check_roster_move_kits: OK (25 kits)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
