# lulzprime

[**1.1.0 on PyPI**](https://pypi.org/project/lulzprime/1.1.0/) · [GitHub release](https://github.com/RobLe3/lulzprime/releases/tag/v1.1.0) · [Visual guide](.github/README.md) · [Documentation](docs/README.md) · [Release notes](docs/RELEASE_NOTES_1_1_0.md)

## What LULZprime Is

The **100th prime is 541**. There are **25 primes at or below 100**.
Use `resolve` for the first question and `pi` for the second. Both work
offline with the Python standard library. No data download is required.

## Installation

Use CPython 3.10–3.14 in a fresh environment. The examples here target the published **1.1.0** package. Use the [matching source archive](docs/USAGE_1_1.md#download-the-source-tools) for 1.1.0 tools.

```sh
python -m pip install lulzprime==1.1.0
python -I -m lulzprime resolve 10
```

Expect `29`. [Install offline](docs/USAGE_1_1.md#install-offline) or [upgrade alongside 0.2.0](docs/MIGRATION.md).

## Python API Quickstart

```python
import lulzprime as lp
from lulzprime.pi import pi

assert lp.forecast(100) == 513         # An estimate, not the answer
assert pi(513) == 97
assert lp.resolve(100) == 541
assert lp.is_prime(541) and (pi(540), pi(541)) == (99, 100)
assert pi(100) == 25
assert lp.resolve_many([10, 1, 10]) == [29, 2, 29]
assert lp.between(11, 19) == [11, 13, 17, 19]
assert (lp.prev_prime(520), lp.next_prime(520)) == (509, 521)
assert lp.next_prime(11) == 11
assert lp.simulate(5, seed=42) == [2, 8, 10, 12, 14]
```

## CLI Quickstart

```sh
python -m lulzprime resolve 100
python -m lulzprime pi 100
python -m lulzprime simulate 5 --seed 42
python -m lulzprime --help
```

Expect 541, 25 and then five simulated values. Four of those values
are composite. Use the simulator to study spacing, not to find primes.

## Core Concepts

Use `forecast` to estimate a destination, classic lookup to verify a prime,
and a verified local index to retrieve covered ranks without running the
classic search. Simulation is independent of all three.

## Public API

Positions start at one. `resolve_many` validates the batch and preserves
order and duplicates. `between` and `between_many` include both ends.
Both neighbours include their input if it is prime. Use `is_prime`
within its deterministic range, 0 to 2⁶⁴ − 1. Large ranges allocate
a list of results. For legacy simulation exports use `simulation_to_json`
for a dictionary or `simulation_to_json_string` for JSON text.
Keep the same seed and settings for reproducibility. The legacy
simulator uses shared random state. The published replay has its own stream.

## Guarantees

A forecast is an estimate. A rank lookup checks a prime and its position. An index answers within verified coverage or follows an explicit fallback policy. It never silently substitutes a simulated value.

### Meissel-Lehmer Backend

The classic resolver forecasts a starting point, uses exact prime counts to refine it, and checks the result. Counting π(x) and resolving the nth prime are different workloads. The thresholds below apply to **x**, not the requested rank. The Python counting function returns zero for 0 and 1; the CLI `pi` command requires at least 2.

| Bound x | Default counting method |
|---|---|
| Below 2 | Return zero for 0 and 1 |
| 2 through 99,999 | Simple sieve |
| 100,000 through 249,999 | Segmented sieve |
| 250,000 and above | Meissel |

In 1.1.0, changing either setting affects the next count without reimporting. Version 0.2.0 captured both values at import, so the same code could return the right count through the wrong backend.

```python
import lulzprime.config as config
from lulzprime.pi import pi

previous = config.ENABLE_LEHMER_PI
try:
    config.ENABLE_LEHMER_PI = False
    assert pi(250_000) == 22_044  # Segmented sieve
finally:
    config.ENABLE_LEHMER_PI = previous
```

With Meissel enabled, `config.LEHMER_PI_THRESHOLD` sets its lower bound. Inputs below 100,000 still take the small-input path. Both settings are process-wide; coordinate changes with other callers.

## Inspect a correction or repeat an experiment

```python
from lulzprime.navigation import explain, resolve_steered
from lulzprime.reference import replay

t = explain(10_000)
print(t.estimate, t.estimate_count, t.missing)  # 104307, 9960, 40
print(t.direction, t.displacement)             # forward, 422
for probe in t.probes:
    print(probe.lower, probe.point, probe.upper, probe.count, probe.steered)
assert t.prime == resolve_steered(10_000) == 104729
for row in replay("B2-V"):
    print(row.experiment.seed, row.step, row.position, row.prime_count)
assert (row.step, row.position, row.prime_count) == (500000, 7352301, 498942)
```

The exact method checks primality and rank. A correct count at a composite
integer may still require moving backward. Guided correction uses signed
rank error and local spacing, then narrows a verified bracket. This extension
is distinct from the original algorithm. It does not replace the default
resolver. Guided correction is opt-in and experimental. It can be slower.

The reference reproduces the executable Annex B.2 of OMPC v1.33.7lulz.
Simulated positions can be composite. Finite agreement is not convergence:
the count error is −0.2116% at 500k and −5.63362% at 10M. The printed
Table 6 means at feedback 0.8 and 1.2 are 8.574 and 5.468. Replay gives
8.582 and 5.622. The direction agrees, but the differences are unexplained.
All five Table 7 positions matched. The shorter reversal test is partial.
Keep `simulate` for the older random stream. The matching source archive
contains three checks. Run them with the installed interpreter from the
parent of the [unpacked archive](docs/USAGE_1_1.md#download-the-source-tools), outside any development checkout:

```sh
python -IB lulzprime-1.1.0/tools/verify_gate_iv.py
python -IB lulzprime-1.1.0/tools/finite_ompc.py
python -IB lulzprime-1.1.0/tools/qualify_ompc.py
```

## Optional offline maps

With a verified source archive unpacked and that core installed, build
local indexes from the same parent directory. No data-package download is necessary.

```sh
python -IB lulzprime-1.1.0/tools/build_index.py --profile offset8 maps
python -IB lulzprime-1.1.0/tools/build_index.py --profile wheel32 maps
python -IB lulzprime-1.1.0/tools/build_index.py --profile sparse10 maps
```

```python
from lulzprime import PrimeIndex
from lulzprime.routing import route_many
with (PrimeIndex.open(profile="wheel32", path="maps/wheel32-v1.lpx") as a,
      PrimeIndex.open(profile="sparse10", path="maps/sparse10-v1.lpx") as b):
    assert b.resolve_many([1026, 1024, 1025]) == [8171, 8161, 8167]
    assert a.contains(29) and not a.contains(30)
    assert route_many([8000001, 10, 8000001], a, b) == [141650963, 29, 141650963]
```

A single reader raises `CoverageError` above its rank limit unless you pass
`on_miss="classic"` to `PrimeIndex.open`. Membership requires wheel32
and raises `CoverageError` outside its integer domain. Missing files raise
`FileNotFoundError`; incompatible or damaged data raises `IndexDataError`. On the experimental router,
explicitly select `on_miss="steered"` or `"classic"` for exact recovery.
This may be slow. Never continue through a file integrity error. Close
the reader and restore verified files, or use the independent classic API.
There is no automatic page cache. Choose offset8 for repeated rank lookup,
wheel32 for membership or smaller storage, sparse10 for greater reach.

| Profile | What it provides | Exact rank limit | File bytes |
|---|---|---:|---:|
| `offset8` | Repeated rank lookup | 8,000,000 | 9,000,056 |
| `wheel32` | Rank lookup and membership for 0–141,650,939 | 8,000,000 | 5,721,754 |
| `sparse10` | Wider coverage with local sieving | 10,000,000 | 78,192 |

## Safety and Determinism

Response time depends on rank, backend, interpreter and hardware. Neither a fixed maximum latency nor a universal rank limit has been established. The 25 MB target refers to measured whole-process peak resident memory for a specified workload, not a guarantee for every installation. The source archive includes the interface contract and measured limits. Map construction can require much more memory than reading a finished file.

## Practical Performance

In the 1.1.0 comparison, guided correction lost to both classic and
midpoint searches at rank 190,527. Opening and verifying an index can
also cost more than a single lookup. Neither result predicts the fastest
method for a new workload. See [matched measurements and regressions](docs/navigation/performance.md).

## Documentation

- [Python and CLI](docs/navigation/guide.md) · [API and exceptions](docs/PUBLIC_API.md) · [Examples](docs/EXAMPLES.md)
- [Choose an index](docs/navigation/indexes.md) · [File format and checksums](docs/INDEX.md)
- [OMPC reproduction and open findings](docs/navigation/research.md)
- [Documentation by version](docs/README.md) · [Changelog](CHANGELOG.md)

## Maintenance Status

Use [PyPI](https://pypi.org/project/lulzprime/1.1.0/) for the 1.1.0 wheel and source. The wheel needs no checkout. The source archive includes the optional map builder and scientific verification tools. See the [development log](docs/navigation/development.md) for historical snapshots.

## Recovery

Keep the previous environment and original verified files. Test an
upgrade in a new environment. If installation stops or validation
fails, use the previous environment. Do not repair a damaged map in
place. See [migration and rollback](docs/MIGRATION.md) for the recovery steps.

## Project and research

- [Source at v1.1.0](https://github.com/RobLe3/lulzprime/tree/v1.1.0)
- [Release history](https://pypi.org/project/lulzprime/#history)
- [Questions and issue reports](https://github.com/RobLe3/lulzprime/issues)
- [Optimus Markov Prime Conjecture](https://doi.org/10.5281/zenodo.22083856), Roble Mumin, v1.33.7lulz
- [MIT licence](https://github.com/RobLe3/lulzprime/blob/v1.1.0/LICENSE)

## How to Support

If lulzprime saves you money, please consider donating 1% of the savings to
people experiencing homelessness or a local support organisation. This
request is voluntary and separate from the MIT licence.

## Development

### Setup

Use a fresh development environment with the repository's `dev` extra.
Keep that installation separate from the wheel and source archive under test.

### Project Structure

The core is in `src/lulzprime`, examples are in `docs`, and the repository
has separate `tests`, `benchmarks` and `experiments` directories.

### Contributing

See [the contribution terms](https://github.com/RobLe3/lulzprime/blob/v1.1.0/CONTRIBUTING.md).
Discuss new features and algorithm changes before implementation.

## What LULZprime Is NOT

Simulation does not certify primes. The observed behaviour of a finite run cannot establish convergence.

## Non-Goals

This is a numerical and educational library. It makes no cryptographic
guarantees and does not claim that a statistical model predicts primes.

## License

MIT. The licence text is included with the distribution.

## Citation

Please credit Roble Mumin's [original OMPC paper](https://doi.org/10.5281/zenodo.22083856).
Include the software version, seed or index profile where relevant.

## Support & Issues

For [issue reports](https://github.com/RobLe3/lulzprime/issues), include
the version, Python interpreter, platform, input and expected answer.
