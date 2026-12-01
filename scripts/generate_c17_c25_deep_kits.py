#!/usr/bin/env python3
"""Author deeper C17–C25 MoveDefs: cancel windows, string_a/b, throw. Idempotent."""
from __future__ import annotations

import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
SPEC = importlib.util.spec_from_file_location(
    "gen_c01", HERE / "generate_c01_c08_deep_kits.py"
)
assert SPEC and SPEC.loader
GEN = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(GEN)

# Wave C: late launch + bosses + secrets — bible signature names, original IP only.
KITS: dict[str, dict] = {
    "c17_ember_crown": {
        "string_a": ("Ember March Hit", 6, 2, 12, 72.0, 1.15, 16, 3.4, False),
        "string_b": ("Crown Elbow", 7, 3, 15, 105.0, 1.2, 20, 4.6, True),
        "throw": ("Pilgrim Throw", 6, 2, 20, 145.0, 0.6, 0, 1.35, True),
        "lp_into": ("string_a", "rp", "throw"),
        "rp_into": ("string_b", "rk"),
        "lk_into": ("string_a",),
        "string_a_into": ("string_b", "special"),
    },
    "c18_frost_needle": {
        "string_a": ("Measure Step", 5, 2, 11, 58.0, 1.4, 14, 2.7, False),
        "string_b": ("Rail Kick", 6, 3, 14, 90.0, 1.45, 18, 3.8, True),
        "throw": ("Frost Clinch", 7, 2, 19, 125.0, 0.58, 0, 1.15, True),
        "lp_into": ("string_a", "rp"),
        "rp_into": ("string_b", "special"),
        "lk_into": ("string_a",),
        "string_a_into": ("string_b", "launcher"),
    },
    "c19_drum_pulse": {
        "string_a": ("Pulse String", 4, 2, 9, 50.0, 1.05, 13, 2.8, False),
        "string_b": ("Offbeat Finish", 5, 3, 12, 82.0, 1.1, 16, 3.9, True),
        "throw": ("Drum Throw", 5, 2, 17, 128.0, 0.52, 0, 1.2, True),
        "lp_into": ("string_a", "rp", "throw"),
        "rp_into": ("string_b", "lk"),
        "lk_into": ("string_a", "string_b"),
        "string_a_into": ("string_b", "special"),
    },
    "c20_clay_forge": {
        "string_a": ("Anvil Mid Chain", 6, 2, 13, 78.0, 1.1, 16, 3.5, False),
        "string_b": ("Clay Armor Drive", 8, 3, 17, 110.0, 1.15, 21, 4.8, True),
        "throw": ("Guild Slam", 5, 2, 22, 165.0, 0.68, 0, 1.55, True),
        "lp_into": ("string_a", "throw", "rp"),
        "rp_into": ("string_b", "throw"),
        "lk_into": ("throw", "string_a"),
        "string_a_into": ("throw", "string_b"),
    },
    "c21_sovereign_veil": {
        "string_a": ("Commissioner’s Tax", 6, 2, 12, 80.0, 1.2, 16, 3.6, False),
        "string_b": ("Soft Lock Mid", 7, 3, 15, 115.0, 1.25, 20, 4.7, True),
        "throw": ("Decree Throw", 6, 2, 21, 155.0, 0.62, 0, 1.4, True),
        "lp_into": ("string_a", "rp", "special"),
        "rp_into": ("string_b", "launcher"),
        "lk_into": ("string_a", "throw"),
        "string_a_into": ("string_b", "special"),
    },
    "c22_depth_coil": {
        "string_a": ("Coil Dash Hit", 5, 2, 10, 62.0, 1.15, 14, 3.2, False),
        "string_b": ("Delayed Breach", 7, 3, 14, 98.0, 1.2, 18, 4.3, True),
        "throw": ("Pressure Grab", 6, 2, 19, 140.0, 0.58, 0, 1.3, True),
        "lp_into": ("string_a", "rp", "special"),
        "rp_into": ("string_b", "rk"),
        "lk_into": ("string_a",),
        "string_a_into": ("string_b", "special"),
    },
    "c23_root_judge": {
        "string_a": ("Silt Armor Tap", 6, 2, 13, 74.0, 1.1, 16, 3.3, False),
        "string_b": ("Judgment Mid", 8, 3, 16, 108.0, 1.2, 20, 4.5, True),
        "throw": ("Compact Seal", 7, 2, 23, 150.0, 0.65, 0, 1.45, True),
        "lp_into": ("string_a", "rp", "throw"),
        "rp_into": ("string_b", "special"),
        "lk_into": ("string_a", "throw"),
        "string_a_into": ("string_b", "launcher"),
    },
    "c24_ghost_frame": {
        "string_a": ("Afterimage Hit", 5, 2, 11, 56.0, 1.15, 14, 2.9, False),
        "string_b": ("Desync Feint Strike", 6, 3, 13, 88.0, 1.2, 17, 3.7, True),
        "throw": ("Null Throw", 6, 2, 18, 132.0, 0.55, 0, 1.25, True),
        "lp_into": ("string_a", "rp", "special"),
        "rp_into": ("string_b", "lk"),
        "lk_into": ("string_a", "string_b"),
        "string_a_into": ("string_b", "launcher"),
    },
    "c25_mask_lottery": {
        "string_a": ("Carnival Mix", 5, 2, 10, 60.0, 1.1, 14, 3.0, False),
        "string_b": ("Curtain Call", 6, 3, 14, 95.0, 1.15, 18, 4.1, True),
        "throw": ("Lottery Throw", 5, 2, 18, 138.0, 0.55, 0, 1.28, True),
        "lp_into": ("string_a", "rp", "throw"),
        "rp_into": ("string_b", "special"),
        "lk_into": ("string_a", "throw"),
        "string_a_into": ("string_b", "special"),
    },
}


