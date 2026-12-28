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

## A3 · 0.2.1.dev0 · qualified patch

[27faefa, run 52170925544](https://github.com/RobLe3/lulzprime/actions/runs/52170925544)
finished 20/20 after retrying two unassigned macOS source jobs. Checked each
job log: CPython 3.10–3.14 on Linux x86-64 and macOS arm64 each passed 280/280
in source, wheel and sdist installs. Each installed environment verified all
16 modules. No tag or publication.

## B0 · 0.3.0 reader choice

[ef97124, corrected Linux replay](../benchmarks/results/offset8_feasibility.md#linux-replay-and-measurement-control--b0):
5/5 jobs, zero incorrect batches. Adopt positional reads for the development
handle. Neither eager loading nor mapping passed the shared memory gate.

## B1–B4 · 0.3.0.dev0 · local implementation

27 December 2026, macOS arm64, CPython 3.12.8. See [ADR 0006](adr/0006-optional-index.md)
and [the format and digest](INDEX.md). Two runs of
`PYTHONPATH=src python -m tools.build_index DIR` in different empty directories
produced identical tables and JSON (recursive diff). Each verified all
8,000,000 ranks against a full odd-only sieve, including both sides of every
block boundary. First signed base −427, largest correction 226. The handle
and CLI returned 2, 131, 137, 15,485,863 and 141,650,939 at ranks 1, 32, 33,
1,000,000 and 8,000,000.

`pytest -q tests/test_index*.py`: 19/19 passed. Validated tiny positive and
negative vectors, forged CRC, invalid lengths and headers, writer interruption,
read-only data, file changes, concurrent reads and close, direct dispatch and
the specified distinct-miss example. Await final installed reader measurements
and package qualification before accepting B3 and dependent items.

## B3–B5 · installed reader and optional data · local

M3 Max, 27 December 2026. Clean 0.3.0.dev0 source, wheel and sdist installs
each passed **302/302** on 3.12.8; source coverage 86.85%. Both installed
environments matched all 18 modules. Black, Ruff and mypy passed. Builds of
the data-only wheel from both independent outputs were byte-identical:
6,276,628 bytes, SHA-256 `ce13bb362c24accee4db59a262c8a0a1a6a2ab1356dad998b323514abb2882f0`.
Verified offline install, missing data rejection, CLI results and classic
resolution after removal in all four environments. Also ran the CI script
`bash tools/qualify_index.sh ABSOLUTE_VENV_PYTHON NEW_DIRECTORY` on 3.12.8.

[Installed reader probe](../benchmarks/installed_index.py): each cell is the
maximum whole-process RSS in bytes over six new installed-wheel interpreters.
All 6/6 in every cell passed. Each process checked five 1,024-rank batches
against an independent sieve (ordered, shuffled, uniform, duplicates, edges).
The test alternated installed and file access, rotating the batch order.

| CPython | Installed data | Explicit file |
|---|---:|---:|
| 3.10.22 | 17,809,408 | 17,760,256 |
| 3.11.15 | 20,316,160 | 20,267,008 |
| 3.12.8 | 18,644,992 | 18,907,136 |
| 3.13.13 | 21,069,824 | 21,004,288 |

The reader groups tightly clustered requests into two bounded reads; it
deduplicates dispersed requests within one batch. Simulator imports stay
off the navigation path. See the [earlier controls](../benchmarks/results/offset8_feasibility.md).
These are memory checks, not a performance comparison. Cross-platform
verification and the paired studies remain open. This branch builds on the
patch at 27faefa and the reader study at ef97124, neither merged nor tagged.

## B5 · matched rank trials

[Local paired study](../benchmarks/results/rank_study.md) on installed
77f003c, plus the 131,072-row original regression corpus. Faster for
clusters and duplicates, slower for uniform requests against the eager
gap control. These observations are not a cross-platform guarantee.

## B3–B4 · measured installed handle and routing

[CI at 77f003c](https://github.com/RobLe3/lulzprime/actions/runs/52174048939)
confirmed the installed reader on native Linux x86-64. CPython 3.10–3.14
each passed 302/302 from wheel and sdist and 6/6 in both installed and
file probes. Maximum installed peaks in order: 15,773,696; 16,916,480;
17,850,368; 16,912,384; 18,673,664 bytes. Corresponding file peaks:
15,568,896; 16,924,672; 17,715,200; 16,879,616; 18,468,864 bytes.
Together with the M3 Max results and dispatch tests, this verifies the
reader implementation and B4 routing. Final platform qualification is B5,
not implied by those two checks. [Paired Linux measurements](../benchmarks/results/rank_study.md#native-linux-x86-64)
confirm the workload limitation.

## C1–C2 · 0.4.0.dev0 · prepared independently pending B5

27 December 2026. Stacked on 3e28181. macOS arm64 M3 Max, CPython 3.12.8:
307/307 in source, wheel and sdist, 87.38% source coverage. Ran lint, typing
and formatting checks. Two separate builds using the [bitmap instructions](INDEX.md)
yielded identical files and manifests. Each compared all set bits and all
250,000 jumps with a separate odd sieve, including absence of extra or
missing bits. Wheel: 4,279,352 bytes, SHA-256
`3ed1ff10a670f260f0488365ef6c6eb61058790ada6bc160e90cea7a3eae0da5`.

`tools/verify_ranks.py PROFILE FILE` checked 8,000,000 public batch answers per
profile against a full sieve. The installed CI script repeated wheel32 in
a separate environment after removing offset8. Six fresh processes per
access mode (installed data or file) all passed, worst peak 18,874,368 bytes
on each. The revision 2 corpus produced the same 113,743 exact hits and
17,329 strict rejections as offset8. Tests exercised integer limits,
residues, empty bytes, final groups, damaged directory and membership bits,
CLI output and independent removal. [C2 pilot](../benchmarks/results/bitmap_study.md)
is limited to 1,024 requests; wider qualification remains open.

## D1 · 0.5.0.dev0 · prepared independently pending C2

27 December 2026. Stacked on c4f3a87. M3 Max, CPython 3.12.8:
314/314 source, wheel and sdist; 88.09% source coverage. All 19 modules
matched the installed package. Ruff, Black and mypy passed. Two independent
builder runs matched the [published-in-source digest](INDEX.md) derived from
a full odd sieve. Verified all 9,767 anchors and 9,766 intervening counts.
The data-only wheel was 52,244 bytes with SHA-256
`0154d408c6554af26c42f140e91f17460c38420c5706a70fb0ff1bcda1917999`.

The installed CI script built and removed each profile separately, checked
CLI results and ran full public parity with a separate numeric sieve:
8,000,000 bitmap ranks and 10,000,000 sparse ranks. Tests included stride 1,
one rank, exact and partial final intervals, mixed misses, lower midpoint
ties, directional reads, one-integer segments and shared visits. No additional
dependency was needed.

Reran the [installed probe](../benchmarks/installed_index.py) for all three
profiles, two access modes, six fresh interpreters each, no mismatches.
Sparse10 worst peaks in bytes:

| CPython | Installed data | File |
|---|---:|---:|
| 3.10.22 | 18,284,544 | 18,055,168 |
| 3.11.15 | 20,824,064 | 20,725,760 |
| 3.12.8 | 19,333,120 | 19,365,888 |
| 3.13.13 | 21,512,192 | 21,512,192 |

All 144 fresh workers across these local configurations met the 25 MB gate.
The [public control pilot](../benchmarks/results/public_controls.md) compared
with primecount 9.1 and primesieve 12.18. Neither is linked into the core.
The sparse path was significantly slower on dispersed inputs. Wider timing
tests and hosted qualification remain open.

## F1 preparation · migration test against e1d8afe, not a 1.0 candidate

27 December 2026, macOS arm64 M3 Max, CPython 3.12.8. Ran the [upgrade and
rollback rehearsal](MIGRATION.md) with locally rebuilt 0.2.0 (d211df4),
0.3.0.dev0 (77f003c), 0.4.0.dev0 (c4f3a87) and 0.5.0.dev0 (e1d8afe).
Two runs passed, including one using the complete shell harness with the
data wheel produced by each profile's introducing revision.

Eleven signatures, representative classic answers and a seeded simulation
agreed. Installed older data remained readable after upgrade. Nine staging
failures (partial, incompatible and damaged bytes for each profile) raised
instead of falling back. All 26,000,000 public batch answers matched a full
reference after returning to retained files. Downgrade, re-upgrade and
independent data removal passed with unchanged input wheel hashes. The
same checks must run on any eventual 1.0 candidate. No tag or publication.

## Hosted qualification update · 0.5.0.dev0 and F1 preparation

All ten [Linux source and artifact jobs](https://github.com/RobLe3/lulzprime/actions/runs/52176159221)
at e1d8afe passed. Audited the five artifact job logs for two installed
314-test passes each and six independent memory conditions per interpreter.
Each condition passed 6/6. The [ledger](QUALIFICATION.md) records the
individual peaks and the M3 Max results. No macOS CI conclusion is inferred.

The [Linux x86-64 recovery job](https://github.com/RobLe3/lulzprime/actions/runs/52176606911)
at e70ea87 also passed on CPython 3.12. Its logs confirm all three
exhaustive replays, restoration of the retained data, downgrade and
re-upgrade. The [public control repeat](../benchmarks/results/public_controls.md#linux-repeat)
confirms a workload-dependent advantage, not a general one.

## C2 · expanded local comparison

The [five-size installed study](../benchmarks/results/bitmap_study.md#expanded-installed-study--050dev0)
checked 84,480 records across 150 processes on M3 Max, CPython 3.12.8
at e1d8afe. Random integer membership remained slower than is_prime,
while prime-only requests favoured the bitmap. Keep wheel8 experimental.
Hosted repetitions and prior milestone gates are still outstanding.

## F1 preparation · 0.5.0.dev1 lifecycle repair

27 December 2026 on M3 Max, based on e34d746. Two new isolated regressions
failed on the previous reader: a missing legacy module attribute after
import and an eight-second timeout opening a POSIX FIFO with no writer.
After repair both tests passed. The visible module names of the 0.2.0
wheel are a subset of the new wheel's. Exact navigation still avoids
loading OMPC. Regular-file opens continue to verify the pinned digest.

The local five-interpreter matrix passed **316/316** tests in each of
15 fresh combinations: CPython 3.10.22, 3.11.15, 3.12.8, 3.13.13 and
3.14.4, each from clean source, installed wheel and sdist. Both installed
modes used isolated imports outside the checkout and matched 19 modules.
Coverage 87.75% on 3.12.8. Black, Ruff and mypy passed. The [memory
ledger](QUALIFICATION.md) records 180/180 workers below 25,000,000 bytes.
The 3.12.8 recovery rehearsal against the revised wheel also passed all
three parity checks, invalid data cases, downgrade and re-upgrade.
Hosted results remain a separate check.

## Supplemental verification · B5 and D1

27 December 2026 on M3 Max. Repeated the 0.3.0.dev0 code and tests
in independent temporary environments on CPython 3.10.22, 3.11.15,
3.12.8, 3.13.13 and 3.14.4. All 15 combinations of clean source,
wheel and sdist passed 302/302. The original hosted run at 77f003c
lost four macOS jobs to capacity; only those four were retried, on
the same revision. Local passes do not erase pending hosted results.

Replayed the original revision 2 corpus on the installed 0.5.0.dev1
wheel at 241e537 with `benchmarks/replay_requests.py ARCHIVE FILE sparse10`.
All 131,072 scalar requests matched the supplied answers. This includes
17,329 requests beyond the smaller profiles' rank limit.

[Expanded sparse trial](../benchmarks/results/public_controls.md#expanded-sparse-protocol):
29,952 checked timing rows for the first three sizes on the installed
0.5.0.dev1 reader. Linux CI at 241e537 passed 10/10 source and artifact
jobs. The five artifact logs confirmed both installation modes and all
180 memory checks on that architecture. See the [per-interpreter
ledger](QUALIFICATION.md) for the corresponding 180 local macOS checks.

## B5, C2 and D1 · 0.5.0.dev1 cost breakdown

On 27 December 2026 all three newly generated data files matched the
previous builds byte for byte. All 18 processes passed the first-hit and
warm-batch checks on the installed M3 Max wheel. See the [timings and
offline memory](../benchmarks/results/index_cost.md). The [Linux bitmap
study](../benchmarks/results/bitmap_study.md) at e34d746 passed all five
sizes. Local sparse testing now covers four sizes, 39,936 checked rows.
Neither result closes the pending hosted macOS runs.

## F1 preparation · paired builds, core 0.5.0.dev1 and data 1.0.0.dev1

On 27 December 2026 a new packaging test failed against the earlier data
wheel: no project notice was present. The revised wheel passed, including
reproducibility and refusal to overwrite a different existing file. All
three LPXI digests are unchanged. The core sdist includes verify_ranks.py.

Two exports of the staged tree on macOS arm64 (CPython 3.12.8) matched
on all ten deterministic outputs and the source archive member digest.
The compressed sdist digests differed. The [report procedure](ARTIFACTS.md)
retains both. Six separate mutations of disposable copies were rejected:
wrong manifest, changed notice, wrong RECORD, extra module, truncated
table and unrecognized wheel. The unchanged set passed before and after.

Local M3 Max: **317/317** in each of 15 combinations (source, wheel and
sdist across 3.10.22, 3.11.15, 3.12.8, 3.13.13 and 3.14.4). All ten
installed runs matched 19 source modules. On each wheel installation
the three new data wheels coexisted and returned both endpoints. No
simultaneous-handle memory claim. Black, Ruff and mypy passed. The
[Linux cost breakdown](../benchmarks/results/index_cost.md) at 34c10f5
passed all 18 reader processes with the previous data packaging.

## F1 preparation · installation walkthrough and diagnostic checks

The [paired Linux builds](https://github.com/RobLe3/lulzprime/actions/runs/52180533977)
at e3dc666 passed 317/317 tests with CPython 3.12.16. All ten deterministic
file digests and the sdist member digest matched the macOS 3.12.8 report
at that commit. These digests are revision-specific, not frozen release IDs.

27 December 2026 on M3 Max: the [walkthrough](EXAMPLES.md) passed 15/15
doctest examples on each of the five installed 0.5.0.dev1 interpreters
from the previous entry. The [diagnostic sample](../tools/diagnostic_sample.py)
verified two valid and five invalid exact controls per interpreter.
The three 10,000-step seeded sequences matched the 0.2.0 CPython 3.12.8
wheel at d211df4, including generator output. The [longer density
checks](DEVELOPMENT_MANUAL.md#5-simulation) failed identically on both
versions. The explicit --require-all check returned nonzero as expected.

[Linux x86-64 at 6dd9258](https://github.com/RobLe3/lulzprime/actions/runs/52181361759)
passed both clean builds, 317 tests, all 15 installed examples and the
exact controls on CPython 3.12.16. It reported the same count of missed
density windows (6/9). This is a diagnostic reproduction, not convergence.

## B5 and D1 · real misses at 0.5.0.dev1

On M3 Max, CPython 3.12.8 with data wheels 1.0.0.dev1, 18/18 strict
rejections and 18/18 successful fallback calls behaved as specified,
including all 18,432 returned values. The [bounded sample](../benchmarks/results/classic_misses.md)
records timing and peak memory per profile. It does not measure many
distinct misses. Recomputing 234 rank-study summary rows from retained
observations changed only the ten misleading throughput cells for
rejection. Dropping or duplicating a cold trial now fails the report.

## 0.5.0.dev1 qualification ledger · 27–28 December 2026

The build at 285c9e7 passed all 180 M3 Max reader probes with the
updated data wheels. All three profiles remained individually removable.
The [ledger](QUALIFICATION.md#packaged-data-refresh--285c9e7) lists
artifact identities and per-interpreter peaks. A new [recovery rehearsal](MIGRATION.md)
verified all 26M public answers after rollback. The [hosted rehearsal](https://github.com/RobLe3/lulzprime/actions/runs/52176606911)
on the earlier e70ea87 also passed on both platforms after a macOS retry.

- B5: [Five local interpreters](../benchmarks/results/rank_study.md)
  checked 337,920 timing records in total. Clusters and scattered ranks
  still favor different methods. The [Linux fallback run](../benchmarks/results/classic_misses.md)
  passed 18 strict and 18 successful calls.
- C2: [Both hosted bitmap jobs](../benchmarks/results/bitmap_study.md)
  passed all five sizes. Installed CI remains a distinct gate.
- D1: [All five sparse sizes](../benchmarks/results/public_controls.md)
  passed locally, including 16,384 requests. Hosted repetitions are pending.
- Capacity: unassigned macOS jobs on 77f003c and 3e28181 reached a third
  attempt. At c4f3a87 and e1d8afe, five and three unassigned jobs
  respectively entered a second attempt. A retry is not a pass.

## B5 · hosted performance matrix · 28 December 2026

All ten [rank comparison jobs](../benchmarks/results/rank_study.md)
at 3e28181 passed. Each target showed a gain for shuffled clusters
and a loss for uniform ranks. This does not replace the separate
source, wheel and sdist qualification jobs at 77f003c.

## F1 · correct installed simulation help · 28 December 2026

At 487cc16 the installed simulator failed 3/15 doctests. Two examples
showed prime sequences instead of actual simulation output. One called
an undefined function. The examples now execute, and the feedback
exponent starts at zero as in both implementations. The executable AST
of simulator.py and diagnostics.py matched the predecessor after removing
docstrings. No sequence, threshold, data or public signature changed.

On M3 Max, CPython 3.10.22, 3.11.15, 3.12.8, 3.13.13 and 3.14.4 passed
317/317 tests each in source, wheel and sdist environments (15 runs).
Each of ten isolated installs passed all 16 simulator examples.
The sequence digests and nine density observations per install matched
the prior wheels. Six checkpoints still missed the window. Black, Ruff
and mypy passed. The [gap bound](DEVELOPMENT_MANUAL.md#5-simulation)
explains why the legacy model cannot satisfy general convergence.
Keep that release checklist item open. The new installed check is:

```sh
python -I -c 'import doctest, lulzprime.simulator as sim; r = doctest.testmod(sim); print(r); assert r.attempted >= 16 and not r.failed'
```

## B5 and C1 accepted · 28 December 2026

**9/12 required development IDs.** [The offset8 ledger](QUALIFICATION.md)
records the final artifact and source logs at 77f003c, all 120 hosted
memory workers and the linked comparison results. GitHub assigned
the remaining macOS 3.13 artifact job on the fourth attempt. The
10/10 rank study on 3e28181, independent 8M checks and installed
M3 Max trials complete B5. This accepts the measured workload limits,
not a blanket claim that direct offsets outperform every control.

This resolves the prerequisite for C1 at c4f3a87. The independent
bitmap reconstruction, 8M public rank answers, coverage boundaries,
profile isolation and separate installation are documented above.
C2 remains a separate qualification gate. Both [hosted sparse
studies](../benchmarks/results/public_controls.md) passed at 43f5726.
Do not count D1 before C2 and its own installed matrix have passed.

[Hosted F1 help checks](https://github.com/RobLe3/lulzprime/actions/runs/52189480978)
at 4fdfa44 passed 16/16 examples after paired builds. Six of nine
simulation checkpoints remained outside the original threshold.

## D1 technical checks · 28 December 2026

[All 20 jobs](QUALIFICATION.md) passed for e1d8afe including the final
macOS 3.10 artifact retry. Both hosted five-size public comparisons and
the five-interpreter M3 Max repeat passed. With prior full rank parity
and interval verification this completes the four technical checks,
but D1 cannot be accepted before C2. No change to production defaults.

## C2 artifact matrix · 28 December 2026

All ten [hosted artifact jobs](QUALIFICATION.md) passed including the
macOS 3.13 retry. The M3 Max repeat at c4f3a87 passed 307/307 in all
15 environments and 60/60 wheel32 memory checks. The final macOS 3.12
source job at the same revision was cancelled for lack of runners on
attempt four. Only this outstanding job entered attempt five. Keep
source, installed and comparison evidence separate.

Attempt five ended without a runner for that source job. The 241e537
macOS 3.14 artifact job likewise went unassigned on attempt four.
GitHub check annotations for both explicitly reported hosted arm64
capacity constraints. Each workflow ended with 19/20 successful jobs.
Pause retries until capacity returns. [Next commands](todo.md).
No test assertion failed in either unassigned job, and neither passed.
The [1.1 ledger](https://github.com/RobLe3/lulzprime/blob/916d262/docs/GOAL_1_1.md)
records the separate experimental results. They cannot close 1.0 gates.
