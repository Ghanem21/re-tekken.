# Re-Tekken — Production Plan

**Working title:** Re-Tekken  
**Engine (locked):** Godot 4 (MIT)  
**Platforms (locked):** iOS + Android  
**Scope (locked):** Full original roster from day one (not Tekken IP — original characters inspired by classic 3D arena fighter feel)  
**Document status:** Planning baseline for engineering kickoff  

---

## 1. Why Godot 4

### Decision confirmation

Godot 4 is the right **fully free** engine choice for Re-Tekken under current commercial terms:

| Engine | Cost / commercial terms | Fit for this project |
|--------|-------------------------|----------------------|
| **Godot 4** | MIT — no royalties, no revenue threshold, no per-seat fee | Best free/commercial clarity for a mobile fighter |
| Unity Personal | Free only under revenue/funding caps; paid tiers and runtime fee history create planning risk | Acceptable for prototypes; weaker long-term free guarantee |
| Unreal Engine | Free to start; royalty (or alternative fee) on commercial success above thresholds | Overkill for a focused mobile 3D fighter; royalty path conflicts with “fully free” goal |

**Keep Godot 4.** Do not reopen the engine decision unless a hard technical blocker appears (e.g. unfixable mobile animation/perf ceiling after measured spikes).

### What “free” still costs (mobile export caveats)

Engine license ≠ store / toolchain cost. Plan for:

- **Apple Developer Program** (~$99/year) required to ship on the App Store. Godot exports an **Xcode project**; signing, Archive, and upload happen on a **Mac with Xcode**.
- **Google Play** developer registration (one-time fee) plus release keystore management. Godot Android export needs **OpenJDK 17+**, **Android SDK** (platform-tools, build-tools, platform, NDK/CMake as per current Godot docs), and typically **Gradle/AAB** for Play.
- **Device matrix:** mid-range Android fragmentation + iOS GPU/driver differences — budget continuous device testing, not desktop-only iteration.
- **MIT attribution:** ship Godot’s copyright/license notice in credits or docs (and third-party asset notices).

None of these caveats change the engine pick; they are production line items.

---

## 2. High-level architecture

Build a **data-driven 3D arena fighter** with a thin runtime and rich character/stage content. Prefer GDScript + Resources for gameplay data; reserve C++/GDExtension only for proven hotspots (rewind buffer, collision batching, netcode later).

```
┌─────────────────────────────────────────────────────────────┐
│  App shell (menus, save, settings, platform IAP hooks)      │
├─────────────────────────────────────────────────────────────┤
│  Match Director                                             │
│   round flow · timers · win conditions · stage hazards      │
├──────────────┬──────────────────────┬───────────────────────┤
│ Input        │ Combat Core          │ Presentation          │
│ - device map │ - state machine      │ - anim / VFX / SFX    │
│ - buffer     │ - hit/hurt queries   │ - camera / UI HUD     │
│ - mobile UI  │ - frame data tables  │ - hitstop / juice     │
│ - replay tap │ - pushbox / throw    │                       │
├──────────────┴──────────────────────┴───────────────────────┤
│  Character / Stage content (Resources + scenes)             │
├─────────────────────────────────────────────────────────────┤
│  Netcode (later): lockstep or rollback session layer        │
│  sits beside Match Director; never inside move scripts      │
└─────────────────────────────────────────────────────────────┘
```

### Combat

- **Authoritative match sim** in a fixed tick (e.g. 60 Hz logical), independent of render FPS.
- Per-fighter **hierarchical state machine**: Idle / Walk / Dash / Jump / Attack / Block / Hitstun / Knockdown / Wakeup / Throw / Special / Stun.
- **Move data as Resources** (`MoveDef`: startup, active, recovery, hitboxes, cancel windows, damage, chip, juggle tags, wall properties). Animations reference move IDs; logic does not hardcode frame numbers in scripts.
- **Spatial queries:** capsule/sphere hitboxes + hurtboxes as child nodes or shape arrays evaluated in sim tick; pushboxes for body collision; dedicated throw range checks.
- **Arena rules:** bounded stage, wall splat / wall tech hooks, ring-out optional flag per stage.

### Input

- Single **InputAdapter** interface: physical gamepad, touch virtual pad, and (later) remote input share the same action stream (`LP`, `RP`, `LK`, `RK`, directions, dash, block).
- **Input buffer** (6–10 frames) + optional simplified special command recognizer for mobile (charge / QC variants with leniency presets).
- Control schemes: classic 4-button, “simplified specials,” and accessibility remaps — selected in shell, consumed only by InputAdapter.

