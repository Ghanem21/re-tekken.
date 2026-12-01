# C01 — Calen Orth

- **Codename:** Anchor-Ash
- **Archetype:** All-rounder
- **Hero colors:** Charcoal + amber

Medium height, square shoulders, fists-low upright idle — default hero outline. Charcoal torso, amber stripe.

## Starter movelist (combat loop)

| ID | Name | Notes |
|----|------|-------|
| `lp` | Harbor Jab | Fast mid |
| `rp` | Dock Cross | Heavier mid |
| `lk` | Pier Low | Low (beats standing block) |
| `rk` | Bulk Kick | Slow mid |
| `launcher` | Pier Launcher | Down + RK |
| `special` | Harbor Step | Down + LP; forward boost + knockdown |

VISUAL MANDATE (new/child-gen): Capsule/PrimitiveMesh is temporary graybox only. Ship phone-readable silhouette, 2–3 color blocks, material contrast, select idle + portrait, and fight-camera triad readability before public builds. See docs/re-tekken-roster-bible.md §2.

Placeholder mesh: shared `CapsuleMesh` via `characters/_shared/fighter.tscn` until authored glTF lands under `assets/characters/c01_anchor_ash/`.
