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
3. Press **F5** / Play. Boot opens the **main menu** (`ui/menus/main_menu.tscn`) with **VERSUS** and **TRAINING**. Both paths open **character select** (25 roster entries + arena pick). Versus uses **FIGHT** (P2 defaults to simple CPU). Training uses **PRACTICE** with dummy options (Stand Still / Block High / Block Low / Jump / Simple CPU), infinite timer, KO soft-reset, and a phone-readable combo/input hint plate (move name · LP/RP captions + Next cancel cues).
4. Keyboard (P1): **WASD** move, **U/I/J/K** = LP/RP/LK/RK, **O** block, **L** dash. **Down+U** = special stub, **Down+K** = launcher. Arrow keys + numpad for P2 when CPU/dummy is off (see Input Map in Project Settings). After a versus match, **R** / **Enter** rematches. Esc/cancel on select returns to the main menu. Touch uses the same action stream via `InputAdapter` with mobile leniency / simplified specials — see [`docs/control-schemes.md`](docs/control-schemes.md).
5. Headless / CI smoke:
   - `python3 scripts/check_mobile_controls.py`
   - `python3 scripts/check_simple_cpu.py`
   - `python3 scripts/check_training_mode.py`
   - `python3 scripts/check_combo_hint_readability.py`
   - `python3 scripts/check_roster_move_kits.py`
   - `python3 scripts/check_character_select_roster.py`
   - `python3 scripts/check_stages.py`
   - `python3 scripts/check_hit_vfx.py`
   - `godot --headless --path godot -s res://ai/tests/simple_cpu_smoke.gd`
   - `godot --headless --path godot -s res://vfx/tests/hit_vfx_smoke.gd`
   - `godot --headless --path godot -s res://tools/validate_training.gd`
   - `godot --headless --path godot -s res://input/tests/input_mobile_smoke.gd`
   - `godot --headless --path godot -s res://combat/tests/combat_smoke.gd`
   - `godot --headless --path godot -s res://combat/tests/combat_loop_sim.gd`
   - `godot --headless --path godot -s res://tools/validate_select_visuals.gd`
   - `godot --headless --path godot -s res://tools/validate_stages.gd`

## Repo layout

```
docs/          Production plan, roster bible, IP hygiene
design/        roster.csv, lore stubs, frame sheets
godot/         Godot 4 project (combat, input, characters c01–c25, stages, UI)
scripts/       CI / helper scripts
```

Character content lives under `godot/characters/cXX_*` with `CharacterDef` resources; meshes/textures under `godot/assets/characters/`. Placeholders use **silhouette + hero color materials** (not muddy gray capsules) and select portrait stubs — still temporary vs final meshes, but must stay phone-readable per the roster **visual mandate**. Stages live under `godot/stages/sXX_*` as `StageDef` resources (**Saltglass Pier**, **Quarry Lamp Bowl**, **Iris Rail Cut**); `StageVisual` swaps broadcast-bright materials and backdrop props without changing fight bounds.

## Android debug APK (try on a phone)

Full steps: [`docs/android-debug-export.md`](docs/android-debug-export.md).

```bash
export ANDROID_HOME=/path/to/Android/Sdk
export GODOT_BIN=/path/to/Godot_v4.3-stable   # if needed
./scripts/export_android_debug.sh             # → godot/build/re-tekken-debug.apk
```

**Sideload install**

1. Enable **Install unknown apps** for your file manager/browser on the phone.
2. Copy `re-tekken-debug.apk` to the device and open it to install (or `adb install -r re-tekken-debug.apk`).
3. Launch **Re-Tekken** — boots into local versus (C01 vs C02) with the on-screen pad.

Requires Godot **4.3** export templates + SDK (`platforms;android-34`, build-tools, platform-tools). Debug keystore only — **never commit** keystores. Play Store / AAB release signing is separate and stays out of git.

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
