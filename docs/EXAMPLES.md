# Choosing a lookup method

These examples target the **0.5.0.dev1** development core. They do not
assume that a public package index, the default branch or an earlier
release includes these features. Use a trusted set of [staged files](ARTIFACTS.md)
in a fresh environment. In the commands below, set `dist` to the absolute
path of the selected build's `dist` directory. Run outside the checkout.

```sh
python -I -m pip install --no-index --no-deps "$dist"/lulzprime-*.whl
python -I -m lulzprime resolve 10
```

## No data: start here

The result is 29, the tenth prime. Counting primes up to 10 answers a
different question: `python -I -m lulzprime pi 10` prints 4. A range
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

Install only the data you need. The first open verifies the full file.
Reuse the handle across calls to avoid paying that cost each time.
On measured workloads, a cluster of nearby ranks benefited more than
uniformly scattered requests. See [the comparison](../benchmarks/results/rank_study.md).

```sh
python -I -m pip install --no-index --no-deps "$dist"/lulzprime_data_offset8-*.whl
python -I -m lulzprime index 10 1 8000000
```

```pycon
>>> with lp.PrimeIndex.open() as direct:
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
>>> with lp.PrimeIndex.open() as direct:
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
see the [classic API's limits](0.2.0/part_2.md).

```sh
python -I -m pip install --no-index --no-deps "$dist"/lulzprime_data_wheel32-*.whl
python -I -m lulzprime index --profile wheel32 --contains 0 1 2 3 5 7 141650939
```

```pycon
>>> with lp.PrimeIndex.open(profile="wheel32") as bitmap:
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
python -I -m pip install --no-index --no-deps "$dist"/lulzprime_data_sparse10-*.whl
python -I -m lulzprime index --profile sparse10 1 8000001 10000000
```

```pycon
>>> with lp.PrimeIndex.open(profile="sparse10") as sparse:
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

## Verify or roll back

To check these Python examples from a trusted checkout, install the core
and all three data wheels in a disposable environment. Run
`python -I -m doctest /checkout/docs/EXAMPLES.md` from outside the checkout.
The shell commands are not executed by doctest. The [installation
checks](../tools/qualify_index.sh) exercise the CLI and independent removal.

If the data fail validation, close the handle and use a retained, verified
copy or the classic API. Do not edit the profile digest. Follow the
[rollback procedure](MIGRATION.md) before re-enabling the index.
