![lulzprime · Prime navigation for Python. The orange point marks 541, the 100th prime.](../docs/navigation/art/lulzprime.svg)

[**1.1.1 on PyPI**](https://pypi.org/project/lulzprime/1.1.1/) · [GitHub release](https://github.com/RobLe3/lulzprime/releases/tag/v1.1.1) · [Python and CLI](../docs/navigation/guide.md) · [Local indexes](../docs/navigation/indexes.md) · [OMPC](../docs/navigation/research.md) · [All docs](../docs/README.md)

# From prime gaps to exact lookup

**521, 523, 541.** Three consecutive primes. A gap of 2, then a gap of 18. Zoom out far enough and the average spacing follows a regular trend. Can a random process reproduce both kinds of behaviour?

LULZprime began as a way to explore that question in code. Roble Mumin proposed the model in [The Optimus Markov Prime Conjecture](https://doi.org/10.5281/zenodo.22083856) (OMPC). The paper also asks how far an estimate of prime density can take us towards an **exact** answer. You can run either experiment independently.

[How it works, with equations](../docs/navigation/how-it-works.md) · [Reproduce the paper](../docs/navigation/research.md) · [Compare timings](../docs/navigation/performance.md)

## Find a prime by its position

The **100th prime is 541**. There are **25 primes at or below 100**. LULZprime answers both questions offline using the Python standard library. You can also search an interval, resolve a batch or run a simulation. No map download is required.

## Try it

Use a fresh environment with CPython 3.10–3.14. These instructions target the [published package](https://pypi.org/project/lulzprime/1.1.1/). The core needs no third-party runtime packages. For map builders and scientific replay tools, [download and verify the source archive](../docs/USAGE_1_1.md#download-the-source-tools).

```sh
python -m pip install lulzprime==1.1.1
python -m lulzprime resolve 100
```

```python
import lulzprime as lp
from lulzprime.pi import pi

print(lp.resolve(100))               # 541
print(pi(100))                       # 25
print(lp.resolve_many([10, 1, 10]))  # [29, 2, 29]
print(lp.between(11, 19))            # [11, 13, 17, 19]
```

A batch keeps your order and duplicates. A range includes both endpoints.

[Release notes](../docs/RELEASE_NOTES_1_1_1.md) · [Upgrade and rollback](../docs/MIGRATION.md) · [API reference](../docs/PUBLIC_API.md) · [MIT licence](../LICENSE)

## What does the simulator predict?

The model changes the **probabilities of gaps**. It makes no claim to know the next prime. At each step it compares the simulated position with a density estimate from the Prime Number Theorem.

![The paper's density signal w(qₙ) is qₙ divided by n times the natural logarithm of qₙ.](../docs/navigation/art/ompc-signal.svg)

If the sequence is packed too tightly, larger gaps become more likely. If it spreads too far, smaller gaps become more likely. Reversing this rule gives us a way to test whether feedback helps.

For a quick example, `simulate(5, seed=42)` returns `[2, 8, 10, 12, 14]`. Four entries are composite. This is the legacy simulator. Use [the reference replay](../docs/navigation/research.md#reproduce-the-paper) for the paper's experiments.

The replay matched all five published Table 7 positions. It reproduced the direction of the Table 6 effect, although both printed means differ from the replay. A fixed upper limit on gaps prevents this version from matching prime density indefinitely.

[See how the odds change](../docs/navigation/how-it-works.md#the-model) · [Check the numbers](../docs/navigation/research.md#what-table-6-tests)

## How does it find 541?

Exact lookup starts with an analytic forecast and checks it against counts of actual primes. It never samples a gap. For rank 100, `forecast(100)` gives **513**. There are 97 primes at or below 513. The three primes that close the gap are the ones we started with, **521, 523 and 541**.

![The estimate 513 lies between the 97th prime, 509, and the 98th, 521. The 99th is 523 and the 100th is 541.](../docs/navigation/art/rank-100.svg)

The classic resolver narrows the search by counting at successive midpoints. The count jumps from 99 at 540 to 100 at 541. That jump matters because 542 has the same count as 541 and is composite.

An optional [guided search](../docs/navigation/how-it-works.md#how-does-guided-correction-differ) uses the measured rank error to suggest a next probe. It can take longer. Classic lookup remains the default.

[Verify the answer](../docs/navigation/guide.md#verify-the-answer) · [Inspect a guided correction](../docs/navigation/guide.md#inspect-a-correction)

## When is a map useful?

Compact storage came out of a later question. **If a search can start close to its answer, how many known positions do we need to keep?**

For repeated requests you can build a local index once and reuse it. Choose `offset8` for direct rank lookup, `wheel32` for membership queries or `sparse10` when file size matters. A single lookup may cost less without a map.

![From the prime 8,167 at rank 1,025, move down to 8,161 at rank 1,024 or up to 8,171 at rank 1,026.](../docs/navigation/art/waypoint.svg)

The 78,192-byte sparse file stores 9,767 verified waypoints through rank ten million. To answer a nearby request the reader starts at the closer waypoint and sieves locally in either direction. The file size excludes working memory and construction costs.

[Build a map and try it](../docs/navigation/indexes.md) · [Compare costs and limits](../docs/navigation/performance.md)

## Why LULZprime?

The original paper features an ASCII robot battle and a weighted checklist called the *Lulz Factor*. You can replay the experiments, including the ones that left questions open. The robots are still on page 5.

[Original paper](https://doi.org/10.5281/zenodo.22083856) · [Research findings](../docs/navigation/research.md) · [Development log](../docs/navigation/development.md)

## Project

Roble Mumin · [MIT licence](../LICENSE) · [Project artwork](../docs/navigation/development.md#project-identity)

[Contribute](../CONTRIBUTING.md) · [Changelog](../CHANGELOG.md) · [Report an issue](https://github.com/RobLe3/lulzprime/issues) · [Security policy](../SECURITY.md)

If `lulzprime` saves you money, please consider donating **1% of the savings** to people experiencing homelessness or a local support organisation. This is voluntary and separate from the MIT licence.
