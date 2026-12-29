[Overview](../../.github/README.md) · [Indexes](indexes.md) · [Research](research.md) · [Development log](development.md)

# Python and command line

These examples use [lulzprime 1.1.0](https://pypi.org/project/lulzprime/1.1.0/). [Install in a fresh environment](../USAGE_1_1.md), or see the [historical 0.2.0 walkthrough](guide-0.2.0.md).

```sh
python -m pip install lulzprime==1.1.0
python -I -m lulzprime resolve 100
python -I -m lulzprime pi 100
```

The first query prints `541`, the second `25`. The CLI counts from a bound of at least 2. In Python, `pi(0)` and `pi(1)` both return zero.

## Verify the answer

A rank starts at 1. A count includes its upper bound. You can use those definitions to check a result in your own program.

```python
import lulzprime as lp
from lulzprime.pi import pi

rank = 100
estimate = lp.forecast(rank)
answer = lp.resolve(rank)

assert estimate == 513
assert pi(estimate) == 97
assert answer == 541
assert lp.is_prime(answer)
assert pi(answer - 1) == rank - 1
assert pi(answer) == rank
```

![The estimate falls at 513. Exact counting confirms rank 100 at 541.](art/rank-100.svg)

The two count checks above are useful for understanding the result. Calling the same library again does not supply an independent reference. For independent tests over a small range, compare against a separately implemented sieve.

## Inspect a correction

The default resolver remains classic. The optional guided search chooses a correction using the signed rank error and estimated local spacing. Inspect a trace without installing any data files:

```python
from lulzprime.navigation import explain, resolve_steered

t = explain(10_000)
assert (t.estimate, t.estimate_count, t.missing) == (104307, 9960, 40)
assert (t.direction, t.displacement) == ("forward", 422)
assert (t.prime, t.prime_count) == (104729, 10000)
assert t.prime == resolve_steered(10_000)
for probe in t.probes:
    print(probe.lower, probe.point, probe.upper, probe.count, probe.steered)
```

The estimate was **40 primes** short, while the verified answer was **422 integers** away. The last field records whether the probe used steering. With `explain(10_000, steer=False)`, the correction loop uses midpoint steps. This experiment can be slower than classic resolution. [See the measured limits](performance.md).

## Batches and ranges

```python
import lulzprime as lp

assert lp.resolve_many([100, 1, 10, 1]) == [541, 2, 29, 2]
assert lp.between_many([(10, 15), (16, 20)]) == [[11, 13], [17, 19]]
assert lp.between(11, 11) == [11]
assert lp.between(14, 16) == []
```

The result of `between` is a list. For large intervals, request smaller non-overlapping ranges if you want to limit the size of each list.

## Strictly before or after

Both neighbour functions are inclusive. Move the input one integer first when you need a different prime.

```python
import lulzprime as lp

p = 11
assert lp.prev_prime(p) == lp.next_prime(p) == p
assert lp.prev_prime(p - 1) == 7
assert lp.next_prime(p + 1) == 13
```

There is no prime below 2. Use nonnegative integers below 2 to the power of 64 for the documented deterministic primality range.

## Common mistakes

| Symptom | What to check |
|---|---|
| `resolve(0)` raises `ValueError` | The first valid position is 1. |
| A decimal rank raises `TypeError` | Pass an integer, for example `10`. |
| A reversed range raises `ValueError` | Place the lower bound first. |
| Calling `lp.pi(100)` fails | Import the function with `from lulzprime.pi import pi`. |
| `PrimeIndex` is missing | The 0.2.0 wheel has no optional index reader. Install 1.1.0 and see the [index guide](indexes.md). |
| A changed counting setting has no effect | Version 0.2.0 reads those settings at import. Version 1.1.0 reads them at dispatch. |

## Counting methods

In 1.1.0, the default counter uses a small sieve below 100,000, a segmented sieve from 100,000 through 249,999, and the Meissel counter from 250,000. These thresholds apply to the **number being counted up to**. They do not refer to a rank passed to `resolve`. The count at 250,000 is 22,044.

Changing a configuration value affects the next count in 1.1.0. With Meissel enabled and a threshold of 250,000, `pi(250_000)` uses Meissel. Turning it off or raising the threshold above that bound selects the segmented sieve. All three paths return 22,044.

```python
import lulzprime.config as config
from lulzprime.pi import pi

old = config.ENABLE_LEHMER_PI, config.LEHMER_PI_THRESHOLD
try:
    for enabled, threshold in [(True, 250000), (False, 250000), (True, 500000)]:
        config.ENABLE_LEHMER_PI = enabled
        config.LEHMER_PI_THRESHOLD = threshold
        assert pi(250000) == 22044
finally:
    config.ENABLE_LEHMER_PI, config.LEHMER_PI_THRESHOLD = old
```

The settings are process-wide. The small-input rule still applies below 100,000. Coordinate changes with other callers.

## Simulate and export

```bash
python -m lulzprime simulate 5 --seed 42
python -m lulzprime simulate 5 --seed 42 --generator
python -m lulzprime simulate 5 --seed 42 --json sample.json
```

The first two commands print the same five values on separate lines. The last writes a JSON file in the working directory. Choose a new filename to preserve earlier results. Streaming avoids collecting the entire sequence unless you export it to JSON.

The legacy sample starts with `2, 8, 10, 12, 14`. Four of those values are composite. See [the experiment notes](research.md) for the distinction between this simulator and the paper's reference experiment.

[API and exceptions](../PUBLIC_API.md) · [Local indexes](indexes.md) · [Migration](../MIGRATION.md)
