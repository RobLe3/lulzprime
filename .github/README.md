![lulzprime · Prime navigation for Python. The orange point marks 541, the 100th prime.](../docs/navigation/art/lulzprime.svg)

[**1.1.0 on PyPI**](https://pypi.org/project/lulzprime/1.1.0/) · [GitHub release](https://github.com/RobLe3/lulzprime/releases/tag/v1.1.0) · [Python and CLI](../docs/navigation/guide.md) · [Local indexes](../docs/navigation/indexes.md) · [OMPC](../docs/navigation/research.md) · [All docs](../docs/README.md)

# Find a prime by its position

The **100th prime is 541**. There are **25 primes at or below 100**. With `lulzprime` you can ask either question, search an interval or look up a batch of positions. These operations work offline with the Python standard library. No map download is required.

## Try it

Use a fresh environment with CPython 3.10–3.14. These instructions target the [published package](https://pypi.org/project/lulzprime/1.1.0/). The core needs no third-party runtime packages. For map builders and scientific replay tools, [download and verify the source archive](../docs/USAGE_1_1.md#download-the-source-tools).

```sh
python -m pip install lulzprime==1.1.0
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

[Release notes](../docs/RELEASE_NOTES_1_1_0.md) · [Upgrading from 0.2.0](../docs/MIGRATION.md) · [API reference](../docs/PUBLIC_API.md) · [MIT licence](../LICENSE)

## How does it find 541?

`forecast(100)` gives **513**. Only 97 primes lie at or below 513, so the search has to move up. The next three primes are 521, 523 and 541.

![The estimate 513 lies between the 97th prime, 509, and the 98th, 521. The 99th is 523 and the 100th is 541.](../docs/navigation/art/rank-100.svg)

The count is 99 at 540 and 100 at 541. That jump confirms the answer. A count of 100 alone would not be enough: 542 has the same count and is composite.

[Verify the answer](../docs/navigation/guide.md#verify-the-answer) · [Inspect a guided correction](../docs/navigation/guide.md#inspect-a-correction)

## When is a map useful?

If you make many requests, you can build a local index once and reuse it. Choose `offset8` for direct rank lookup, `wheel32` for membership queries or `sparse10` when file size matters. A single lookup may cost less without a map.

![From the prime 8,167 at rank 1,025, move down to 8,161 at rank 1,024 or up to 8,171 at rank 1,026.](../docs/navigation/art/waypoint.svg)

The 78,192-byte sparse file stores 9,767 verified waypoints through rank ten million. To answer a nearby request the reader starts at the closer waypoint and counts in either direction.

[Build a map and try it](../docs/navigation/indexes.md) · [Compare costs and limits](../docs/navigation/performance.md)

## What does the simulator predict?

It samples gaps to study their statistical behaviour. For example, `simulate(5, seed=42)` returns `[2, 8, 10, 12, 14]`. Four values are composite. Use `resolve` for a prime, `forecast` for an estimate and `reference.replay` for the published OMPC experiment.

The replay matches all five Table 7 positions. It reproduces the direction of feedback in Table 6, but not the two printed means. Finite agreement does not establish convergence.

[Reproduce the experiment](../docs/navigation/research.md) · [Original paper by Roble Mumin](https://doi.org/10.5281/zenodo.22083856) · [Development log](../docs/navigation/development.md)

## Project

Roble Mumin · [MIT licence](../LICENSE) · [Project artwork](../docs/navigation/development.md#project-identity)

[Contribute](../CONTRIBUTING.md) · [Changelog](../CHANGELOG.md) · [Report an issue](https://github.com/RobLe3/lulzprime/issues) · [Security policy](../SECURITY.md)

If `lulzprime` saves you money, please consider donating **1% of the savings** to people experiencing homelessness or a local support organisation. This is voluntary and separate from the MIT licence.
