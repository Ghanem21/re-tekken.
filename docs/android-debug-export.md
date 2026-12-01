# Android debug APK export

Sideloadable **debug** builds for trying Re-Tekken on a phone. Not a Play Store release.

## Prerequisites

| Tool | Notes |
|------|--------|
| **Godot 4.3** editor binary | Same minor as `godot/project.godot` features |
| **Android export templates** | Install `4.3.stable` templates (Editor → Manage Export Templates, or unpack the official `.tpz` into `~/.local/share/godot/export_templates/4.3.stable/`) |
| **OpenJDK 17+** | `java` on `PATH` |
| **Android SDK** | `ANDROID_HOME` with `platform-tools`, `platforms;android-34`, `build-tools;34.0.0` (NDK optional for non-Gradle APK export) |

Debug signing uses the standard Android debug keystore (`androiddebugkey` / `android`) via Editor Settings or:

```bash
export GODOT_ANDROID_KEYSTORE_DEBUG_PATH=/path/to/debug.keystore
export GODOT_ANDROID_KEYSTORE_DEBUG_USER=androiddebugkey
export GODOT_ANDROID_KEYSTORE_DEBUG_PASSWORD=android
```

Never commit keystores or passwords. `godot/export_presets.cfg` is gitignored; the secrets-free template is `godot/export_presets.cfg.example`.

> Godot’s `ConfigFile` format uses `;` for comments. Do **not** use `#` in `export_presets.cfg` — presets will fail to load.

## One-command export

From the repo root:

```bash
export ANDROID_HOME=/path/to/Android/Sdk
export GODOT_BIN=/path/to/Godot_v4.3-stable_linux.x86_64   # if not on PATH
./scripts/export_android_debug.sh
```

Default output: `godot/build/re-tekken-debug.apk`

Custom output path:

```bash
./scripts/export_android_debug.sh /tmp/re-tekken-debug.apk
```

## Manual (Godot editor)

1. Copy `godot/export_presets.cfg.example` → `godot/export_presets.cfg`.
2. Editor Settings → Export → Android: set **Java SDK** and **Android SDK** paths; ensure debug keystore is set.
3. Project → Export → **Android Debug** → Export Project (debug).

## Install on a phone (sideload)

1. On the phone: **Settings → Security** (or Apps) → enable **Install unknown apps** / allow your file manager or browser.
2. Copy `re-tekken-debug.apk` to the phone (USB, Drive, etc.).
3. Open the APK and install. Landscape lock is expected.
4. Optional USB install from a machine with `adb`:

```bash
adb install -r path/to/re-tekken-debug.apk
```

Controls: on-screen virtual pad (P1). Physical gamepad also works if mapped.

## Dependency note

This export path is independent of the character-select UI PR. Builds from `main` after the combat-loop merge play C01 vs C02 local versus on boot.
