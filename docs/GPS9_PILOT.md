# Sparse10 pages · installed Python pilot · 28 December 2026

**Keep automatic caching off.** Repeated local queries can pay for a
page; a scattered batch rarely does. A long ordered scan can repeatedly
evict the page it needs next. This is a result for the installed
[provisional core](GOAL_1_1.md), not a 1.0 or 1.1 release claim.

## M3 Max, CPython 3.12.8

The [reproduction protocol](../experiments/gps9/README.md) fixes seeds,
workloads and exclusions. Five methods, six fresh processes per method
per size, 64 study IDs and 64 independent holdout IDs per workload.
Every returned answer matched the separate full sieve. All mixed traces
raised CoverageError. Times below include the calls, not file verification.
This was a shared host with other studies active, not an idle machine.

**Shuffled locality.** Four real resolve_many calls per trace, initially
empty 16-page immediate cache versus installed PrimeIndex. Times are
medians across holdout IDs after taking each ID's median over trials.
The p95 is the 61st ordered ID. Rates are requests per second at median
time. Paired ratios resample IDs 2,000 times, not individual ranks.

| Ranks/call | Baseline median / p95 ms | Immediate median / p95 ms | Ranks/s | Baseline / immediate [95%] | Builds / hits / new offsets / evictions |
|---:|---:|---:|---:|---:|---:|
| 32 | 3.884 / 5.046 | 1.234 / 1.493 | 103,698 | 3.218 [3.133, 3.250] | 127 / 6,137 / 5,762 / 0 |
| 256 | 4.127 / 5.329 | 1.614 / 1.900 | 634,424 | 2.585 [2.476, 2.646] | 127 / 49,108 / 28,401 / 0 |
| 1,024 | 5.430 / 6.613 | 3.051 / 3.310 | 1,342,708 | 1.781 [1.727, 1.849] | 128 / 196,416 / 0 / 0 |
| 16,384 | 60.560 / 71.972 | 44.838 / 51.232 | 1,461,603 | 1.290 [1.263, 1.352] | 1,792 / 2,523,579 / 0 / 768 |

At sizes 1,024 and 16,384 every call permutes the same entire window.
No new offsets were served by an already resident page. Do not equate
that pattern with exploration of previously unseen nearby ranks.

**Break-even.** For each call prefix, take each ID's median cumulative
time over six runs. Compare means across all 64 IDs with the same prefix
in the baseline. This is the first positive mean saving for an already
open handle, not a prediction for another trace. First-call ratios for
immediate pages were 0.852, 0.855, 0.848 and 0.890 respectively. Immediate
first paid back at call two for each size. Second-visit admission paid
back at calls three, three, three and four. No positive prefix occurred
for any of those page policies on 32 uniform ranks.

## Where the gain disappears

- **Ordering:** immediate pages gave 3.210, 2.586 and 1.791 on the three
  smaller ordered batches. At 16,384 they fell to **0.886 [0.877, 0.893]**.
  Each ordered trace visited 17 intervals per call. Across 64 traces,
  4,352 builds, 3,328 evictions and zero hits. The second-visit policy
  bypassed all 4,352 groups because its history also held only 16.
- **Four areas:** 3.005, 3.094, 2.586 and 0.951 [0.944, 0.957] for
  immediate pages. The last condition incurred 16,039 evictions.
- **Duplicates:** a 256-answer LRU beat immediate pages on each duplicate
  pool: paired ratios 3.827, 3.438, 2.694 and 1.998 versus 3.198, 2.994,
  2.421 and 1.835 respectively. It regressed to 0.797 on the largest
  shuffled window. Capacities were not matched by byte count.
- **Uniform 32:** 53.582 / 56.078 ms baseline median / p95 versus
  69.879 / 72.706 ms immediate. Just two hits on 8,158 builds. The
  paired ratio was 0.766 [0.763, 0.768]. Second visit was 0.997
  [0.993, 1.000] and adaptive 0.994 [0.992, 0.998].
- **Scalar:** 48 nearby scalar calls yielded 16.33 [15.96, 16.63]
  for immediate pages. The changing trace (16 nearby, 16 global, 16
  nearby) favored second visit at 2.377 [2.132, 2.474] over adaptive at
  2.101 [1.869, 2.193] and immediate at 1.887 [1.671, 1.987]. These
  are separate comparisons to baseline, not a paired significance test
  of second versus adaptive.
- **Exclusions:** no uniform or scalar-loop trial above 32 in this
  pilot. Mixed means a strict coverage error, not a successful classic
  fallback. The [1.0 fallback study](../benchmarks/results/classic_misses.md)
  is separate. Large traces are not 1,024-request RSS measurements.

## Hosted Linux x86-64

[229a5da](https://github.com/RobLe3/lulzprime/actions/runs/52185185785)
passed 334/334 tests on each of five CPython versions. All 150 sparse
memory workers were below 25,000,000 bytes, maximum 19,070,976.
On 3.12, four nearby batches of 32 took 8.450 ms baseline versus
2.537 ms immediate, a paired 3.322 [3.239, 3.369]. The corresponding
scalar loop gave 37.794 [37.098, 39.199]. Uniform batches fell to
0.812 [0.811, 0.814]. Both machines saw exactly the same page counters
in these comparisons. Do not substitute native archive ratios here.

## Map and cache accounting

The map is 78,192 bytes. accounting.py walks the cache-owned dictionaries,
keys, tuples, counters, deques, arrays and bytearrays by identity. This
includes internal capacity reported by CPython but excludes allocator
fragmentation, temporary buffers and the rest of the interpreter. It
measures retained objects after visits, not an upper bound on allocations.

On macOS across CPython 3.10–3.14, 60/60 policy and capacity checks
passed including repeated admission, eviction and reset. At capacity
16 the largest observed total including the file was **123,528 bytes**
for a page policy and **129,919** for individual answers. The largest
across capacities 1, 16 and 64 was **277,375** bytes. Separate 16-page
whole-process trials reached 23,658,496 bytes on the Mac. Do not extend
that RSS claim to the 64-page setting or to the wide files.

## Decisions for the provisional baseline

| Option | Decision | Reason |
|---|---|---|
| Immediate or second-visit sparse10 pages | Opt-in experiment | Gains under reuse, not a generally faster batch reader. |
| Individual answers | Opt-in experiment | Useful on the repeated pools; extra per-rank work elsewhere. |
| Feedback selection | Defer | No consistent advantage over the simpler policy. |
| Two staggered fixed lists | Defer | [No repeatable benefit](GPS9_REPLAY.md) from layout alone. |
| Wide coverage | Opt-in experiment only | [Verified files](LPXI2_EXPERIMENT.md), expensive reads, no cache headroom. |
| Native package | Defer | Public controls are not installed companions and do not satisfy the native selection gates. |

No new production default or supported API. Recheck on the eventual
1.0 candidate, including clean source and wheel installs, interrupted
updates, removal and rollback on both architectures.
