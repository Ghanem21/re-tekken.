#!/usr/bin/env python3
"""Static smoke for phone-readable dual-fighter fight camera framing."""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GODOT = ROOT / "godot"

REQUIRED = [
    GODOT / "stages" / "fight_camera.gd",
    GODOT / "stages" / "local_versus.gd",
    GODOT / "stages" / "local_versus.tscn",
    GODOT / "vfx" / "combat_juice.gd",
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
        GODOT / "stages" / "fight_camera.gd",
        [
            r"class_name FightCamera",
            r"BASE_FOV",
            r"MIN_Z",
            r"MAX_Z",
            r"SIDE_PADDING",
            r"PUNCH_FOV_MAX",
            r"clamp_punch_offset",
            r"static func framing",
            r"static func apply",
            r"_z_to_fit_half_span",
        ],
    )
    cam = (GODOT / "stages" / "fight_camera.gd").read_text(encoding="utf-8")
    m = re.search(r"BASE_FOV\s*:=\s*([0-9.]+)", cam)
    if m is None or float(m.group(1)) < 54.0:
        errors.append("fight_camera.gd: BASE_FOV must be >= 54 for phone dual-fighter framing")
    m = re.search(r"MIN_Z\s*:=\s*([0-9.]+)", cam)
    if m is None or float(m.group(1)) < 7.5:
        errors.append("fight_camera.gd: MIN_Z must be >= 7.5")
    m = re.search(r"MAX_Z\s*:=\s*([0-9.]+)", cam)
    if m is None or float(m.group(1)) < 13.0:
        errors.append("fight_camera.gd: MAX_Z must be >= 13 so far separations stay readable")
    m = re.search(r"SIDE_PADDING\s*:=\s*([0-9.]+)", cam)
    if m is None or float(m.group(1)) < 1.5:
        errors.append("fight_camera.gd: SIDE_PADDING must be >= 1.5 meters")

    errors += must_contain(
        GODOT / "stages" / "local_versus.gd",
        [r"FightCamera\.apply", r"set_framing_fov", r"consume_punch_offset"],
    )
    errors += must_contain(
        GODOT / "vfx" / "combat_juice.gd",
        [r"func set_framing_fov", r"consume_punch_offset", r"_framing_fov"],
    )
    errors += must_contain(
        GODOT / "stages" / "local_versus.tscn",
        [r'name="Camera3D"', r"fov = 56"],
    )

    if errors:
        print(f"check_fight_camera: {len(errors)} failure(s)", file=sys.stderr)
        for e in errors:
            print(e, file=sys.stderr)
        return 1
    print("check_fight_camera: OK (phone dual-fighter framing floors)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
