#!/usr/bin/env python3
"""Author deeper C09–C16 MoveDefs: cancel windows, string_a/b, throw. Idempotent.

Mirrors C01–C08 deepen pattern. Display names from roster bible signature tools
(original IP only).
"""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "godot" / "characters"
SCRIPT = 'ExtResource("1_md")'

# Tuple: display_name, startup, active, recovery, damage, reach, hitstun, knockback, knockdown
KITS: dict[str, dict] = {
    "c09_sky_reed": {
        "string_a": ("Reed Kick Follow", 4, 2, 9, 50.0, 1.05, 13, 2.7, False),
        "string_b": ("Air Cross Land", 5, 3, 12, 78.0, 1.1, 16, 3.6, True),
        "throw": ("Soft Landing Mix", 5, 2, 16, 112.0, 0.5, 0, 1.1, True),
        "lp_into": ("string_a", "rp", "throw"),
        "rp_into": ("string_b", "rk"),
        "lk_into": ("string_a", "string_b"),
        "string_a_into": ("string_b", "launcher"),
    },
    "c10_trick_coin": {
        "string_a": ("Soft-Hard String", 5, 2, 10, 52.0, 1.05, 14, 2.8, False),
        "string_b": ("Empty Jump Threat", 5, 3, 12, 80.0, 1.15, 16, 3.7, True),
        "throw": ("Gamble Throw", 6, 2, 17, 122.0, 0.52, 0, 1.2, True),
        "lp_into": ("string_a", "rp", "throw"),
        "rp_into": ("string_b", "lk"),
        "lk_into": ("string_a", "throw"),
        "string_a_into": ("string_b", "special"),
    },
    "c11_wire_tech": {
        "string_a": ("Buffer Ladder", 5, 2, 10, 54.0, 1.1, 14, 2.9, False),
        "string_b": ("Precision Cancel Hit", 6, 3, 13, 84.0, 1.15, 17, 3.8, True),
        "throw": ("Lab Confirm Grab", 6, 2, 18, 126.0, 0.55, 0, 1.2, True),
        "lp_into": ("string_a", "rp", "special"),
        "rp_into": ("string_b", "lk"),
        "lk_into": ("string_a", "string_b"),
        "string_a_into": ("string_b", "special"),
    },
    "c12_glass_fang": {
        "string_a": ("Critical String", 4, 2, 9, 62.0, 1.1, 14, 3.2, False),
        "string_b": ("Panic Launch Setup", 5, 3, 12, 92.0, 1.15, 18, 4.2, True),
        "throw": ("All-In Throw", 5, 2, 15, 140.0, 0.52, 0, 1.35, True),
        "lp_into": ("string_a", "rp", "throw"),
        "rp_into": ("string_b", "special"),
        "lk_into": ("string_a", "throw"),
        "string_a_into": ("string_b", "launcher"),
    },
    "c13_bulwark": {
        "string_a": ("Chip March Hit", 6, 2, 12, 68.0, 1.0, 15, 3.1, False),
        "string_b": ("Absorb Shoulder", 7, 3, 15, 98.0, 1.05, 19, 4.3, True),
        "throw": ("Siege Clinch", 6, 2, 22, 155.0, 0.62, 0, 1.45, True),
        "lp_into": ("string_a", "rp", "throw"),
        "rp_into": ("string_b", "throw"),
        "lk_into": ("string_a", "throw"),
        "string_a_into": ("string_b", "special"),
    },
    "c14_beast_jaw": {
        "string_a": ("Jaw Lunge Follow", 5, 2, 11, 72.0, 1.2, 15, 3.4, False),
        "string_b": ("Beast Low Confirm", 6, 3, 14, 95.0, 1.15, 18, 4.0, True),
        "throw": ("Maul Throw", 5, 2, 20, 165.0, 0.58, 0, 1.5, True),
        "lp_into": ("string_a", "throw", "rp"),
        "rp_into": ("string_b", "throw"),
        "lk_into": ("throw", "string_a"),
        "string_a_into": ("throw", "string_b"),
    },
    "c15_hook_chain": {
        "string_a": ("Hook Snag Follow", 5, 2, 11, 58.0, 1.3, 14, 3.0, False),
        "string_b": ("Chain Sweep", 6, 3, 14, 86.0, 1.35, 17, 3.9, True),
        "throw": ("Reel-In Throw", 6, 2, 19, 132.0, 0.7, 0, 1.3, True),
        "lp_into": ("string_a", "rp"),
        "rp_into": ("string_b", "rk"),
        "lk_into": ("string_a", "throw"),
        "string_a_into": ("string_b", "special"),
    },
    "c16_tide_palm": {
        "string_a": ("Monsoon Palm Chain", 4, 2, 9, 51.0, 1.05, 13, 2.8, False),
        "string_b": ("Salt Low Confirm", 5, 3, 12, 79.0, 1.1, 16, 3.6, True),
        "throw": ("Spray Reset Grab", 5, 2, 16, 118.0, 0.52, 0, 1.15, True),
        "lp_into": ("string_a", "rp", "throw"),
        "rp_into": ("string_b", "lk"),
        "lk_into": ("string_a", "string_b"),
        "string_a_into": ("string_b", "launcher"),
    },
}


def _window_frames(startup: int, active: int, recovery: int) -> list[int]:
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
        "hit_height = 1",
    ]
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
    hx = 0.28 if is_throw else 0.34
    lines.append(f"hitbox_center = Vector3({reach}, {y}, 0)")
    lines.append(f"hitbox_half_extents = Vector3({hx}, {half_y}, 0.26)")
    lines.append("")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def _patch_existing(path: Path, cancel_into: tuple[str, ...]) -> None:
    startup, active, recovery = _read_startup_active_recovery(path)
    windows = _window_frames(startup, active, recovery)
    text = path.read_text(encoding="utf-8")
    out_lines = []
    skip_keys = {"cancel_windows", "cancel_into", "cancel_on_hit_only"}
    for line in text.splitlines():
        key = line.strip().split("=", 1)[0].strip()
        if key in skip_keys:
            continue
        out_lines.append(line)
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
    needed = {"string_a": "8_sa", "string_b": "9_sb", "throw": "10_th"}
    lines = text.splitlines()
    cleaned = []
    for line in lines:
        if f'path="res://characters/{folder.name}/moves/string_a.tres"' in line:
            continue
        if f'path="res://characters/{folder.name}/moves/string_b.tres"' in line:
            continue
        if f'path="res://characters/{folder.name}/moves/throw.tres"' in line:
            continue
        if line.startswith("moves = "):
            continue
        if line.startswith("load_steps="):
            continue
        cleaned.append(line)

    last_ext = 0
    for i, line in enumerate(cleaned):
        if line.startswith("[ext_resource"):
            last_ext = i
    insert = last_ext + 1
    ext_lines = [
        f'[ext_resource type="Resource" path="res://characters/{folder.name}/moves/{mid}.tres" id="{eid}"]'
        for mid, eid in needed.items()
    ]
    cleaned[insert:insert] = ext_lines

    ext_count = sum(1 for line in cleaned if line.startswith("[ext_resource"))
    for i, line in enumerate(cleaned):
        if line.startswith("[gd_resource"):
            cleaned[i] = (
                f'[gd_resource type="Resource" script_class="CharacterDef" '
                f"load_steps={ext_count + 1} format=3]"
            )
            break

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
    cleaned.append(moves_line)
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
        sa, sb, th = kit["string_a"], kit["string_b"], kit["throw"]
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
    print("generate_c09_c16_deep_kits: OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