### Netcode (later)

- Design combat and RNG so state is **serializable and deterministic** from day one (fixed-point or quantized floats policy decided in week 1 spike).
- Leave a `IMatchSession` boundary: local session now; rollback/lockstep later without rewriting move data.
- Do **not** schedule online as a day-one feature; scaffold determinism and input delay hooks only.

### Characters

- Each character = folder of: mesh/rig, animation library, `CharacterDef` resource, move table, VFX hooks, voice table, select portrait art.
- Shared base controller (`FighterController`) + character-specific **modules** (stance, install, counter stance) plugged via composition, not subclass explosion.

### Stages

- Stage scene = collision bounds, spawn points, camera rails/volumes, light/probe set, optional hazard timeline.
- Keep stage logic data-driven so roster polish waves can ship stage art without touching combat code.

---

## 3. Full roster design (Tekken-2-scale feel)

### Target size

**25 playable characters** for a Tekken-2-scale feel (classic mid-90s 3D arena cast density: broad archetypes, a few “family” variants, clear mid/boss-adjacent identities — all original).

| Bucket | Count | Role |
|--------|------:|------|
| Launch core | 20 | Fully selectable in arcade/versus from first public build that claims “full roster” |
| Boss / unlock-adjacent | 3 | Stronger kits; unlock or mirror rules without being DLC-gated forever |
| Secret / guest-slot originals | 2 | High novelty kits; still original IP |

**Day-one commitment:** all **25** exist as selectable IDs with stub meshes, placeholder movelists, and working basic attacks in the first vertical-slice milestone window — not “8 polished + 17 TBD.”

### Archetypes (cover the classic 3D arena fantasy)

Distribute the 25 across these lanes (characters may blend two):

1. **All-rounder** — teach the game; balanced normals, simple launchers  
2. **Rushdown / poke** — fast advance, sticky pressure  
3. **Keep-out / whiff punish** — long normals, strong counter-hit tools  
4. **Grappler** — command grabs, armor, scary okizeme  
5. **Stance / transform** — stance toggles change movelist  
6. **Counter / parry** — defensive identity, punish payoff  
7. **Zoning-lite** — limited projectiles or space control (keep rare for arena feel)  
8. **Heavy / power** — slow, huge damage, wall carry  
9. **Acrobat / aerial** — hopkicks, evasive movement  
10. **Trickster / mix** — stances, fakes, high/low dense strings  
11. **Technical execution** — optional deeper inputs for experts (always ship a simplified special path on mobile)  
12. **Glass cannon** — high damage, weak defense  
13. **Tank / armor** — chip and absorb tools  
14. **Animal / beast-style** — non-humanoid silhouette for visual variety  
15. **Weapon-adjacent** — props as character fantasy without turning into a weapons fighter

Aim for **silhouette readability** on a phone screen: height, bulk, color blocking, and idle posture must differ at a glance.

### Naming approach (original only)

- **House rule:** no Tekken character names, near-homophones, Bandai Namco stage names, or move names that are famous Tekken trademarks. Inspiration = *genre feel*, not roster mapping.
- Use an internal **codename → public name** pipeline:
  - Codename: archetype + animal/metal (`Rush-Fox`, `Grab-Iron`) for docs and git.
  - Public names: invented given names + titles grounded in original world lore (one short lore bible, 2–3 pages).
- Maintain a living **IP hygiene checklist** in the repo (`docs/ip-hygiene.md` later): banned strings, reference moodboards marked “genre only,” art briefs that forbid tracing or asset reuse from Tekken.
- Family / rival pairs are fine if names, designs, and move identities are original.

### Example roster skeleton (placeholders — replace in creative pass)

Not final names — scaffolding slots for production tracking:

| ID | Codename | Archetype lane |
|----|----------|----------------|
| C01 | Anchor-Ash | All-rounder |
| C02 | Rush-Fox | Rushdown |
| C03 | Spear-Long | Keep-out |
| C04 | Iron-Hug | Grappler |
| C05 | Twin-Stance | Stance |
| C06 | Mirror-Guard | Counter/parry |
| C07 | Arc-Shot | Zoning-lite |
| C08 | Boulder | Heavy |
| C09 | Sky-Reed | Acrobat |
| C10 | Trick-Coin | Mix |
| C11 | Wire-Tech | Technical |
| C12 | Glass-Fang | Glass cannon |
| C13 | Bulwark | Tank |
| C14 | Beast-Jaw | Beast-style |
| C15 | Hook-Chain | Weapon-adjacent |
| C16–C20 | (fill for regional / tonal variety) | Blend lanes |
| C21–C23 | Boss-tier kits | Power / unique movement |
| C24–C25 | Secret kits | Novelty rules |

