# Standing goal after 1.0: test two-level navigation for 1.1

Find out whether exact long-distance waypoints plus short-lived local
pages improve installed Python navigation enough to justify their cost.
Preserve [every 1.0 gate](GOAL.md). Continue independent experiments now,
but repeat decisive comparisons against the eventual 1.0 candidate.
Nothing here promises a supported new profile or changes the default API.

## Dashboard · 28 December 2026

**7/8 investigation checks, not 87.5% of a release.** Verified archive
and replay, implemented both isolated prototypes and measured the
[Python pilot](GPS9_PILOT.md). All experimental code remains under
experiments/gps9, outside the installed core. [Wide rebuilds](LPXI2_EXPERIMENT.md)
match on both architectures. Do not enable automatic caching. Check
the latest hosted controls and read the last dated checkpoint before
resuming. Requalification against a supported 1.0 remains open.

## Baseline and provenance · 27 December 2026

Separate worktree, branch exp/1.1.0-gps9. Provisional baseline
`285c9e781598d74160e883767e9f65f6681a1098`, core 0.5.0.dev1, not the
older main at d211df4. The default isolated Python had no installed
distribution. A clean installed wheel returned 29 at rank 10. Its paired
build, 180 memory probes and 26M-answer recovery rehearsal passed locally.
1.0 hosted qualification remains in progress in the original worktree.
The archived METHOD.md references e3dc666, not a released 1.0.

External inputs: LULZprime-v1.1-Codex-Prompt.md and LULZprime-9MB-Maps.zip.
The ZIP matched the prompt's SHA-256
`a969f43852cf89e88f4a554fab6c4fda3eef1d37081118a721d39d4a2537d866`.
The manifest matched 99/99 files before and after extraction. No extra
files besides the manifest. Keep the original unchanged. Run scripts only
after review in disposable copies outside Git. Keep timings, binaries,
generated data and upstream source trees out of the repository.

## How it works

Subtract one from the rank. Dividing by the spacing selects a waypoint
and a remainder. A block stores one absolute value and 255 half-gaps;
restore the even distances to find a marker. The first prime is encoded
as 1 and returned as 2. At a waypoint return immediately. Otherwise start
from the nearer end (left on ties), sieve between the two known primes
and count survivors in that direction. There is no statistical guess.

Observed Mac traces:

- Forward: at spacing 1,024 rank 1,026 is one past rank 1,025 (8,167).
  The next prime is 8,171.
- Backward: at spacing 33,554 rank 100,000,000,000 lies 20,419 above
  rank 99,999,979,581 but only 13,135 below rank 100,000,013,135.
  Counting back from 2,760,727,678,859 gives 2,760,727,302,517.
- Reuse: coarse interval 488,281 spans 22,801,751,303 to 22,801,800,211.
  Rank 1,000,000,000 builds a page. Offsets 511, 512 and 513 yield
  22,801,763,489, 22,801,763,513 and 22,801,763,527. One build, two hits.

Interleaving two staggered lists changes layout, not the nearest distance.
The coarse reader instead uses half the static points and stores exact
offsets for a visited interval. Immediate creation spends work even for
one-off requests. Waiting for a repeat can avoid that. The native prototype
uses 1,094 direct-mapped slots; Python uses 64 LRU pages. Comparing them
without matching replacement and admission would confound the result.

## Checkpoint and next actions

- [x] Verify archive, review the readers, builders, drivers and supplied
  results. Recompute summary.csv and dual-summary.csv byte for byte.
  Recalculation is not an independent speed measurement.
- [x] Run both Python examples and check_zoom.py. All 8,320 recorded
  lookups matched. The continuous replay produced 4,662 hits, 3,658
  builds and four anchor returns. Unlike the native timing experiment,
  that script does not reset its cache after every group.
- [x] Native macOS arm64 smoke: all eight maps matched 812 archived
  boundary and sample results with primecount 9.1, the public primesieve
  iterator and both directions. The three stored check CSVs matched
  byte for byte. This is not exhaustive coverage of the intervening ranks.
- [x] Replay native workloads on Linux and macOS, checking actual ranks
  rather than trusting that different C++ libraries shuffle identically.
  Verify rebuilds and interleaving. Label architectures separately.
- [x] First prototype an optional, bounded per-handle sparse10 page cache.
  Compare bypass, immediate, second visit, individual answers and adaptive
  decisions against installed scalar calls and true resolve_many batches.
  Test abrupt shifts, distinct reuse, resets, eviction and lifecycle.
