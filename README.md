# lulzprime

[**1.1.1 on PyPI**](https://pypi.org/project/lulzprime/1.1.1/) · [GitHub release](https://github.com/RobLe3/lulzprime/releases/tag/v1.1.1) · [Visual guide](https://github.com/RobLe3/lulzprime/blob/v1.1.1/.github/README.md) · [Documentation](https://github.com/RobLe3/lulzprime/blob/v1.1.1/docs/README.md) · [Release notes](https://github.com/RobLe3/lulzprime/blob/v1.1.1/docs/RELEASE_NOTES_1_1_1.md)

## What LULZprime Is

LULZprime is a pure Python library for exact prime lookup, counting and experiments with prime gaps. It grew out of Roble Mumin's [Optimus Markov Prime Conjecture](https://doi.org/10.5281/zenodo.22083856) (OMPC).

The consecutive primes **521, 523 and 541** leave gaps of 2 and 18. Can a process that draws gaps at random reproduce such local variation while tracking the large-scale density of the primes? OMPC investigates that question. The paper also explores how an analytic estimate can help locate a particular prime. LULZprime implements both ideas independently. Compact indexes grew out of the later work on repeated lookups.

Use `resolve(100)` to find the **100th prime, 541**. Use `pi(100)` to count the **25 primes at or below 100**. Both work
offline with the Python standard library. No data download is required.

[How it works, with equations](https://github.com/RobLe3/lulzprime/blob/v1.1.1/docs/navigation/how-it-works.md) · [Reproduce the research](https://github.com/RobLe3/lulzprime/blob/v1.1.1/docs/navigation/research.md) · [Compare lookup methods](https://github.com/RobLe3/lulzprime/blob/v1.1.1/docs/navigation/performance.md)

## Installation

Use CPython 3.10–3.14 in a fresh environment. Version **1.1.1** updates the documentation. The Python examples also work on 1.1.0. Use the [matching source archive](https://github.com/RobLe3/lulzprime/blob/v1.1.1/docs/USAGE_1_1.md#download-the-source-tools) for 1.1.1 tools.

```sh
python -m pip install lulzprime==1.1.1
python -I -m lulzprime resolve 10
```

Expect `29`. [Install offline](https://github.com/RobLe3/lulzprime/blob/v1.1.1/docs/USAGE_1_1.md#install-offline) or [upgrade or roll back](https://github.com/RobLe3/lulzprime/blob/v1.1.1/docs/MIGRATION.md).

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

The first three commands return 541, 25 and then five simulated values. Four of the five simulated values are composite. The legacy simulator illustrates spacing. Use `resolve` for prime answers.

## Core Concepts

### Simulating gaps

The model compares its position with a density estimate from the Prime Number Theorem. When the simulated positions are too close together, larger gaps become more likely. When they spread too far apart, smaller gaps become more likely. The model tests statistical behaviour. It makes no prediction about individual primes.

The [illustrated explanation](https://github.com/RobLe3/lulzprime/blob/v1.1.1/docs/navigation/how-it-works.md#the-executable-replay) distinguishes the paper's notation, the executable reference experiment and the legacy simulator. Use `lulzprime.reference.replay` for published checkpoints.

### Finding a prime

The default resolver uses an analytic estimate, then narrows a bracket with exact prime counts. It never calls the simulator. The forecast of 513 in the quickstart falls three ranks short. The missing primes are 521, 523 and 541. A count of 100 alone would also admit 542, so we check where the count first reaches 100.

### Reusing a search

A verified local index can answer covered queries without running the classic search. The sparse reader stores a selection of known primes and their ranks, then sieves a nearby interval on demand. When choosing a profile, consider how often you will reuse the file and how closely your requests cluster.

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

A forecast is an estimate. Classic lookup verifies primality and rank. An index answers within verified coverage or follows an explicit fallback policy. It never silently substitutes a simulated value.

### Meissel-Lehmer Backend

The classic resolver forecasts a starting point, uses exact prime counts to refine it, and checks the result. Counting π(x) and resolving the nth prime are different workloads. The thresholds below apply to **x**, not the requested rank. In Python, `pi(0)` and `pi(1)` return zero. Negative integers raise `ValueError`. The CLI `pi` command requires at least 2.

| Bound x | Default counting method |
|---|---|
| 0 or 1 | Return zero |
| 2 through 99,999 | Simple sieve |
| 100,000 through 249,999 | Segmented sieve |
| 250,000 and above | Meissel |

In 1.1.1, the counter reads `ENABLE_LEHMER_PI` and `LEHMER_PI_THRESHOLD` on each call. Version 0.2.0 captured both values at import, so the same code could return the right count through the wrong backend.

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

With Meissel enabled, `config.LEHMER_PI_THRESHOLD` sets its lower bound. Inputs below 100,000 still take the small-input path. Both settings affect the whole process. Coordinate changes with other callers.

## Inspect a correction or repeat an experiment

```python
from lulzprime.navigation import explain, resolve_steered

t = explain(10_000)
print(t.estimate, t.estimate_count, t.missing)  # 104307, 9960, 40
print(t.direction, t.displacement)             # forward, 422
for probe in t.probes:
    print(probe.lower, probe.point, probe.upper, probe.count, probe.steered)
assert t.prime == resolve_steered(10_000) == 104729
```

The forecast was **40 ranks** short. The prime was **422 integers** away. The final probe at 104,733 has the right count, yet it is composite. Moving back to 104,729 locates the prime. Guided correction uses signed rank error and estimated local spacing to propose a probe inside the bracket. This opt-in extension can be slower than the default classic search.

### Replay the OMPC experiment

```python
from lulzprime.reference import control_means, replay

assert control_means() == (8.582, 5.622)
rows = list(replay("B2-V"))
last = rows[-1]
assert (last.step, last.position, last.prime_count) == (500_000, 7_352_301, 498_942)
```

The replay follows executable Annex B.2 of OMPC v1.33.7lulz. At step 500,000, there are 498,942 actual primes through the simulated position 7,352,301. All five Table 7 positions matched. The signed count error was −0.2116% at that final published checkpoint and −5.63362% in the ten-million-step extension. These errors measure simulated density. Exact lookup is independent of them.

For the Table 6 control, the printed means at density signals 0.8 and 1.2 are 8.574 and 5.468. Replay gives 8.582 and 5.622. The direction agrees. The differences remain unexplained. The shorter reversal test produced partial evidence. [Review the experiments and their limits](https://github.com/RobLe3/lulzprime/blob/v1.1.1/docs/navigation/research.md).

Keep `simulate` for the older random stream. The matching source archive
contains three checks. Run them with the installed interpreter from the
parent of the [unpacked archive](https://github.com/RobLe3/lulzprime/blob/v1.1.1/docs/USAGE_1_1.md#download-the-source-tools), outside any development checkout:

```sh
python -IB lulzprime-1.1.1/tools/verify_gate_iv.py
python -IB lulzprime-1.1.1/tools/finite_ompc.py
python -IB lulzprime-1.1.1/tools/qualify_ompc.py
```

## Optional offline maps

With the core installed, [download and verify the PyPI source archive](https://github.com/RobLe3/lulzprime/blob/v1.1.1/docs/USAGE_1_1.md#download-the-source-tools). From the folder containing the unpacked `lulzprime-1.1.1` directory, build only the profiles you need. The Python example below uses both `wheel32` and `sparse10`. No data-package download is necessary.

```sh
python -IB lulzprime-1.1.1/tools/build_index.py --profile offset8 maps
python -IB lulzprime-1.1.1/tools/build_index.py --profile wheel32 maps
python -IB lulzprime-1.1.1/tools/build_index.py --profile sparse10 maps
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
and raises `CoverageError` outside its integer domain. Missing files raise `FileNotFoundError`. Incompatible or damaged data raises `IndexDataError`. For experimental routing, open both readers with their default miss policy. To allow exact computation beyond both maps, pass `on_miss="steered"` or `"classic"` to `route_many`.
This may be slow. Never continue through a file integrity error. Close
the reader and restore verified files, or use the independent classic API.
There is no automatic page cache.

| Profile | What it provides | Exact rank limit | File bytes |
|---|---|---:|---:|
| `offset8` | Repeated rank lookup | 8,000,000 | 9,000,056 |
| `wheel32` | Rank lookup and membership for 0–141,650,939 | 8,000,000 | 5,721,754 |
| `sparse10` | Wider coverage with local sieving | 10,000,000 | 78,192 |

The sparse file holds 9,767 verified rank and prime pairs plus its header. Its 78,192 bytes measure disk storage alone. [See how the reader reconstructs a nearby answer](https://github.com/RobLe3/lulzprime/blob/v1.1.1/docs/navigation/how-it-works.md#reusable-indexes).

## Safety and Determinism

Response time depends on rank, backend, interpreter and hardware. Neither a fixed maximum latency nor a universal rank limit has been established. The 25 MB target refers to measured whole-process peak resident memory for a specified workload, not a guarantee for every installation. The source archive includes the interface contract and measured limits. Map construction can require much more memory than reading a finished file.

## Practical Performance

In the 1.1.0 comparison, guided correction lost to both classic and
midpoint searches at rank 190,527. Opening and verifying an index can
also cost more than a single lookup. Neither result predicts the fastest
method for a new workload. See [matched measurements and regressions](https://github.com/RobLe3/lulzprime/blob/v1.1.1/docs/navigation/performance.md).

## Documentation

- [Python and CLI](https://github.com/RobLe3/lulzprime/blob/v1.1.1/docs/navigation/guide.md) · [API and exceptions](https://github.com/RobLe3/lulzprime/blob/v1.1.1/docs/PUBLIC_API.md) · [Examples](https://github.com/RobLe3/lulzprime/blob/v1.1.1/docs/EXAMPLES.md)
- [Choose an index](https://github.com/RobLe3/lulzprime/blob/v1.1.1/docs/navigation/indexes.md) · [File format and checksums](https://github.com/RobLe3/lulzprime/blob/v1.1.1/docs/INDEX.md)
- [OMPC reproduction and open findings](https://github.com/RobLe3/lulzprime/blob/v1.1.1/docs/navigation/research.md)
- [Documentation by version](https://github.com/RobLe3/lulzprime/blob/v1.1.1/docs/README.md) · [Changelog](https://github.com/RobLe3/lulzprime/blob/v1.1.1/CHANGELOG.md)

## Maintenance Status

Use [PyPI](https://pypi.org/project/lulzprime/1.1.1/) for the 1.1.1 wheel and source. The wheel needs no checkout. The source archive includes the optional map builder and scientific verification tools. See the [development log](https://github.com/RobLe3/lulzprime/blob/v1.1.1/docs/navigation/development.md) for historical snapshots.

## Recovery

Keep the previous environment and original verified files. Test an
upgrade in a new environment. If installation stops or validation
fails, use the previous environment. Do not repair a damaged map in
place. See [migration and rollback](https://github.com/RobLe3/lulzprime/blob/v1.1.1/docs/MIGRATION.md) for the recovery steps.

## Project and research

- [Source at v1.1.1](https://github.com/RobLe3/lulzprime/tree/v1.1.1)
- [Release history](https://pypi.org/project/lulzprime/#history)
- [Questions and issue reports](https://github.com/RobLe3/lulzprime/issues)
- [Optimus Markov Prime Conjecture](https://doi.org/10.5281/zenodo.22083856), Roble Mumin, v1.33.7lulz
- [MIT licence](https://github.com/RobLe3/lulzprime/blob/v1.1.1/LICENSE)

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

See [the contribution terms](https://github.com/RobLe3/lulzprime/blob/v1.1.1/CONTRIBUTING.md).
Discuss new features and algorithm changes before implementation.

## What LULZprime Is NOT

Simulated values can be composite. Finite agreement cannot establish convergence. The fixed gap ceiling in this replay rules out matching the asymptotic density indefinitely.

## Non-Goals

This is a numerical and educational library. It makes no cryptographic
guarantees and does not claim that a statistical model predicts primes.

## License

MIT. The licence text is included with the distribution.

## Citation

The name recalls the paper’s *Lulz Factor*, a weighted checklist for its experiments.

Please credit Roble Mumin's [original OMPC paper, v1.33.7lulz](https://doi.org/10.5281/zenodo.22083856).
Include the software version, seed or index profile where relevant.

## Support & Issues

For [issue reports](https://github.com/RobLe3/lulzprime/issues), include
the version, Python interpreter, platform, input and expected answer.