def main() -> int:
    for folder_name, kit in KITS.items():
        folder = GEN.ROOT / folder_name
        moves = folder / "moves"
        assert moves.is_dir(), folder

        sa = kit["string_a"]
        sb = kit["string_b"]
        th = kit["throw"]

        GEN._write_move(
            moves / "string_a.tres",
            move_id="string_a",
            display_name=sa[0],
            startup=sa[1],
            active=sa[2],
            recovery=sa[3],
            damage=sa[4],
            reach=sa[5],
            hitstun=sa[6],
            knockback=sa[7],
            knockdown=sa[8],
            cancel_into=kit["string_a_into"],
            cancel_windows=GEN._window_frames(sa[1], sa[2], sa[3]),
            y=1.15,
            boost=1.2,
        )
        GEN._write_move(
            moves / "string_b.tres",
            move_id="string_b",
            display_name=sb[0],
            startup=sb[1],
            active=sb[2],
            recovery=sb[3],
            damage=sb[4],
            reach=sb[5],
            hitstun=sb[6],
            knockback=sb[7],
            knockdown=sb[8],
            y=1.2,
            half_y=0.36,
            boost=1.6,
        )
        GEN._write_move(
            moves / "throw.tres",
            move_id="throw",
            display_name=th[0],
            startup=th[1],
            active=th[2],
            recovery=th[3],
            damage=th[4],
            reach=th[5],
            hitstun=th[6] if th[6] else 12,
            knockback=th[7],
            knockdown=True,
            is_throw=True,
            y=1.0,
            half_y=0.4,
        )

        GEN._patch_existing(moves / "lp.tres", kit["lp_into"])
        GEN._patch_existing(moves / "rp.tres", kit["rp_into"])
        GEN._patch_existing(moves / "lk.tres", kit["lk_into"])
        GEN._rewrite_character_def(folder)
        print(f"updated {folder_name}")
    print("generate_c17_c25_deep_kits: OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
