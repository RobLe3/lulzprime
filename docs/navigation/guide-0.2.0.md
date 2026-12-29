[Overview](../../.github/README.md) · [Indexes](indexes.md) · [Research](research.md) · [Development log](development.md)

# Python and command line · historical 0.2.0 guide

For the current release, follow the [1.1.0 quickstart](../../README.md#python-api-quickstart) or [install from PyPI](https://pypi.org/project/lulzprime/1.1.0/).

The historical examples below use [0.2.0](https://pypi.org/project/lulzprime/0.2.0/). Use Python 3.10 or later. For a reproducible installation, start with an empty environment.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install lulzprime==0.2.0
python -m pip show lulzprime
```

Check the version in the output before starting. The separate [1.1.0 package guide](../../README.md) documents the published 1.1.0 wheel and optional source tools.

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
| `PrimeIndex` is missing | The 0.2.0 wheel has no optional index reader. See the [1.1.0 index guide](indexes.md). |
| A changed counting setting has no effect | Version 0.2.0 reads those settings at import. Version 1.1.0 reads them at dispatch. |

## Counting methods

In 0.2.0, the default counter uses a small sieve below 100,000, a segmented sieve from 100,000 through 249,999, and the Meissel counter from 250,000. These thresholds apply to the **number being counted up to**. They do not refer to a rank passed to `resolve`. The count at 250,000 is 22,044.

## Simulate and export

```bash
python -m lulzprime simulate 5 --seed 42
python -m lulzprime simulate 5 --seed 42 --generator
python -m lulzprime simulate 5 --seed 42 --json sample.json
```

The first two commands print the same five values on separate lines. The last writes a JSON file in the working directory. Choose a new filename to preserve earlier results. Streaming avoids collecting the entire sequence unless you export it to JSON.

The 0.2.0 sample starts with `2, 8, 10, 12, 14`. Four of those values are composite. See [the experiment notes](research.md) for the distinction between this simulator and the paper's reference experiment.

[Source at v0.2.0](https://github.com/RobLe3/lulzprime/tree/v0.2.0/src/lulzprime) · [Versioned manual](https://github.com/RobLe3/lulzprime/tree/v0.2.0/docs/0.2.0)
