#!/usr/bin/env bash
set -euo pipefail
SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
FC_BIN="$(command -v FreeCADCmd || command -v freecadcmd || true)"
if [[ -z "$FC_BIN" ]]; then
  echo "ERROR: FreeCADCmd/freecadcmd not found in PATH" >&2
  exit 127
fi
export CPBS_OUTPUT_DIR="${CPBS_OUTPUT_DIR:-$SCRIPT_DIR/output}"
mkdir -p "$CPBS_OUTPUT_DIR"
exec "$FC_BIN" "$SCRIPT_DIR/CPBS_EcoHub_Station.py"
