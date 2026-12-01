# Audio assets

Combat / UI sound stubs live in `godot/audio/combat_sfx.gd` until original samples land.

When adding WAV/OGG:

- Keep filenames original (no Tekken / third-party fighter packs)
- Prefer short mobile-friendly hits (<120 ms) and one UI confirm
- Wire through `CombatSfx` so scenes stay sample-agnostic
