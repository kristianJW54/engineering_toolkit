#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
if command -v py >/dev/null && [[ "${OS:-}" == Windows_NT ]]; then
    python_cmd=(py -3)
else
    python_cmd=(python3)
fi
for entry in skills/*/SKILL.md; do
    skill_dir=${entry%/SKILL.md}
    "${python_cmd[@]}" scripts/benchmark.py "${skill_dir##*/}" validate
done
"${python_cmd[@]}" -B -m unittest discover -s scripts -p 'test_*.py'
work=$(mktemp -d)
trap 'rm -f "$work/oracles.exe" "$work/oracles.pdb" && rmdir "$work"' EXIT
rustc --edition 2021 --test skills/invariant-coach/examples/oracles.rs -C debuginfo=0 -o "$work/oracles.exe"
"$work/oracles.exe"
