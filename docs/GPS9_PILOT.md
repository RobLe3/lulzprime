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

## Matched public controls · 1ac763b

Used a fixed source export of 1ac763b on the M3 Max, CPython 3.12.8.
Discarded an earlier timing run that overlapped edits to the checkout.
The pinned run repeated the same IDs to isolate the cost of the page
builder, not to obtain new holdouts. Six counterbalanced trials per
method with other work active. The 9,766 pages from both builders and
the endpoint agreed with the independent sieve through all 10M ranks.
All paired page statistics matched in the scalar and size-32 studies.

Four calls of 32 ranks per trace. Milliseconds per trace, then the
paired ratio of installed baseline to named method. The uncached public
controls loop over the scalar C APIs through Python. The page methods
share the same Python front end, 16-slot LRU and immediate admission.

| Method | Cluster median / p95 | Cluster ratio [95%] | Uniform median / p95 | Uniform ratio [95%] |
|---|---:|---:|---:|---:|
| Installed base | 4.530 / 5.990 | 1 | 61.841 / 67.112 | 1 |
| Python pages | 1.388 / 1.692 | 3.236 [3.146, 3.342] | 77.668 / 82.679 | 0.793 [0.785, 0.801] |
| Public sieve pages | 0.317 / 0.341 | 14.198 [13.090, 15.041] | 13.424 / 14.184 | 4.592 [4.523, 4.638] |
| primecount loop | 4.946 / 6.708 | 0.984 [0.949, 1.002] | 5.627 / 6.019 | 11.018 [10.884, 11.207] |
| primesieve waypoint loop | 2.527 / 3.020 | 1.817 [1.752, 1.856] | 2.983 / 3.222 | 20.664 [20.286, 21.078] |

On clustered ranks both page methods saw 127 builds and 6,137 hits.
On scattered ranks both saw 8,158 builds and two hits. The latter
speed gain over installed Python therefore comes from cheaper local
work, not from successful reuse. The uncached waypoint loop was still
much faster for scattered ranks. A fast external control does not
qualify a shipping extension. Keep the 1.0 native evaluation separate.

## Fresh 17-interval regression · M3 Max

A 16-page cache need not evict before reading. The opt-in resident
policy serves already cached groups in the current batch before building
missing ones. It does not change validation or output order. The
[follow-up](../experiments/gps9/README.md#ordered-scan-follow-up)
uses separate seeds and the same workload in all four conditions.

| Ordered 16,384 | Median / p95 ms | Ranks/s | Baseline / method [95%] | Builds / hits / evictions |
|---|---:|---:|---:|---:|
| Installed | 61.997 / 74.136 | 1,057,080 | 1 | — |
| Immediate 16 | 70.489 / 80.507 | 929,732 | 0.880 [0.872, 0.891] | 4,352 / 0 / 3,328 |
| Resident first 16 | 45.741 / 48.764 | 1,432,777 | 1.358 [1.320, 1.402] | 1,280 / 3,009,728 / 256 |
| Immediate 17 | 42.927 / 46.023 | 1,526,671 | 1.448 [1.393, 1.501] | 1,088 / 3,142,656 / 0 |

All 64 new ordered holdouts reproduced the eviction pattern. The extra
slot is a capacity control, not a reason to choose 17 for every workload.
Shuffling the same ranks gave paired ratios of 1.296, 1.382 and 1.439
respectively. These are hits on repeated offsets, not new offsets.
Serving existing pages first preserves 16 slots but sorting the groups
can use temporary memory. In the separate 1,024-request probe, all
180/180 workers passed across six conditions and five interpreters.
The maximum was 23,773,184 bytes overall and 23,658,496 for resident
first. This does not qualify 16,384-request memory.

On the fresh size-32 pilot, resident first took 1.225 ms per clustered
trace (p95 1.456) versus 3.871 ms installed, paired 3.277 [3.166, 3.324].
The scattered result was **0.779 [0.775, 0.784]**: 67.905 ms versus
52.969 ms. Only six hits followed 8,167 builds. This solves an eviction
problem for repeated scans, not the admission cost of scattered requests.
Keep resident first an opt-in experiment.

## Hosted control replication · 1ac763b

[Linux x86-64](https://github.com/RobLe3/lulzprime/actions/runs/52188855577)
passed 355 tests and all 9,766 intervals through 10M. In the 32-rank
cluster study, paired installed-base ratios for immediate admission
were 3.340 [3.241, 3.389] with Python pages and 16.470 [14.850, 17.246]
with public sieve pages. On uniform inputs the ratios were 0.820
[0.818, 0.821] and 5.898 [5.853, 5.947] respectively. The uncached
public waypoint loop scored 23.987 [23.867, 24.188] on uniform inputs.
Both immediate methods again got only two hits on 8,158 builds.
This is the public library control, not the native GPS9 archive result.

## Hosted resident-first replication · aaf2648

[All five Linux jobs](https://github.com/RobLe3/lulzprime/actions/runs/52190070216)
passed 359/359 on each interpreter and 180/180 RSS probes, maximum
19,058,688 bytes. On 3.12 the original 16-page ordered regression
repeated: 4,352 builds and no hits. Serving resident groups first
again produced 1,280 builds, 3,009,728 hits and 256 evictions.

| Workload | Installed median ms | Resident median / p95 ms | Ranks/s | Paired ratio [95%] |
|---|---:|---:|---:|---:|
| Ordered 16,384 | 111.954 | 74.700 / 79.687 | 877,324 | 1.490 [1.448, 1.561] |
| Shuffled 16,384 | 116.318 | 76.805 / 82.346 | 853,275 | 1.510 [1.466, 1.557] |
| Shuffled 32 | 8.023 | 2.474 / 2.983 | 51,729 | 3.375 [3.289, 3.415] |
| Uniform 32 | 112.196 | 135.889 / 139.454 | 942 | 0.828 [0.825, 0.831] |

Both platforms favor resident-first over the original eviction order
for repeated 17-interval scans. Neither justifies enabling the cache
for arbitrary requests. Retain the uniform result in future comparisons.