- [x] Specify a separate checked 64-bit format before any extension.
  Prototype extended coverage only via an explicit experimental handle.
  Keep LPXI 1, old wheels and classic recovery independent and unchanged.
- [x] Compare ordered, shuffled, multi-area, duplicate, uniform, mixed
  and changing traces at 1, 32, 256, 1,024 and 16,384. Use matched IDs
  and independent holdouts, paired intervals, p95, throughput, setup,
  break-even, page accounting and separate reference processes.
- [ ] Gate each option on zero mismatches, independent waypoint checks,
  metadata and failure testing, 9,000,000 bytes for map plus cache,
  whole-process RSS below 25,000,000 bytes through 1,024 covered requests,
  both native architectures, installation, upgrade and rollback.
  Decide ship, opt-in experiment or defer for each separately. Never
  treat the archive's 16× native cluster result as a Python batch result.

Keep caching off by default. Keep OMPC out of exact navigation. No native
integration without the existing E gates. Branch pushes only; no merge,
tag, publication, service change or spending.

## 28 December · installed pilot checkpoint

[Native replay](GPS9_REPLAY.md): Linux arm64 rebuilt all ten files
byte for byte and replayed the same 60,032 measured rank/answer rows
as macOS. Interleaving is deferred. The immediate policy lost on mixed
inputs on macOS, so do not adopt an automatic default.

[Experimental implementation and commands](../experiments/gps9/README.md):
`sparse_pages.py`, `compare.py`, `memory.py`, `recorded.py` and
`test_sparse_pages.py` live outside the core. The workflow uses
only generated LPXI sparse10 files and no private archive. All five
local installed wheel environments (CPython 3.10.22, 3.11.15, 3.12.8,
3.13.13 and 3.14.4) passed **334/334** tests each: 317 core and 17
experimental. The explicit-file memory pilot passed 150/150 fresh
processes across the five interpreters, five methods and six trials.
Peak 23,658,496 bytes. This is not a new installed profile or an
extended-range memory claim.

Initial 3.12.8 M3 Max scalar pilot, 64 holdout traces of 48 calls.
With nearby calls the baseline median was 20.836 ms per trace versus
1.251 ms for immediate pages. The paired ratio was 16.33 [15.96, 16.63],
with 125 builds, 2,945 hits and 2,871 previously unseen offsets across
those traces. This measures a different workload from the archive.
With the abrupt change in locality, immediate produced 1,253 builds,
adaptive 688 and second visit 116. The corresponding median paired
ratios were 1.89, 2.10 and 2.38. These are exploratory observations
under shared host load. No evidence yet to choose feedback over the
simpler second-visit rule.

Next: inspect the paired size-32 batch and scalar-loop results, hosted
tests and memory. Run larger traces within the declared limits, record
negative results and compare costs including metadata. Keep the 1.0
qualification branch separate.

## 28 December · true batches and wide prototype

The first matched Python results change the interpretation of the native
cluster result. On M3 Max, CPython 3.12.8 with the installed 0.5.0.dev1
baseline, four calls of 32 shuffled nearby ranks took a median **3.884 ms**
per trace (p95 5.046). Immediate pages took **1.234 ms** (p95 1.493).
The paired ratio was **3.22 [3.13, 3.25]** across 64 holdout traces.
The scalar loop on those same ranks gave 36.96 [36.33, 38.08], not the
true batch gain. Across the 64 immediate traces, 127 builds yielded
6,137 hits including 5,762 distinct new offsets. With uniform ranks
the same policy built 8,158 pages for **two hits** and regressed to
0.766 [0.763, 0.768]. Second visit was near parity on uniform inputs
and 1.79 [1.77, 1.80] on clusters. Keep automatic caching off.

[LPXI 2 draft](LPXI2_EXPERIMENT.md) and the separate wide.py prototype
do not modify the installed core. Converted both original and regenerated
files and checked every decoded marker for order, parity and endpoints.
The corresponding output digests matched. Each profile passed all 2,304
final driver requests plus respectively 107 and 109 boundary/random
checks. That is 4,824 comparisons, not exhaustive rank verification.
All five installed wheel environments passed 343/343 tests each,
including nine new wide tests. Large-rank classic misses were not timed.
See the draft for the separate format, limits and recovery requirements.

Next: finish the large workload, per-profile memory probes and native
x86-64 checks. Do not select a default until the full decision gates
are met. Requalify all proposed capabilities against the eventual 1.0.

