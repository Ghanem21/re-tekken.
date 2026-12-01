#!/usr/bin/env python3
"""Smoke: C01–C25 inverted-hull Outline shells — stronger edge, no glow spam, Mobile-safe."""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GODOT = ROOT / "godot"
SIL = GODOT / "characters/_shared/silhouette_visual.gd"

BANNED = ("kazuya", "heihachi", "mishima", "electric wind")


def main() -> int:
    errors: list[str] = []
    if not SIL.is_file():
        print("check_character_outline_readability: FAIL")
        print(f" - missing {SIL.relative_to(ROOT)}")
        return 1

    text = SIL.read_text(encoding="utf-8")
    for needle in (
        "OUTLINE_NAME",
        "_attach_body_outline",
        "CULL_FRONT",
        "SHADING_MODE_UNSHADED",
        "OUTLINE_GROW",
        "OUTLINE_COLOR",
        "emission_enabled = false",
        "TRANSPARENCY_DISABLED",
        "DISTANCE_FADE_DISABLED",
        "proximity_fade_enabled = false",
    ):
        if needle not in text:
            errors.append(f"silhouette_visual.gd missing {needle}")

    mx = re.search(r"OUTLINE_GROW_X\s*:=\s*([0-9.]+)", text)
    my = re.search(r"OUTLINE_GROW_Y\s*:=\s*([0-9.]+)", text)
    mz = re.search(r"OUTLINE_GROW_Z\s*:=\s*([0-9.]+)", text)
    if mx is None or float(mx.group(1)) < 1.18:
        errors.append("OUTLINE_GROW_X must be >= 1.18 for phone fight-cam edge")
    if my is None or float(my.group(1)) < 1.1:
        errors.append("OUTLINE_GROW_Y must be >= 1.10")
    if mz is None or float(mz.group(1)) < 1.18:
        errors.append("OUTLINE_GROW_Z must be >= 1.18")

    # Cap grow so shells stay Mobile-friendly (no huge second body).
    if mx is not None and float(mx.group(1)) > 1.35:
        errors.append("OUTLINE_GROW_X must stay <= 1.35 (no oversized hull spam)")
    if my is not None and float(my.group(1)) > 1.28:
        errors.append("OUTLINE_GROW_Y must stay <= 1.28")

    color = re.search(
        r"OUTLINE_COLOR\s*:=\s*Color\(([0-9.]+),\s*([0-9.]+),\s*([0-9.]+)",
        text,
    )
    if color is None:
        errors.append("OUTLINE_COLOR Color floors missing")
    else:
        r, g, b = map(float, color.groups())
        if max(r, g, b) > 0.08:
            errors.append("OUTLINE_COLOR must stay near-black (max channel <= 0.08)")

    # Outline path must not enable emission / glow (scope only _attach_body_outline).
    m_attach = re.search(
        r"static func _attach_body_outline\([\s\S]*?\nstatic func ",
        text,
    )
    attach_body = m_attach.group(0) if m_attach else ""
    if "emission_energy" in attach_body or re.search(
        r"emission_enabled\s*=\s*true", attach_body
    ):
        errors.append("outline shell must not enable emission (no glow spam)")
    if "emission_enabled = false" not in attach_body:
        errors.append("outline shell must explicitly disable emission")

    # Roster defs C01–C25 still present so outline applies to full cast.
    missing_ids: list[str] = []
    for i in range(1, 26):
        cid = f"c{i:02d}"
        matches = list((GODOT / "characters").glob(f"{cid}_*/character_def.tres"))
        if not matches:
            matches = list((GODOT / "characters").glob(f"{cid}_*/*.tres"))
        if not matches:
            # Fall back: any folder for id
            folders = list((GODOT / "characters").glob(f"{cid}_*"))
            if not folders:
                missing_ids.append(cid)
    if missing_ids:
        errors.append(f"missing character folders for outline coverage: {', '.join(missing_ids)}")

    blob = text.lower()
    for ban in BANNED:
        if ban in blob:
            errors.append(f"banned IP string {ban!r}")

    if errors:
        print("check_character_outline_readability: FAIL")
        for e in errors:
            print(f" - {e}")
        return 1
    print("check_character_outline_readability: OK (C01–C25 inverted-hull Outline floors)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
