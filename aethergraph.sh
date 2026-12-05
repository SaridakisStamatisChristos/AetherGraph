#!/usr/bin/env bash
set -euo pipefail
root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
[[ -x "$root/.venv/bin/python" ]] || { echo "Run bash install.sh first" >&2; exit 2; }
exec "$root/.venv/bin/python" -m aethergraph "$@"
