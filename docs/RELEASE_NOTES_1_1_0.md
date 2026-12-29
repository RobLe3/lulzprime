# lulzprime 1.1.0 · release notes

This release adds an inspectable exact correction path, a separate replay
of the published OMPC experiments and optional verified local indexes.
The default resolver remains unchanged. No network connection or index
is needed for classic lookup.

## Installation

Published on [PyPI](https://pypi.org/project/lulzprime/1.1.0/) on 29 December 2026.
Use a fresh CPython 3.10–3.14 environment, install the core and check the result:

```sh
python -m pip install lulzprime==1.1.0
python -I -m lulzprime resolve 10
```

Expect 29. See the [offline guide](https://github.com/RobLe3/lulzprime/blob/v1.1.0/docs/USAGE_1_1.md),
[API reference](https://github.com/RobLe3/lulzprime/blob/v1.1.0/docs/PUBLIC_API.md), [examples](https://github.com/RobLe3/lulzprime/blob/v1.1.0/docs/EXAMPLES.md), and [index guide](https://github.com/RobLe3/lulzprime/blob/v1.1.0/docs/INDEX.md).
The [official downloads and checksums](https://github.com/RobLe3/lulzprime/blob/v1.1.0/docs/USAGE_1_1.md#release-files) identify the two Python distributions. Optional data packages are not part of this PyPI release.

The simulator diagnostic now rejects exactly ±15%. Reporting the count difference divided by the step count can change the last digits of drift. This does not change the simulation, prove convergence or alter prime resolution.


## What's new since 0.2.0

You can still use `lulzprime.resolve(n)` to ask for the nth prime.
It doesn't need a map, network connection or scientific simulation.
A forecast is different: it gives a starting point, not the answer.

```python
import lulzprime as lp
from lulzprime.navigation import explain

t = explain(10_000)
assert (t.estimate, t.estimate_count) == (104307, 9960)
assert (t.missing, t.direction, t.displacement) == (40, "forward", 422)
assert t.prime == lp.resolve(10_000) == 104729
assert t.prime_count == 10_000
```

Here, 40 primes were missing at the estimate. The answer was 422
integers away. The trace shows how the search narrowed the interval.
An integer with the right count can still be composite. The final
check requires both primality and the requested rank. The guided
method is an opt-in extension, not a prime prediction result from OMPC.
Keep the classic resolver for independent checks and recovery.

### Repeating the paper

The legacy simulator retains its seeded sequences and calling convention.
Use the separate reference module for the published experiment:

```python
from lulzprime.reference import replay

rows = list(replay("B2-V"))
assert len(rows) == 20
assert (rows[-1].position, rows[-1].prime_count) == (7352301, 498942)
```

These are simulated positions and actual counts at those positions,
not a sequence of certified primes. The executable reference reproduces
the five printed Table 7 positions. Gate IV passed its formula,
feedback direction and extreme-input checks. At feedback 0.8 and 1.2,
the specified seeded experiment gives means of 8.582 and 5.622 instead
of the printed 8.574 and 5.468. The historical difference is unexplained. The short reversal experiment is only a partial success.
The longer extension shows substantial density drift. There is no
claim of convergence. See [the findings](https://github.com/RobLe3/lulzprime/blob/v1.1.0/docs/navigation/research.md) and
[finite replay guide](https://github.com/RobLe3/lulzprime/blob/v1.1.0/docs/navigation/research.md#reproduce-the-paper). The adaptive gap law
failed its independent holdout and is not included.

### Choosing a local index

For a single direct lookup use offset8. For bounded membership choose
wheel32. For greater rank coverage with a smaller file, sparse10
reconstructs from waypoints in either direction. A sparse query may
cost considerably more work than a direct lookup. Locality matters.

| Profile | Last rank | File bytes | Membership |
|---|---:|---:|---|
| offset8 | 8,000,000 | 9,000,056 | No |
| wheel32 | 8,000,000 | 5,721,754 | Through 141,650,939 |
| sparse10 | 10,000,000 | 78,192 | No |

Build the profile from the matching reviewed source archive using
[the index guide](https://github.com/RobLe3/lulzprime/blob/v1.1.0/docs/navigation/indexes.md). An installed core never downloads a map.
Use a context manager and a trusted path. By default an uncovered rank
raises `CoverageError`. Choose `on_miss="classic"` only if you accept
the cost of an exact calculation. Neither a missing file nor a failed
digest is a coverage miss. Dual routing is experimental. There is no
automatic admission of temporary pages. File size is not process memory.

## Upgrading and recovering

Keep the previous working environment and verified files. Install into
a separate environment, then check the version, CLI, legacy seed, exact
answers and any chosen map. The 0.2.0 core has no map API. If a reader
fails verification, close the handle, use classic resolution deliberately
or switch back to the previous verified installation. Restore the exact
prior data before reopening a map. Do not edit the manifest to accept
a failed file. See [migration](https://github.com/RobLe3/lulzprime/blob/v1.1.0/docs/MIGRATION.md), [installed contracts](https://github.com/RobLe3/lulzprime/blob/v1.1.0/docs/PUBLIC_API.md)
and [examples](https://github.com/RobLe3/lulzprime/blob/v1.1.0/docs/EXAMPLES.md).

## Supported workloads and limits

The release was qualified on macOS ARM64 and Linux x86-64 on CPython 3.10–3.14.
The highest measured whole-process reader peaks were 22,855,680 bytes on
the Mac and 19,853,312 bytes on Linux across 600 fresh reader trials.
These measurements include covered 1,024-item batches. They do not bound
index construction, larger batches or mathematical fallback.

Guided correction can be slower than classic resolution, including at
rank 190,527. Opening and verifying a map can cost more than a single
lookup. Neither the [timing studies](https://github.com/RobLe3/lulzprime/blob/v1.1.0/docs/navigation/performance.md) nor the simulations establish a
general speed advantage. No automatic cache is enabled.
