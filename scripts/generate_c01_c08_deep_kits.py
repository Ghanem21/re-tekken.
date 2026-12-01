#!/usr/bin/env python3
"""Author deeper C01–C08 MoveDefs: cancel windows, string_a/b, throw. Idempotent."""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "godot" / "characters"
SCRIPT = 'ExtResource("1_md")'

# Per-character signature naming from roster bible + cancel graphs.
KITS: dict[str, dict] = {
    "c01_anchor_ash": {
        "string_a": ("Tutorial String", 5, 2, 10, 55.0, 1.1, 14, 3.0, False),
        "string_b": ("Fair-Trade Finisher", 6, 3, 14, 85.0, 1.25, 18, 4.2, True),
        "throw": ("Compact Throw", 6, 2, 18, 120.0, 0.55, 0, 1.2, True),
        "lp_into": ("string_a", "rp", "throw"),
        "rp_into": ("string_b", "rk"),
        "lk_into": ("string_a",),
        "string_a_into": ("string_b", "special"),
    },
    "c02_rush_fox": {
        "string_a": ("Sticky Low Follow", 4, 2, 9, 48.0, 1.05, 13, 2.6, False),
        "string_b": ("Corner Pin", 5, 3, 12, 78.0, 1.15, 16, 3.8, True),
        "throw": ("Dash Reset Grab", 5, 2, 16, 110.0, 0.5, 0, 1.1, True),
        "lp_into": ("string_a", "rp", "throw"),
        "rp_into": ("string_b", "lk"),
        "lk_into": ("string_a", "string_b"),
        "string_a_into": ("string_b", "special"),
    },
    "c03_spear_long": {
        "string_a": ("Whiff Net", 6, 2, 11, 60.0, 1.35, 15, 2.8, False),
        "string_b": ("Wall Measure", 7, 3, 15, 88.0, 1.4, 18, 4.0, True),
        "throw": ("Survey Clinch", 7, 2, 20, 115.0, 0.6, 0, 1.0, True),
        "lp_into": ("string_a", "rp"),
        "rp_into": ("string_b", "rk"),
        "lk_into": ("string_a",),
        "string_a_into": ("string_b", "launcher"),
    },
    "c04_iron_hug": {
        "string_a": ("Threat Walk Hit", 6, 2, 12, 70.0, 1.0, 15, 3.2, False),
        "string_b": ("Armor Shoulder", 8, 3, 16, 100.0, 1.1, 20, 4.5, True),
        "throw": ("Breakwater Clinch", 5, 2, 22, 160.0, 0.7, 0, 1.5, True),
        "lp_into": ("string_a", "throw", "rp"),
        "rp_into": ("string_b", "throw"),
        "lk_into": ("throw", "string_a"),
        "string_a_into": ("throw", "string_b"),
    },
    "c05_twin_stance": {
        "string_a": ("Day Guard Chain", 5, 2, 10, 52.0, 1.1, 14, 2.9, False),
        "string_b": ("Night Drift Kick", 6, 3, 13, 82.0, 1.2, 17, 3.9, True),
        "throw": ("Twin Switch Throw", 6, 2, 18, 125.0, 0.55, 0, 1.2, True),
        "lp_into": ("string_a", "rp", "special"),
        "rp_into": ("string_b", "lk"),
        "lk_into": ("string_b",),
        "string_a_into": ("string_b", "special"),
    },
    "c06_mirror_guard": {
        "string_a": ("Reflect Push", 5, 2, 11, 58.0, 1.05, 14, 3.1, False),
        "string_b": ("Payday Launch Setup", 6, 3, 14, 86.0, 1.15, 18, 3.7, True),
        "throw": ("Guard Break Grab", 6, 2, 19, 130.0, 0.55, 0, 1.25, True),
        "lp_into": ("string_a", "rp"),
        "rp_into": ("string_b", "special"),
        "lk_into": ("string_a", "throw"),
        "string_a_into": ("string_b", "launcher"),
    },
    "c07_arc_shot": {
        "string_a": ("Approach Tax", 5, 2, 10, 50.0, 1.25, 13, 2.7, False),
        "string_b": ("Anti-Air Fan", 6, 3, 14, 80.0, 1.3, 16, 3.5, True),
        "throw": ("Reload Clinch", 6, 2, 17, 118.0, 0.52, 0, 1.15, True),
        "lp_into": ("string_a", "rp"),
        "rp_into": ("string_b", "rk"),
        "lk_into": ("string_a",),
        "string_a_into": ("string_b", "special"),
    },
    "c08_boulder": {
        "string_a": ("Fault Line", 7, 3, 14, 90.0, 1.15, 18, 4.0, False),
        "string_b": ("Wall Freight", 8, 3, 18, 120.0, 1.2, 22, 5.2, True),
        "throw": ("Quarry Drop", 7, 2, 24, 170.0, 0.65, 0, 1.6, True),
        "lp_into": ("string_a", "rp", "throw"),
        "rp_into": ("string_b", "throw"),
        "lk_into": ("string_a",),
        "string_a_into": ("string_b", "special"),
    },
}


