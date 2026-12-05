#!/usr/bin/env bash
set -euo pipefail
root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
cd "$root"
python_bin="${PYTHON:-python3}"
"$python_bin" -c 'import sys; assert sys.version_info[:2] in ((3,11),(3,12)), "Python 3.11 or 3.12 required"'
wheelhouse=""
if [[ $# -gt 0 ]]; then
  [[ $# -eq 2 && "$1" == "--wheelhouse" ]] || { echo "Usage: bash install.sh [--wheelhouse PATH]" >&2; exit 2; }
  wheelhouse="$(cd -- "$2" && pwd)"
fi
if [[ -z "$wheelhouse" ]]; then
  wheelhouse="$root/.wheelhouse-$("$python_bin" -c 'import sys; print(str(sys.version_info.major)+"."+str(sys.version_info.minor))')"
  if [[ ! -e "$wheelhouse" ]]; then "$python_bin" scripts/wheelhouse.py prepare "$wheelhouse"; fi
fi
"$python_bin" scripts/wheelhouse.py verify "$wheelhouse"
"$python_bin" -m venv .venv
".venv/bin/python" -m pip --disable-pip-version-check install --no-index --find-links "$wheelhouse" -r requirements-lock.txt aethergraph
".venv/bin/python" -m pip check
".venv/bin/python" -m aethergraph doctor
