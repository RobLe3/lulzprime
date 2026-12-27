# LULZprime development manual

Applies to core 0.5.0.dev1 and the LPXI 1 development data packages. This
is the working guide for the Python path to 1.0, not a support declaration.
Use the [installed examples](EXAMPLES.md) to start. The earlier numbered
manuals describe historical releases. Do not treat their performance
estimates or planned features as current guarantees.

## 0. What an answer means

A rank is one-based. The tenth prime is 29, whereas the count up to 10
is 4. A forecast is an estimate. A simulated sequence is a separate
experiment and can include composites. Neither replaces an exact answer.

## 1. Architecture

Install the dependency-free Python core for classic operations. No
network access, package discovery for index data or automatic table
creation is needed for those calls. Opening an index is explicit.
Each handle verifies one file and owns a read-only descriptor. The
[profile contract](INDEX.md) specifies formats, validation and bounds.
No native companion, parallel batch dispatcher, combined index or
100-million-rank profile is supported by this development build.

## 2. Interfaces

The [classic contracts](0.2.0/part_2.md) describe serial batch behavior
and seeded simulation. The [public API](../README.md#public-api) also
lists the two JSON export functions. The
[index API](INDEX.md#public-contract) adds PrimeIndex, CoverageError and
IndexDataError. Use integers for ranks. The existing validator accepts
True as 1 and rejects False as below 1. An unknown value outside wheel32
coverage is not a negative membership result.

## 3. Workflows

- Use classic calls without data. To change the counting backend see
  [runtime configuration](../README.md#counting-configuration). Restore
  process-wide settings when finished.
- Reuse offset8 for nearby ranks. Use wheel32 when bounded membership
  matters. Use sparse10 to cover ranks through 10,000,000 with a small
  file. Scattered sparse requests can involve many independent sieves.
- Use strict coverage unless the latency of classic fallback is acceptable.
  Uncovered ranks are different from failed validation or a damaged file.
  A failed open never falls back. Preserve the previous working environment.

## 4. Verification

For a single result, check both primality and rank. Checking primality
alone cannot distinguish the tenth prime from the eleventh.
`diagnostics.verify_range` checks primality and strict ordering, not
that every prime in a specified interval appears. Compare to an independent
reference to test completeness. See [qualification](QUALIFICATION.md)
for exhaustive checks and the exact boundary of the memory measurement.

## 5. Simulation

Use `simulate` for statistical experiments, not navigation. Seeded calls
use Python's shared random state. Run them in isolation for reproducible
comparisons; do not interleave unrelated draws. Generator mode streams
values, but CLI JSON export materializes them. A seed can reproduce
a sequence without that sequence having the expected density.

The existing diagnostic checks whether the absolute difference between
π(last simulated value) / step count and 1 is below 0.15. On M3 Max,
the 0.2.0 wheel on Python 3.12.8 and the 0.5.0.dev1 wheel on each tested
Python 3.10–3.14 returned these same ratios. Each row describes prefixes
of one 10,000-step sequence with default settings, not independent samples.

| Seed | 200 steps | 2,000 steps | 10,000 steps |
|---:|---:|---:|---:|
| 42 | 1.050 | 0.7775 | 0.6453 |
| 1337 | 1.015 | 0.7520 | 0.6454 |
| 2026 | 1.025 | 0.7630 | 0.6380 |

All three short runs met the threshold. **None of the six longer
checkpoints did.** This limits claims about convergence. It does not
affect the separate exact lookup path. The default sequence and test
threshold have not been changed.

**Why longer runs cannot converge to the target.** Both legacy paths
sample only even gaps from 2 through 200. Starting at 2 therefore gives
`q_n ≤ 2 + 200(n − 1)` for every seed. Consequently
`0 ≤ π(q_n)/n ≤ 200 × π(200n)/(200n)`. The upper bound tends to zero
because primes have zero asymptotic density. This rules out convergence
to one for this fixed model. It does not predict which finite checkpoint
will fail. The feedback signal uses q/log(q), not the exact count used by
the diagnostic. Retuning feedback alone cannot remove the gap ceiling.

Seed 42 starts with 2, 8, 10 in the default configuration, not the
first three primes. Keep any future change to the random stream or the
gap model separate from the legacy sequence and from exact navigation.

As a separate sensitivity check on 3.12.8, alternate the order of
`beta_decay=0.99` and `beta_decay=1.0` for seeds 42, 1337, 2026, 17,
89 and 1234. For each combination generate 10,000 steps and compare the
list to the seeded generator. All twelve pairs matched. At 10,000 steps,
0/6 met the density threshold with either setting (ranges 0.6380–0.6481
and 0.7527–0.7635 respectively). Keeping feedback constant was insufficient
in this sample. Changing the default would also change seeded output.

## 6. Performance and estimates

Read [forecasting limits](0.2.0/part_6.md) separately from the
[measured costs](../benchmarks/results/index_cost.md). Verification,
opening and the first call cost time even when warm lookups are fast.
For workload comparisons use [matched studies](../benchmarks/README.md).
The 25,000,000-byte reader budget excludes offline building, fallback,
multiple workers and the 16,384-request stress workload.

## 7. Diagnostics

Run `python -I /checkout/tools/diagnostic_sample.py` with an installed
wheel. It tests a correct rank and interval, rejects incorrect ranks,
composites, duplicates and reversed order, compares list and generator,
then reports the density windows. The normal command checks diagnostic
behavior, not convergence. Add `--require-all` to fail on any missed
window. That stricter check currently fails. Keep this finding visible
during release review.

## 8. Packaging and extensions

Use [paired clean builds](ARTIFACTS.md) and [migration](MIGRATION.md).
A data wheel is a separate installation. The v1 reader trusts only the
pinned LPXI bytes; a version number alone does not establish compatibility.
Never put the private research archive, timing dumps or generated tables
into the repository. Benchmark controls are not runtime dependencies.

## 9. Release review

The [historical goals](0.1.2/part_9.md) map to these current checks:

| Goal | Evidence and limitation |
|---|---|
| G1 Correct resolution | Independent sieve parity for 8M, 8M and 10M answers. Recheck candidate artifacts. |
| G2 Hardware efficiency | Per-platform reader peaks and workload timings. No claim for all hardware. |
| G3 Reproducibility | Seeded sequence comparison, paired builds and verified table identities. Compressed sdist bytes can differ. |
| G4 Stable semantics at scale | Same order, duplicates and validation; explicit profile bounds and stress tests. |
| G5 Scope | Navigation and simulation only. No security or factorization service. |
| G6 Maintainability | Separate core, optional data, testable builders and reversible installations. |
| G7 OMPC alignment | Simulation stays separate. The longer density diagnostic remains open. |

See the [issues](issues.md), [backlog](todo.md) and [release checklist](../tools/release_checklist.md).
Do not approve the candidate on the basis of examples or unit tests alone.
