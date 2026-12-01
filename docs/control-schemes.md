# Control schemes — Re-Tekken

Original IP only. Device input always flows through `InputAdapter` (`godot/input/`).

## Schemes

| Scheme id | Intent |
|-----------|--------|
| `classic_4button` | LP / RP / LK / RK + directions. Specials use explicit down+button (or future strict motions). |
| `simplified_specials` | **Mobile default.** Same 4 buttons + block; lenient down-sticky and simplified QCF / charge-forward assist map onto the existing fighter down+LP (special) and down+RK (launcher) contracts. |

Accessibility remaps can be added later as additional scheme ids; they stay in the adapter, never in move scripts.

## Leniency presets

Defined in `godot/input/leniency_presets.gd`:

| Preset | Buffer | Down-sticky | Motion gap | Stick gate |
|--------|-------:|------------:|-----------:|-----------:|
| `strict` | 6 | 2 | 6 | 0.55 |
| `standard` | 8 | 4 | 10 | 0.45 |
| `mobile` | 10 | 8 | 14 | 0.38 |

Mobile default pairs `simplified_specials` + `mobile`.

## Virtual pad (landscape)

- Left **stick** zone with visible knob; right **diamond** L/R Punch + L/R Kick; dedicated **BLOCK** / **DASH**.
- Kid/phone-readable: ≥136px attack buttons, ≥280px stick, glanceable **LP / RP / LK / RK** captions (specials in tooltips: Down+LP / Down+RK), high-contrast Circuit chrome via `PadStyle`, default opacity ≥0.7 from `SettingsStub`.
- Scene: `godot/ui/virtual_pad/virtual_pad.tscn`.

## Pause / resume

- In-match overlay: `godot/ui/menus/pause_menu.tscn` — **PAUSED** title, **RESUME**, **QUIT TO MENU** (no extra chrome).
- Phone: HUD **PAUSE** button; keyboard/gamepad: `pause` (Esc / Start) or `ui_cancel`.
- `MatchDirector.set_match_paused` freezes sim ticks; tree pause freezes fighters/pad.

## Desktop / gamepad

Keyboard and joypad maps in `project.godot` (`p1_*` / `p2_*`) remain the physical path. Virtual overlay merges on top when the on-screen pad is used (editor preview / phone).

## Simple CPU opponent

`SimpleCpuController` (`godot/ai/`) drives **P2** through the same `InputAdapter` virtual API (approach, block, poke, occasional down+LP special). Toggle on character select (`MatchSetup.p2_is_cpu`) or the versus HUD. When CPU is on, P2 device input is muted so keyboard cannot fight the brain.

## Smoke

- Static: `python3 scripts/check_mobile_controls.py`
- Headless (Godot): `godot --headless --path godot -s res://input/tests/input_mobile_smoke.gd`
