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

# wheel32 must function on its own after removal of offset8.
"$py" -I "$root/tools/build_index.py" --profile wheel32 "$data"
"$py" -I "$root/tools/data_wheel.py" --profile wheel32 "$data/wheel32-v1.lpx" "$data"
"$py" -I -m pip install --no-index --no-deps "$data"/lulzprime_data_wheel32-*.whl
"$py" -I -m lulzprime index --profile wheel32 --contains 0 1 2 3 5 7 141650939 | "$py" -I -c '
import json, sys
assert json.load(sys.stdin)["contains"] == [False,False,True,True,True,True,True]'
if "$py" -I -m lulzprime index --profile wheel32 --contains 141650940; then exit 1; fi
if "$py" -I -m lulzprime index 10; then exit 1; fi
"$py" -I -B "$root/benchmarks/installed_index.py" wheel32 "$data/wheel32-v1.lpx"
"$py" -I "$root/tools/verify_ranks.py" wheel32 "$data/wheel32-v1.lpx"
"$py" -I -m pip uninstall -y lulzprime-data-wheel32
if "$py" -I -m lulzprime index --profile wheel32 10; then exit 1; fi
test "$("$py" -I -m lulzprime resolve 10)" = 29

# No dense table or bitmap package is present during sparse navigation.
"$py" -I "$root/tools/build_index.py" --profile sparse10 "$data"
"$py" -I "$root/tools/data_wheel.py" --profile sparse10 "$data/sparse10-v1.lpx" "$data"
"$py" -I -m pip install --no-index --no-deps "$data"/lulzprime_data_sparse10-*.whl
"$py" -I -m lulzprime index --profile sparse10 1 8000001 10000000 | "$py" -I -c '
import json, sys
assert json.load(sys.stdin)["values"] == [2,141650963,179424673]'
"$py" -I -B "$root/benchmarks/installed_index.py" sparse10 "$data/sparse10-v1.lpx"
"$py" -I "$root/tools/verify_ranks.py" sparse10 "$data/sparse10-v1.lpx"
"$py" -I -m pip uninstall -y lulzprime-data-sparse10
if "$py" -I -m lulzprime index --profile sparse10 10; then exit 1; fi
test "$("$py" -I -m lulzprime resolve 10)" = 29
