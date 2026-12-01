# Re-Tekken

Original **3D arena fighter** for **iOS** and **Android**, built with **Godot 4** (MIT).

Working title: Re-Tekken. Genre *feel* only — **original IP**. No Tekken characters, stages, moves, logos, or near-homophones. See [`docs/ip-hygiene.md`](docs/ip-hygiene.md).

## Engine pin

| Item | Value |
|------|--------|
| Engine | **Godot 4.3+** (project features declare `4.3`, Mobile renderer) |
| Project file | [`godot/project.godot`](godot/project.godot) |
| Language | GDScript |

Exact minor version may be tightened after the first Android/iOS export smoke.

## Open in Godot 4

1. Install [Godot 4.3 or newer](https://godotengine.org/download) (standard build is enough for this scaffold).
2. **Import** → select `godot/project.godot` (or open the `godot/` folder).
3. Press **F5** / Play. Boot opens **character select** (`ui/menus/character_select.tscn`) with all **25** roster entries (bible public names + color-block portrait stubs). Pick P1 then P2, tap **FIGHT** to load graybox **local versus** with those `CharacterDef`s, fixed-tick combat (health, timer, KO, rematch), and a phone-oriented virtual pad (left stick + 4 buttons + block).
4. Keyboard (P1): **WASD** move, **U/I/J/K** = LP/RP/LK/RK, **O** block, **L** dash. **Down+U** = special stub, **Down+K** = launcher. Arrow keys + numpad for P2 (see Input Map in Project Settings). After a match, **R** / **Enter** rematches. Touch uses the same action stream via `InputAdapter` with mobile leniency / simplified specials — see [`docs/control-schemes.md`](docs/control-schemes.md).
5. Headless / CI smoke:
   - `python3 scripts/check_mobile_controls.py`
   - `python3 scripts/check_character_select_roster.py`
   - `godot --headless --path godot -s res://input/tests/input_mobile_smoke.gd`
   - `godot --headless --path godot -s res://combat/tests/combat_smoke.gd`
   - `godot --headless --path godot -s res://combat/tests/combat_loop_sim.gd`
   - `godot --headless --path godot -s res://tools/validate_select_visuals.gd`

## Repo layout

```
docs/          Production plan, roster bible, IP hygiene
design/        roster.csv, lore stubs, frame sheets
godot/         Godot 4 project (combat, input, characters c01–c25, stages, UI)
scripts/       CI / helper scripts
```

Character content lives under `godot/characters/cXX_*` with `CharacterDef` resources; meshes/textures under `godot/assets/characters/`. Placeholders use **silhouette + hero color materials** (not muddy gray capsules) and select portrait stubs — still temporary vs final meshes, but must stay phone-readable per the roster **visual mandate**.

## Android export (notes)

- Godot **Android** export template matching your editor version.
- **OpenJDK 17+**, Android SDK (platform-tools, build-tools, platform), NDK/CMake as per current Godot docs.
- Prefer **Gradle / AAB** for Play. Debug keystore for local smoke; release keystore via CI secrets — **never commit** keystores.
- Default renderer is **Mobile**; enable ETC2/ASTC import (already set in `project.godot`).
- Landscape is locked for competitive readability (`window/handheld/orientation`).

Documented smoke path: Editor → Project → Export → Android → Export Project / Export AAB.

## iOS export (notes)

- Export produces an **Xcode** project. Signing, Archive, and App Store upload require a **Mac with Xcode**.
- Apple Developer Program membership is required to ship.
- Same secrets rule: provisioning profiles and certs stay out of git.

## IP hygiene reminder

- Use only names from [`docs/re-tekken-roster-bible.md`](docs/re-tekken-roster-bible.md).
- Moodboards = genre-level and internal.
- Quarantine suspicious third-party assets; do not ship infringing “temp” content.
- Credit Godot (MIT) and cleared third-party licenses in shipping builds.

## Docs

- [`docs/re-tekken-production-plan.md`](docs/re-tekken-production-plan.md) — architecture, phases, folder conventions  
- [`docs/re-tekken-roster-bible.md`](docs/re-tekken-roster-bible.md) — C01–C25 public names, visuals, lore  
- [`docs/ip-hygiene.md`](docs/ip-hygiene.md) — banned strings and review gates  
- [`docs/control-schemes.md`](docs/control-schemes.md) — virtual pad, schemes, touch leniency  
- [`AGENTS.md`](AGENTS.md) — conventions for humans and agents  

## License

Game content: original to this project (terms TBD).  
Engine: [Godot](https://godotengine.org) — MIT.