## 28 December · generation and memory

The [wide-reader tests](https://github.com/RobLe3/lulzprime/actions/runs/52185861579)
at aabc74a passed 343/343 on each of five Linux x86-64 interpreters.
The 150/150 memory trials there (maximum 19,075,072 bytes) measured
sparse10 pages, **not** the wide files.

New files in experiments/gps9: waypoints.cpp, regenerate.py, reference.py
and test_regenerate.py. The separate map-regeneration workflow checks
both profiles from source without uploading any archive material.
Local installed regression suite: 351/351 per Python 3.10–3.14.
The [full rebuild and memory table](LPXI2_EXPERIMENT.md) records
7,428,096 marker round trips, 2,048 new rank checks and 12/12 local
wide memory passes. No stable API or package change. Check the hosted
rebuilds, finish the paired cache trials and account for retained state.

## 28 December · policy and accounting

The [five-size Python pilot](GPS9_PILOT.md) records the costs, excluded
cases, break-even and decisions by feature. All 9,766 intervals from
the Python and public primesieve builders agreed with a separate full
sieve through rank 10,000,000. New controls under experiments/gps9:
accounting.py, prefix.py, all_pages.py and matched.py share the
compare.py measurement protocol. See the [commands](../experiments/gps9/README.md).
The updated suite passed 355/355 on each of five local installed
environments. No package changes. Hosted comparison is separate.

Next: test the observed 17-interval ordered scan in a fresh cohort.
Check whether serving existing pages first helps without expanding
capacity. Retain the uniform regression as a counterexample. Verify
hosted controls and repeat on the final 1.0 baseline before shipping.

## 28 December · resident-first experiment

At f137211 both [Linux rebuilds](LPXI2_EXPERIMENT.md) matched the
pinned digests and passed all 12 memory probes. At 1ac763b the
[matched page controls](GPS9_PILOT.md) verified that the two builders
had identical admission and eviction counts. Faster local sieving is
a separate effect from cache reuse.

Changes under experiments/gps9: sparse_pages.py adds an explicit
resident policy; test_sparse_pages.py preserves the eviction regression;
resident_trial.py uses separate seeds through compare.py. Updated
memory.py and accounting.py. Default remains off. On M3 Max the
new study recovered the 16,384-rank ordered regression without adding
a slot. No new runtime dependency or release profile. The 359-test
suite passed in 15 local source, installed wheel and sdist environments
across Python 3.10–3.14. These use the development core (same source
and package metadata at e3dc666 and 285c9e7); the experiment is still
external to the distributions. All 180 memory probes passed. Recheck
the hosted results and retain installation and rollback as open gates
for any proposed integration on the eventual 1.0 baseline.

## 28 December · no-cache wide batches

The new WideBatch in experiments/gps9/wide.py shares sieve windows
inside the current batch without storing pages. Scalar-first remains
the control. See [the protocol and evidence](LPXI2_EXPERIMENT.md)
and wide_trial.py. All 15 local environments passed 364/364 tests
each, including the multi-window and close-during-use regressions.
The separate wide memory probe passed 12/12 with verified independent
ranks. Inspect the paired timing reports and the hosted rebuild before
judging performance. The provisional baseline and release gates are
unchanged.

## 28 December · replication checkpoint

**Research decision: opt-in experiments only.** No production profile,
extension, implicit data acquisition or automatic caching. This checkpoint
updates the earlier next actions. Both experimental studies finished.

- [Resident first](GPS9_PILOT.md) at aaf2648: five Linux runs passed
  359/359 each, 180/180 RSS probes and the fresh 17-interval study.
  This improved repeated scans on both machines but lost on scattered
  requests. Keep the 16-slot counterexample and 17-slot control.
- [Wide batches](LPXI2_EXPERIMENT.md) at b37593c: 364/364 tests per
  hosted profile, 12/12 RSS checks and both pinned files regenerated.
  On Linux the within-call ratios were 10.66 for 32 nearby ranks on
  reach4 and 4.00 for four on reach100. Uniform calls were slightly
  slower. Do not mix these with archive results or sparse10 timings.
- Remaining gate: no supported 1.0 release candidate exists yet. When
  available, use fresh wheel and sdist environments outside the checkout,
  verify the new baseline and rerun the [pilot commands](../experiments/gps9/README.md)
  and wide controls. Recheck failure, upgrade, removal and rollback
  against any actual integration on the supported matrix. Preserve
  1.0 data and the classic path. Do not count this as an eighth pass.
