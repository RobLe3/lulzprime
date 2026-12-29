# Choosing a lookup method

Install the core and build local files as in [the user guide](USAGE_1_1.md).
Set `dist` to the absolute map directory and export
`LULZPRIME_EXAMPLE_MAPS="$dist"`. No private data wheels are needed.
Use a fresh environment outside the checkout.

```sh
python -I -m lulzprime resolve 10
```

## No data: start here

The result is 29, the tenth prime. Counting primes up to 10 answers a
different question: `python -I -m lulzprime pi 10` prints 4. The CLI
requires a bound of at least 2. A range
includes both endpoints. Classic calls do not start using a table just
because a data wheel is installed.

```pycon
>>> import lulzprime as lp
>>> lp.resolve(10)
29
>>> lp.resolve_many([10, 1, 10])
[29, 2, 29]
>>> lp.between(11, 19)
[11, 13, 17, 19]
>>> lp.next_prime(11), lp.prev_prime(11)
(11, 11)
>>> lp.is_prime(541), lp.is_prime(540)
(True, False)

```

## Repeated nearby ranks: offset8

Install only the data you need. Every open verifies the full file.
Reuse the handle across calls to avoid paying that cost each time.
The following Python examples use installed data packages by default.
To use the reviewed files without installing data packages, set
`LULZPRIME_EXAMPLE_MAPS` to the directory containing the three LPXI files
before starting Python. This variable belongs to the examples, not the
library. For the CLI, supply `--path "$dist/offset8-v1.lpx"` or the matching
file for the selected profile.

```sh
python -I -m lulzprime index --path "$dist/offset8-v1.lpx" 10 1 8000000
```

```pycon
>>> import os
>>> from pathlib import Path
>>> def table(profile):
...     folder = os.environ.get("LULZPRIME_EXAMPLE_MAPS")
...     return Path(folder) / (profile + "-v1.lpx") if folder else None
>>> with lp.PrimeIndex.open(path=table("offset8")) as direct:
...     print(direct.profile, direct.on_miss, direct.max_rank)
...     print(direct.resolve_many(iter([10, 1, 8_000_000, 10])))
offset8 raise 8000000
[29, 2, 141650939, 29]
>>> direct.closed
True

```

Validate all ranks before resolving any. Positions in error messages
start at zero. An invalid final item takes priority over an earlier
out-of-coverage rank. A valid but uncovered rank raises by default.

```pycon
>>> with lp.PrimeIndex.open(path=table("offset8")) as direct:
...     try:
...         direct.resolve_many([8_000_001, 0])
...     except ValueError as exc:
...         print(exc)
...     try:
...         direct.resolve(8_000_001)
...     except lp.CoverageError:
...         print("outside offset8")
Invalid index at position 1: index must be >= 1, got 0
outside offset8

```

Explicit `on_miss="classic"` resolves distinct uncovered ranks using the
classic algorithm. Even one miss can take tens of seconds. It never
substitutes an estimate or repairs a missing or damaged file. For ranks
just above eight million, consider sparse10 instead.

## Is this integer prime? wheel32

The rank limit is eight million, but the **integer** limit is 141,650,939.
A negative number or an integer above that limit is outside the profile,
not a known composite. For navigation without a bitmap,
see the [classic API's limits](PUBLIC_API.md).

```sh
python -I -m lulzprime index --path "$dist/wheel32-v1.lpx" --profile wheel32 --contains 0 1 2 3 5 7 141650939
```

```pycon
>>> with lp.PrimeIndex.open(profile="wheel32", path=table("wheel32")) as bitmap:
...     print([bitmap.contains(x) for x in [0, 1, 2, 3, 5, 7, bitmap.max_integer]])
...     print(bitmap.resolve(bitmap.max_rank))
...     try:
...         bitmap.contains(bitmap.max_integer + 1)
...     except lp.CoverageError:
...         print("unknown here")
[False, False, True, True, True, True, True]
141650939
unknown here

```

## Ranks through ten million: sparse10

This profile saves space by storing waypoints. The reader sieves locally
between them. Scattered requests can require many separate intervals.
A small file does not guarantee a short query or a low-cost build.

```sh
python -I -m lulzprime index --path "$dist/sparse10-v1.lpx" --profile sparse10 1 8000001 10000000
```

```pycon
>>> with lp.PrimeIndex.open(profile="sparse10", path=table("sparse10")) as sparse:
...     print(sparse.resolve_many([1, 8_000_001, 10_000_000]))
[2, 141650963, 179424673]

```

## Simulation is separate

A seeded simulation is reproducible with the same implementation and
settings. It can produce composites. Never use it to answer an exact
prime query. A generator streams values, but JSON export collects them.

```pycon
>>> sample = lp.simulate(5, seed=42)
>>> sample == list(lp.simulate(5, seed=42, as_generator=True))
True
>>> any(not lp.is_prime(n) for n in sample)
True
>>> lp.simulation_to_json(sample, n_steps=5, seed=42)["schema"]
'lulzprime.simulation.v0.2'

```

## 1.1 only: inspect a correction or route between maps

These are opt-in experiments. Run this block after the shared examples
in the same session. The first map covers rank 10. Only the second
covers rank 8,000,001. No fallback or automatic cache is involved.

```python
from lulzprime.navigation import explain
from lulzprime.routing import route_many

trace = explain(10_000)
assert (trace.missing, trace.prime, trace.prime_count) == (40, 104729, 10000)
with (lp.PrimeIndex.open(profile="wheel32", path=table("wheel32")) as first,
      lp.PrimeIndex.open(profile="sparse10", path=table("sparse10")) as second):
    assert route_many([8000001, 10, 8000001], first, second) == [141650963, 29, 141650963]
```

## Verify or roll back

Set `DOCS` to the absolute documentation directory in the matching source
archive or checkout. With the reviewed core installed, this command
checks the shared Python prompts using the files directly:

```sh
LULZPRIME_EXAMPLE_MAPS="$dist" python -IB -m doctest "$DOCS/EXAMPLES.md"
```

With all three data wheels installed, unset that variable to check package
lookup instead. Doctest does not execute the shell commands or the 1.1-only
block. The standalone contract check covers the CLI and the 1.1 example.

If the data fail validation, close the handle and use a retained, verified
copy or the classic API. Do not edit the profile digest. Repeat the
failing query and verify parity before re-enabling the index.
