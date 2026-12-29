[Overview](../../.github/README.md) · [Python and CLI](guide.md) · [Indexes](indexes.md) · [Research](research.md)

# Development log

**1.1.1** · [Documentation patch](../RELEASE_NOTES_1_1_1.md)

The package page now starts with the gaps between 521, 523 and 541. The [illustrated guide](how-it-works.md) shows how a simulated gap differs from a forecast and how the resolver verifies a prime’s rank. The algorithms and map formats are unchanged.

**29 December 2026** · [PyPI release 1.1.0](https://pypi.org/project/lulzprime/1.1.0/) · [Release notes](../RELEASE_NOTES_1_1_0.md)

The wheel and source archive match the approved hashes. Install with `python -m pip install lulzprime==1.1.0`. The source archive includes the local map builder and finite OMPC verification tools.

This log tracks the work between public releases. See the [package changelog](../../CHANGELOG.md) for individual changes.

## From 0.2.0 to 1.1.0

- **Counting.** The next count respects changes to the enabled flag and threshold. The 0.2.0 release read those values at import. [Try the switch](guide.md#counting-methods).
- **Verified maps.** Three [index profiles](indexes.md) support direct lookup, bitmap membership and bidirectional waypoint searches. The core still works without data files.
- **Inspectable corrections.** A trace shows how far a forecast missed the requested rank and how the search corrected it. Classic lookup remains the default. Guided search and two-map routing are opt-in experiments. [Measurements and regressions](performance.md).
- **Scientific replay.** The original finite experiment has a separate entry point. The strict 15% diagnostic now rejects both boundaries using integer counts before rounding. The [Table 6 discrepancy](research.md#what-table-6-tests) remains open.

The [historical development snapshot](https://github.com/RobLe3/lulzprime/tree/b1ff3243c6c12c93778b170eca5da9481288f1e0) predates the release. Use the [published source](https://pypi.org/project/lulzprime/1.1.0/#files) to reproduce 1.1.0. Automatic caching is off. Research into adaptive gap distributions and wider maps is outside this version.

For earlier experiments, see the [waypoint research notes](https://github.com/RobLe3/lulzprime/blob/916d26200ef755ad51aaa130ee28375713f2ff16/docs/GOAL_1_1.md), [timing controls](https://github.com/RobLe3/lulzprime/blob/b1ff3243c6c12c93778b170eca5da9481288f1e0/benchmarks/results/public_controls.md) and [index construction costs](https://github.com/RobLe3/lulzprime/blob/b1ff3243c6c12c93778b170eca5da9481288f1e0/benchmarks/results/index_cost.md). The measurements there describe development versions, not 1.1.0.

## 21 December 2025 · 0.2.0 published

The [0.2.0 release](https://github.com/RobLe3/lulzprime/releases/tag/v0.2.0) enabled the Meissel counter by default for large counting bounds. The package supports classic rank lookup, batches, inclusive ranges, neighbour queries, estimates, seeded simulation and a command line. It needs no optional map files.

## Project identity

![The lulzprime mark: a mint lowercase p surrounding an orange compass star.](art/mark.svg)

The orange compass star sits inside a lowercase **p**. In the full banner, 541 marks the 100th prime on a spiral.

| Artwork | Vector | PNG |
|---|---|---|
| Square mark | [SVG](art/mark.svg) | [512 × 512 icon](art/icon.png) |
| Wordmark | [SVG](art/wordmark.svg) | — |
| Prime spiral banner | [SVG](art/lulzprime.svg) | [1200 × 366 banner](art/banner.png) |
| Social preview | [SVG](art/social.svg) | [1280 × 640 card](art/social.png) |

![Social preview: lulzprime wordmark and the 100th prime, 541, on the spiral.](art/social.png)

The lettering uses outlines from Space Grotesk, Inter and DM Mono. The artwork contains no font binaries.