Creative leads own final naming; engineering owns IDs `C01`–`C25` stability.

---

## 4. Phased delivery (full roster from day one)

**Principle:** Scaffold everyone early; polish in waves. “Full roster from day one” means **all characters selectable and mechanically distinct enough to play**, not all cinema-ready.

### Phase 0 — Foundations (weeks 1–2)

- Godot 4 project, CI export smoke (Android debug; iOS Xcode project generation on Mac runner or documented manual path).
- Match Director + FighterController + MoveDef resource schema.
- One graybox stage, two dummy fighters, touch + gamepad input.

### Phase 1 — Roster scaffold (weeks 3–6)

- Create all **25** character folders, `CharacterDef`s, select screen entries.
- Every character ships: walk, dash, jump, block, 4 light normals, 1 launcher, 1 throw, 1 special stub.
- Shared animation retarget set on a common humanoid rig; non-humanoids get the same move IDs with remapped anims ASAP.
- Frame-data spreadsheet ↔ resource import path locked.

### Phase 2 — Combat vertical slice (weeks 5–10, overlaps Phase 1)

- Hitstun, combos, juggles, wall interaction, knockdown/wakeup.
- HUD, hitstop, basic VFX hooks.
- Training mode: frame advantage display, input viewer, dummy block/wakeup options.
- Performance budget established on mid-tier Android + recent iPhone.

### Phase 3 — Polish Wave A (characters C01–C08)

- Full movelists, unique mechanics, SFX/VO pass, win poses, endings stubs.
- Two finished stages.

### Phase 4 — Polish Wave B (C09–C16) + modes

- Arcade structure, survival/practice extras, UI/UX pass for one-hand / two-thumb layouts.
- Two more stages.

### Phase 5 — Polish Wave C (C17–C25) + ship hardening

- Boss/secret rules, balance pass 1, accessibility, store compliance (privacy, age rating, credits/licenses).
- Remaining stages; tutorial; soft launch.

### Phase 6 — Live / online (post-1.0)

- Rollback or delay-based netplay prototype → ranked later.
- Balance patches; optional cosmetic pipeline.

**Gate rule:** No public build may advertise the full roster until Phase 1 scaffold is complete for all 25 IDs.

---

## 5. Tech stack details (Godot 4)

### 3D

- Renderer: **Mobile** rendering method as default export; profile Forward+ only on high-end if needed.
- Pipelines: glTF character/stage import; consistent meter scale; compressed textures (ASTC/ETC2) for mobile.
- Lighting: baked probes + lightmaps for stages; limited dynamic lights in fight scenes.
- Camera: authored fight camera with wall compression; avoid heavy real-time GI.

### Animation

- Godot `AnimationPlayer` / `AnimationTree` with a shared state graph template per fighter.
- Root motion optional and opt-in per move; default gameplay locomotion is code-driven for determinism.
- Hitbox keyframes authored as method tracks or parallel `MoveDef` frame events — prefer data tables over scattered callables for netcode readiness.
- Retargeting: one hero humanoid skeleton; beast/weapon characters as controlled exceptions.

### Mobile controls

- On-screen: left stick / d-pad zone + 4 attack buttons + dedicated block/dash; opacity and scale in settings.
- Gesture assist optional (flick dash) — never the only path.
- Haptics on confirm hits (platform plugins as needed).
- Portrait **or** landscape: lock **landscape** for competitive readability unless UX research says otherwise; decide in week 1 and do not flip casually.

### Performance budgets (initial targets)

| Area | Target |
|------|--------|
| Fight scene | Stable 60 FPS on agreed mid-tier Android; 60 on supported iPhones |
| Draw calls | Keep low via atlasing, shared materials, baked stage meshes |
| Active fighters | 2 (+ simple stage actors); no crowd simulation in-fight |
| VFX | Pooled particles/decals; hard cap concurrent systems |
| Audio | Voice + SFX buses with polyphony limits |
| Memory | Track peak RSS on low-RAM Android SKUs early |

Instrument with Godot profiler + on-device FPS overlay in debug builds.

### Language / tooling

- **GDScript** for gameplay and tools.
- Editor plugins/importers for MoveDef CSV/JSON → Resource.
- Automated tests for pure combat math and input parse functions (GUT or custom).
- Optional GDExtension only after a measured hotspot.

