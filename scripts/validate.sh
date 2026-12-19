#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
if command -v py >/dev/null && [[ "${OS:-}" == Windows_NT ]]; then
    python_cmd=(py -3)
else
    python_cmd=(python3)
fi
"${python_cmd[@]}" scripts/benchmark.py engineering-coach validate
"${python_cmd[@]}" scripts/benchmark.py invariant-coach validate
"${python_cmd[@]}" scripts/benchmark.py tdd-coach validate
"${python_cmd[@]}" -B scripts/test_benchmark.py
"${python_cmd[@]}" scripts/test_skill_links.py
work=$(mktemp -d)
trap 'rm -f "$work/oracles.exe" "$work/oracles.pdb" && rmdir "$work"' EXIT
rustc --edition 2021 --test skills/invariant-coach/examples/oracles.rs -C debuginfo=0 -o "$work/oracles.exe"
"$work/oracles.exe"
