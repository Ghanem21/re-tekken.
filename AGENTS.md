# Agent / developer conventions — Re-Tekken

- **Engine:** Godot 4.x under `godot/`. Prefer clean GDScript + Resources.
- **IP:** Original only. Read `docs/ip-hygiene.md` before naming characters, moves, stages, or store copy. Do not invent or import Tekken IP.
- **IDs:** Stable character keys `c01`…`c25`; folders `godot/characters/cXX_codename_slug/`.
- **Combat:** Fixed logical tick (`FixedTick.FIXED_TICK_HZ`); Match Director owns match flow; move data lives in `MoveDef` resources.
- **Input:** All devices go through `InputAdapter` — never read raw Input inside move scripts.
- **Art:** Capsule placeholders are temporary. Visual mandate (silhouette, color blocks, materials, select presence) is first-class for a new/child generation — see roster bible §2.
- **Secrets:** No keystores, certs, or API tokens in git. Export presets stay secrets-free.