def _window_frames(startup: int, active: int, recovery: int) -> list[int]:
    """Active + early recovery frames where cancels feel fair."""
    start = startup
    end = min(startup + active + max(2, recovery // 3), startup + active + recovery - 1)
    return list(range(start, end + 1))


def _read_startup_active_recovery(path: Path) -> tuple[int, int, int]:
    text = path.read_text(encoding="utf-8")
    vals = {}
    for key in ("startup", "active", "recovery"):
        for line in text.splitlines():
            if line.strip().startswith(f"{key} ="):
                vals[key] = int(line.split("=", 1)[1].strip())
                break
    return vals["startup"], vals["active"], vals["recovery"]


def _write_move(
    path: Path,
    *,
    move_id: str,
    display_name: str,
    startup: int,
    active: int,
    recovery: int,
    damage: float,
    reach: float,
    hitstun: int,
    knockback: float,
    knockdown: bool,
    is_throw: bool = False,
    is_launcher: bool = False,
    hit_height: int = 1,
    cancel_into: tuple[str, ...] = (),
    cancel_windows: list[int] | None = None,
    y: float = 1.1,
    half_y: float = 0.32,
    boost: float = 0.0,
) -> None:
    windows = cancel_windows or []
    lines = [
        '[gd_resource type="Resource" script_class="MoveDef" load_steps=2 format=3]',
        "",
        '[ext_resource type="Script" path="res://combat/move_def.gd" id="1_md"]',
        "",
        "[resource]",
        f"script = {SCRIPT}",
        f'move_id = &"{move_id}"',
        f'display_name = "{display_name}"',
        f"startup = {startup}",
        f"active = {active}",
        f"recovery = {recovery}",
        f"damage = {damage}",
        f"chip_damage = {round(damage * 0.1, 1)}",
        f"hitstun = {hitstun}",
        f"blockstun = {max(6, hitstun - 4)}",
        f"knockback = {knockback}",
        "launch_force = 0.0",
        f"hit_height = {hit_height}",
    ]
    if is_launcher:
        lines.append("is_launcher = true")
        lines.append("juggle_ok = true")
        lines.append("launch_force = 8.0")
    if is_throw:
        lines.append("is_throw = true")
        lines.append("causes_knockdown = true")
    elif knockdown:
        lines.append("causes_knockdown = true")
    if windows:
        lines.append(
            "cancel_windows = PackedInt32Array(%s)" % ", ".join(str(f) for f in windows)
        )
    if cancel_into:
        quoted = ", ".join(f'"{m}"' for m in cancel_into)
        lines.append(f"cancel_into = PackedStringArray({quoted})")
        lines.append("cancel_on_hit_only = true")
    if boost:
        lines.append(f"active_forward_boost = {boost}")
    hx = 0.32 if is_throw else 0.34
    lines.append(f"hitbox_center = Vector3({reach}, {y}, 0)")
    lines.append(f"hitbox_half_extents = Vector3({hx if not is_throw else 0.28}, {half_y}, 0.26)")
    lines.append("")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def _patch_existing(path: Path, cancel_into: tuple[str, ...]) -> None:
    startup, active, recovery = _read_startup_active_recovery(path)
    windows = _window_frames(startup, active, recovery)
    text = path.read_text(encoding="utf-8")
    # Strip prior cancel fields if regenerating.
    out_lines = []
    skip_keys = {
        "cancel_windows",
        "cancel_into",
        "cancel_on_hit_only",
    }
    for line in text.splitlines():
        key = line.strip().split("=", 1)[0].strip()
        if key in skip_keys:
            continue
        out_lines.append(line)
    # Insert cancel block before hitbox_center if present.
    insert_at = len(out_lines)
    for i, line in enumerate(out_lines):
        if line.strip().startswith("hitbox_center"):
            insert_at = i
            break
    block = [
        "cancel_windows = PackedInt32Array(%s)" % ", ".join(str(f) for f in windows),
        "cancel_into = PackedStringArray(%s)"
        % ", ".join(f'"{m}"' for m in cancel_into),
        "cancel_on_hit_only = true",
    ]
    out_lines[insert_at:insert_at] = block
    path.write_text("\n".join(out_lines).rstrip() + "\n", encoding="utf-8")


def _rewrite_character_def(folder: Path) -> None:
    cdef = folder / "character_def.tres"
    text = cdef.read_text(encoding="utf-8")
    # Ensure ext_resources for new moves exist and moves array includes them.
    needed = {
        "string_a": "8_sa",
        "string_b": "9_sb",
        "throw": "10_th",
    }
    lines = text.splitlines()
    # Remove old sa/sb/th ext lines and rebuild moves array.
    cleaned = []
    for line in lines:
        if 'path="res://characters/%s/moves/string_a.tres"' % folder.name in line:
            continue
        if 'path="res://characters/%s/moves/string_b.tres"' % folder.name in line:
            continue
        if 'path="res://characters/%s/moves/throw.tres"' % folder.name in line:
            continue
        if line.startswith("moves = "):
            continue
        if line.startswith("load_steps="):
            continue
        cleaned.append(line)

    # Find last ext_resource index to append after.
    last_ext = 0
    for i, line in enumerate(cleaned):
        if line.startswith("[ext_resource"):
            last_ext = i
    insert = last_ext + 1
    ext_lines = []
    for mid, eid in needed.items():
        ext_lines.append(
            f'[ext_resource type="Resource" path="res://characters/{folder.name}/moves/{mid}.tres" id="{eid}"]'
        )
    cleaned[insert:insert] = ext_lines

    # Fix header load_steps = 2 + number of ext_resources
    ext_count = sum(1 for line in cleaned if line.startswith("[ext_resource"))
    # Rebuild header: first line is gd_resource
    for i, line in enumerate(cleaned):
        if line.startswith("[gd_resource"):
            cleaned[i] = (
                f'[gd_resource type="Resource" script_class="CharacterDef" '
                f"load_steps={ext_count + 1} format=3]"
            )
            break

    # Append moves array before end
    move_refs = [
        'ExtResource("2_lp")',
        'ExtResource("3_rp")',
        'ExtResource("4_lk")',
        'ExtResource("5_rk")',
        'ExtResource("6_ln")',
        'ExtResource("7_sp")',
        'ExtResource("8_sa")',
        'ExtResource("9_sb")',
        'ExtResource("10_th")',
    ]
    moves_line = "moves = Array[MoveDef]([%s])" % ", ".join(move_refs)
    # Place after last property-like line inside [resource]
    cleaned.append(moves_line)
    # Deduplicate accidental double moves lines / blank
    final = []
    seen_moves = False
    for line in cleaned:
        if line.startswith("moves = "):
            if seen_moves:
                continue
            seen_moves = True
        final.append(line)
    cdef.write_text("\n".join(final).rstrip() + "\n", encoding="utf-8")


def main() -> int:
    for folder_name, kit in KITS.items():
        folder = ROOT / folder_name
        moves = folder / "moves"
        assert moves.is_dir(), folder

        sa = kit["string_a"]
        sb = kit["string_b"]
        th = kit["throw"]

        _write_move(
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
            cancel_windows=_window_frames(sa[1], sa[2], sa[3]),
            y=1.15,
            boost=1.2,
        )
        _write_move(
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
        _write_move(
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

        _patch_existing(moves / "lp.tres", kit["lp_into"])
        _patch_existing(moves / "rp.tres", kit["rp_into"])
        _patch_existing(moves / "lk.tres", kit["lk_into"])
        _rewrite_character_def(folder)
        print(f"updated {folder_name}")
    print("generate_c01_c08_deep_kits: OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
