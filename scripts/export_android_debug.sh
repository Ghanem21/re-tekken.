#!/usr/bin/env bash
# Build a sideloadable Re-Tekken debug APK with Godot 4.3 + Android SDK.
#
# Usage (from repo root):
#   ./scripts/export_android_debug.sh [output.apk]
#
# Required:
#   - Godot 4.3 editor binary (GODOT_BIN or `godot` / `godot4` on PATH)
#   - Matching Android export templates installed for 4.3.stable
#   - ANDROID_HOME / ANDROID_SDK_ROOT with platform-tools + build-tools + android-34
#   - OpenJDK 17+ (java on PATH)
#
# Optional env:
#   GODOT_BIN                 Path to Godot editor binary
#   GODOT_ANDROID_KEYSTORE_DEBUG_PATH / _USER / _PASSWORD
#   ANDROID_HOME              Android SDK root
#
# Does not commit keystores. export_presets.cfg is generated from the example.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
GODOT_DIR="$ROOT/godot"
OUT_APK="${1:-$GODOT_DIR/build/re-tekken-debug.apk}"
PRESET_NAME="Android Debug"
EXAMPLE="$GODOT_DIR/export_presets.cfg.example"
PRESETS="$GODOT_DIR/export_presets.cfg"

die() { echo "error: $*" >&2; exit 1; }

resolve_godot() {
  if [[ -n "${GODOT_BIN:-}" && -x "${GODOT_BIN}" ]]; then
    echo "$GODOT_BIN"
    return
  fi
  for candidate in godot4 godot Godot_v4.3-stable_linux.x86_64; do
    if command -v "$candidate" >/dev/null 2>&1; then
      command -v "$candidate"
      return
    fi
  done
  if [[ -x /tmp/godot-dl/Godot_v4.3-stable_linux.x86_64 ]]; then
    echo /tmp/godot-dl/Godot_v4.3-stable_linux.x86_64
    return
  fi
  die "Godot 4.3 editor binary not found. Set GODOT_BIN."
}

[[ -f "$EXAMPLE" ]] || die "missing $EXAMPLE"
[[ -d "$GODOT_DIR" ]] || die "missing godot project at $GODOT_DIR"

command -v java >/dev/null 2>&1 || die "java not found (need OpenJDK 17+)"

ANDROID_HOME="${ANDROID_HOME:-${ANDROID_SDK_ROOT:-}}"
[[ -n "$ANDROID_HOME" ]] || die "ANDROID_HOME / ANDROID_SDK_ROOT not set"
[[ -d "$ANDROID_HOME" ]] || die "Android SDK not found at $ANDROID_HOME"

GODOT="$(resolve_godot)"
echo "Using Godot: $GODOT"
echo "Android SDK: $ANDROID_HOME"
echo "Output APK:  $OUT_APK"

# Ensure local presets exist (gitignored). Godot ConfigFile rejects '#' comments.
cp -f "$EXAMPLE" "$PRESETS"
if grep -q '^#' "$PRESETS"; then
  die "$PRESETS contains '#' comments; use ';' only (see export_presets.cfg.example)"
fi
# Point export_path at requested output (path relative to project dir preferred).
# Godot resolves relative export paths against the project directory.
mkdir -p "$(dirname "$OUT_APK")"
REL_OUT="$OUT_APK"
case "$OUT_APK" in
  "$GODOT_DIR"/*) REL_OUT="${OUT_APK#"$GODOT_DIR"/}" ;;
esac
# Rewrite export_path in the copied presets for this run.
python3 - "$PRESETS" "$REL_OUT" <<'PY'
import sys
path, out = sys.argv[1], sys.argv[2]
text = open(path, encoding="utf-8").read().splitlines()
out_lines = []
for line in text:
    if line.startswith("export_path="):
        out_lines.append(f'export_path="{out}"')
    else:
        out_lines.append(line)
open(path, "w", encoding="utf-8").write("\n".join(out_lines) + "\n")
PY

# Default debug keystore if caller did not provide one.
if [[ -z "${GODOT_ANDROID_KEYSTORE_DEBUG_PATH:-}" ]]; then
  DEFAULT_KS="${HOME}/.local/share/godot/keystores/debug.keystore"
  mkdir -p "$(dirname "$DEFAULT_KS")"
  if [[ ! -f "$DEFAULT_KS" ]]; then
    if [[ -f "${HOME}/android-debug/debug.keystore" ]]; then
      cp "${HOME}/android-debug/debug.keystore" "$DEFAULT_KS"
    else
      keytool -genkeypair -v \
        -keystore "$DEFAULT_KS" \
        -storepass android \
        -alias androiddebugkey \
        -keypass android \
        -keyalg RSA -keysize 2048 -validity 10000 \
        -dname "CN=Android Debug,O=Aegis Circuit,C=US" >/dev/null
    fi
  fi
  export GODOT_ANDROID_KEYSTORE_DEBUG_PATH="$DEFAULT_KS"
  export GODOT_ANDROID_KEYSTORE_DEBUG_USER="${GODOT_ANDROID_KEYSTORE_DEBUG_USER:-androiddebugkey}"
  export GODOT_ANDROID_KEYSTORE_DEBUG_PASSWORD="${GODOT_ANDROID_KEYSTORE_DEBUG_PASSWORD:-android}"
fi

# Patch editor settings Android/Java paths when the settings file exists.
SETTINGS="${HOME}/.config/godot/editor_settings-4.3.tres"
JAVA_HOME_GUESS="$(dirname "$(dirname "$(readlink -f "$(command -v java)")")")"
# OpenJDK path on Ubuntu is often /usr/lib/jvm/java-*-openjdk-amd64
if [[ -d /usr/lib/jvm ]]; then
  for jdir in /usr/lib/jvm/java-17-openjdk-amd64 /usr/lib/jvm/java-21-openjdk-amd64 /usr/lib/jvm/java-*-openjdk-amd64; do
    if [[ -d "$jdir" ]]; then
      JAVA_HOME_GUESS="$jdir"
      break
    fi
  done
fi
if [[ -f "$SETTINGS" ]]; then
  python3 - "$SETTINGS" "$ANDROID_HOME" "$JAVA_HOME_GUESS" <<'PY'
import re, sys
path, sdk, java = sys.argv[1], sys.argv[2], sys.argv[3]
text = open(path, encoding="utf-8").read()
def set_opt(src, key, value):
    pattern = rf'(export/android/{re.escape(key)}\s*=\s*)".*?"'
    repl = rf'\1"{value}"'
    if re.search(pattern, src):
        return re.sub(pattern, repl, src, count=1)
    return src
text = set_opt(text, "android_sdk_path", sdk)
text = set_opt(text, "java_sdk_path", java)
open(path, "w", encoding="utf-8").write(text)
print(f"Updated editor settings SDK={sdk} JAVA={java}")
PY
fi

export ANDROID_HOME ANDROID_SDK_ROOT="$ANDROID_HOME"

echo "Exporting preset '${PRESET_NAME}'..."
"$GODOT" --headless --path "$GODOT_DIR" --export-debug "$PRESET_NAME" "$REL_OUT"

# Godot may write relative to project dir.
if [[ ! -f "$OUT_APK" && -f "$GODOT_DIR/$REL_OUT" ]]; then
  OUT_APK="$GODOT_DIR/$REL_OUT"
fi
[[ -f "$OUT_APK" ]] || die "export finished but APK missing at $OUT_APK"
ls -lh "$OUT_APK"
echo "OK: $OUT_APK"
