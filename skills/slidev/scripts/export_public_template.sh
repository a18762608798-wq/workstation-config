#!/usr/bin/env bash
# Standalone decks only. Keep existing workspace exporters intact.
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.."
exec python3 scripts/portable.py "$@"
