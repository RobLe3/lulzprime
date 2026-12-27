#!/usr/bin/env bash
# Call only on a fresh, disposable core-only environment outside the checkout.
set -euo pipefail
unset PYTHONPATH
py=$1
data=$2
root=$(cd "$(dirname "$0")/.." && pwd)
"$py" -I -c 'import sys; assert sys.prefix != sys.base_prefix'
mkdir "$data"
test "$("$py" -I -m lulzprime resolve 10)" = 29
if "$py" -I -m lulzprime index 10; then exit 1; fi
"$py" -I "$root/tools/build_index.py" "$data"
"$py" -I "$root/tools/data_wheel.py" "$data/offset8-v1.lpx" "$data"
"$py" -I -m pip install --no-index --no-deps "$data"/*.whl
"$py" -I -m pip check
"$py" -I -m lulzprime index 10 1 8000000 | "$py" -I -c '
import json, sys
assert json.load(sys.stdin) == dict(profile="offset8", max_rank=8000000,
    max_integer=141650939, on_miss="raise", misses=0, values=[29, 2, 141650939])'
"$py" -I -B "$root/benchmarks/installed_index.py" offset8 "$data/offset8-v1.lpx"
"$py" -I -m pip uninstall -y lulzprime-data-offset8
if "$py" -I -m lulzprime index --on-miss classic 10; then exit 1; fi
test "$("$py" -I -m lulzprime resolve 10)" = 29
"$py" -I -c 'from lulzprime import PrimeIndex
import sys
with PrimeIndex.open(path=sys.argv[1]) as index:
    assert index.resolve_many([10,1,8000000]) == [29,2,141650939]' "$data/offset8-v1.lpx"
