#!/usr/bin/env bash
# Smoke: ensure c01–c25 CharacterDef stubs exist.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
missing=0
for i in $(seq -w 1 25); do
  id="c${i}"
  # seq -w gives 01..25
  matches=("$ROOT"/godot/characters/${id}_*/character_def.tres)
  if [[ ! -f "${matches[0]}" ]]; then
    echo "MISSING CharacterDef for ${id}"
    missing=$((missing + 1))
  fi
done
if [[ "$missing" -gt 0 ]]; then
  echo "FAIL: ${missing} character stubs missing"
  exit 1
fi
echo "OK: 25 CharacterDef stubs present"