---

## 6. Repo / project folder structure

Recommended monorepo layout:

```
re-tekken/
├── README.md
├── AGENTS.md                      # agent/dev conventions
├── docs/
│   ├── re-tekken-production-plan.md   # this plan (canonical copy may live in Project store)
│   ├── ip-hygiene.md
│   ├── frame-data-conventions.md
│   └── control-schemes.md
├── godot/
│   ├── project.godot
│   ├── export_presets.cfg         # secrets-free; local overrides gitignored
│   ├── addons/
│   ├── assets/
│   │   ├── characters/            # C01_anchor_ash/... mesh, anim, tex
│   │   ├── stages/
│   │   ├── ui/
│   │   ├── audio/
│   │   └── vfx/
│   ├── characters/                # CharacterDef, MoveDef, scenes per ID
│   │   ├── _shared/               # FighterController, AnimationTree template
│   │   ├── c01_anchor_ash/
│   │   └── ...
│   ├── combat/                    # MatchDirector, hit detection, frame sim
│   ├── input/                     # adapters, buffer, command parser
│   ├── stages/
│   ├── ui/                        # HUD, menus, virtual controls
│   ├── net/                       # stubs for later session layer
│   ├── app/                       # boot, save, settings, platform
│   └── tools/                     # importers, debug overlays
├── design/
│   ├── roster.csv                 # IDs, codenames, public names, wave
│   ├── moves/                     # per-character frame sheets
│   └── lore-bible-short.md
├── scripts/                       # CI export helpers, lint
└── .github/workflows/             # export/lint smoke
```

**Conventions:** stable character IDs (`c01`…`c25`); content PRs name the wave; no binary secrets in git (keystore, App Store certs via CI secrets).

---

## 7. Immediate next engineering milestones (first 2–4 weeks)

### Week 1

1. Create Godot 4.x project under `godot/`; pin engine version in README.  
2. Graybox stage + dual fighter capsules; camera follow.  
3. InputAdapter: keyboard/gamepad + prototype virtual pad.  
4. Draft `MoveDef` / `CharacterDef` resource schemas; import one sample move.  
5. Decide landscape lock, logical tick rate, float vs quantized policy for future netcode.  
6. Start `docs/ip-hygiene.md` + roster.csv with C01–C25 codenames.

### Week 2

1. FighterController state machine: locomotion, jump, block, one attack with hitbox/hurtbox.  
2. Hitstop + basic damage/HUD.  
3. Android debug export path documented and smoked on one device.  
4. iOS export path documented (Mac/Xcode requirements); produce one Xcode project smoke if Mac available.  
5. Training spawn + dummy that can block.

### Weeks 3–4

1. Expand to **all 25** character stubs on the select screen (placeholder art OK).  
2. Shared AnimationTree template + retarget pipeline for humanoids.  
3. Throw, launcher, simple juggle; one wall interaction prototype.  
4. Move data import from CSV for at least 3 characters with divergent archetypes (all-rounder, grappler, keep-out).  
5. Performance baseline capture on mid-tier Android.  
6. Freeze Phase 1 exit criteria checklist for “scaffold complete.”

**Exit criteria for “4-week success”:** two humans can play a local match with touch controls; 25 IDs appear on select; combat data pipeline exists; Android package runs on device; IP hygiene doc is in use.

---

## 8. Legal / IP reminder

- **No Tekken assets, names, logos, stage likenesses, audio, animation libraries, or “almost the same” character designs.**  
- Re-Tekken is an **original** 3D arena fighting game inspired by the *feel* of classic arena fighters, not a remake, fangame, or roster clone.  
- Do not use Bandai Namco trademarks in store listings, tags, or ASO keyword stuffing.  
- Mood references stay internal and genre-level; art and design reviews include an IP pass before public builds.  
- Third-party store assets / fonts / music must be license-cleared and credited; prefer original or clearly licensed packs.  
- If a contributor submits suspicious content, quarantine and replace — do not ship “temporary” infringing placeholders.

---

## Open decisions (do not block scaffolding)

- Final public title vs working title “Re-Tekken”  
- Online scope for 1.0 vs post-1.0 (plan assumes post-1.0)  
- Monetization (premium vs F2P cosmetics) — keep architecture store-agnostic  
- Exact Godot minor version pin after week-1 export smoke  

---

*End of production plan. Update this document when phase gates change; keep engine/platform/roster-from-day-one locks stable.*
