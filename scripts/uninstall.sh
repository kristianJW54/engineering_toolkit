#!/usr/bin/env bash
set -euo pipefail
script_dir=$(cd "$(dirname "$0")" && pwd)
if [[ "${OS:-}" == Windows_NT ]] && command -v py >/dev/null; then
    exec py -3 "$script_dir/skill_links.py" uninstall "$@"
fi
exec python3 "$script_dir/skill_links.py" uninstall "$@"
