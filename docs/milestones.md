# Verified development milestones

## Baseline · 0.2.0 · d211df4

27 December 2026: 258 source tests passed locally on CPython 3.12.8. The archive's 119 manifest entries matched. The supplied offset8 data matched a separate sieve through rank 8,000,000. These checks do not qualify a production index or certify a release.

## A1–A3 · 0.2.1.dev0 · local patch against d211df4

27 December 2026. Patch commit: `1fb37bd` on `fix/0.2.1-runtime-dispatch`. Not tagged or released.

- Three new route cases failed before the fix: disabling Meissel, raising its threshold, and lowering it across the small-sieve boundary. The focused set passed after repair (11/11). The public signatures of all 11 exports, a seeded sequence and an ordered duplicate batch matched the baseline.
- macOS arm64: CPython 3.10.22, 3.11.15, 3.12.8 and 3.13.13 each passed **280/280** tests in each of three modes: clean source, installed wheel and installation from the source distribution. All eight installed environments matched the 16 source modules. CLI smoke tests ran outside the checkout. The wheel audit rejected both simulated duplicate filenames and an extra binary.
- A separate two-worker check on all four macOS wheel environments returned π(250,000) = 22,044 with sequential fallback set to fail. Ordinary lookup did not load the process pool.
- Source coverage: 84.20% (698/829 statements) on 3.12.8. Black and Ruff passed on source, tests and both new helpers. Mypy passed on source and the helpers. README and Part 6 Python examples ran locally.
- Supplemental offline Linux **arm64** wheel checks: 280/280 on CPython 3.12.13 and 3.14.6. This is not the native Linux x86-64 target. The CI definition was checked locally, not executed on GitHub.
- Local candidate SHA-256: wheel `d1bc02ffab10c9d37ce51b39e8cf88b45e3316febe53f17b9c9caa8051ed4d76`; source archive `c752914d04dba8d05d556dc0192a7efbbbeea15af43842ca1e6c41b285cc1e6d`. These identify test artifacts, not release digests.

## B0 · preliminary reader measurements

The [memory comparison](../benchmarks/results/offset8_feasibility.md) checked three ways to access the fixture. The bounded reader fit the observed budgets at the cost of slower batches. Native Linux x86-64 and final public API measurements remain open.

A [separate holdout](../benchmarks/results/offset8_feasibility.md#holdout) found that selective caching helped clustered and duplicate-heavy batches, not uniformly distributed requests. No cache was added to the library.
