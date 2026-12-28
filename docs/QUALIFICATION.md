# Qualification ledger · development only

**There is no approved 1.0.0 candidate.** This ledger separates verified
observations from the proposed support contract. Use the [backlog checks](GOAL.md)
to decide whether a milestone is accepted. A green build does not prove a
speed advantage, and a successful timing trial does not qualify an installation.

## 0.5.0.dev0 · e1d8afe

Source, installed wheel and source-distribution tests each passed 314/314
locally on CPython 3.12.8 and on all five native Linux x86-64 configurations
in [the development run](https://github.com/RobLe3/lulzprime/actions/runs/52176159221).
The original table below had four M3 Max interpreters. See the later
D1 verification for the complete hosted matrix and five-version repeat.

The table reports the largest process peak in bytes for **installed data /
explicit local file**, not incremental table size. Each reported cell has
six independent interpreters per access mode and no wrong answers. Runs
include package import, verified open, first hit and five separate batches
of 1,024 requests. Each profile was tested alone. The acceptance threshold
is strictly less than 25,000,000 bytes for every process, not the mean.

| Target | CPython | offset8 | wheel32 | sparse10 |
|---|---|---:|---:|---:|
| Linux x86-64 | 3.10 | 15,704,064 / 15,581,184 | 15,704,064 / 15,572,992 | 15,966,208 / 15,835,136 |
| Linux x86-64 | 3.11 | 17,100,800 / 16,969,728 | 17,133,568 / 16,969,728 | 17,379,328 / 17,227,776 |
| Linux x86-64 | 3.12 | 17,850,368 / 17,846,272 | 17,850,368 / 17,850,368 | 18,112,512 / 17,985,536 |
| Linux x86-64 | 3.13 | 16,838,656 / 16,904,192 | 16,891,904 / 16,908,288 | 17,203,200 / 17,096,704 |
| Linux x86-64 | 3.14 | 18,673,664 / 18,673,664 | 18,669,568 / 18,673,664 | 18,862,080 / 18,821,120 |
| M3 Max | 3.10.22 | 17,793,024 / 17,743,872 | 17,809,408 / 17,678,336 | 18,284,544 / 18,055,168 |
| M3 Max | 3.11.15 | 20,332,544 / 20,332,544 | 20,480,000 / 20,299,776 | 20,824,064 / 20,725,760 |
| M3 Max | 3.12.8 | 18,972,672 / 19,005,440 | 18,874,368 / 18,595,840 | 19,333,120 / 19,365,888 |
| M3 Max | 3.13.13 | 20,987,904 / 20,889,600 | 20,922,368 / 20,987,904 | 21,512,192 / 21,512,192 |

Reproduce from a clean checkout: build the matching core wheel, install it
in a fresh virtual environment, change to a directory outside the checkout
and run `bash /checkout/tools/qualify_index.sh /venv/bin/python /new/data`.
Use a disposable environment: this script installs and uninstalls test data.
See [CI](../.github/workflows/ci.yml) and the [memory probe](../benchmarks/installed_index.py).
The script also checks exact endpoints, independent removal and exhaustive
bitmap and sparse parity. Offline construction, 16,384-item stress, fallback
and multiple workers are not included in the memory claim.

## What to use today

- **No data:** Classic calls are unchanged and exact. The simulator is
  separate and may produce composites. See [migration](MIGRATION.md).
- **Repeated ranks up to 8M:** Prefer offset8 for clustered and duplicate
  batches. Do not promise faster uniform lookup than the previous eager
  gap control. See the [paired comparison](../benchmarks/results/rank_study.md).
- **Membership to 141,650,939:** wheel32 uses a smaller file than offset8
  and supports membership. It is not universally faster than is_prime.
  The [directory comparison](../benchmarks/results/bitmap_study.md) leaves
  wheel8 experimental.
- **Ranks through 10M:** sparse10 trades lookup work for a small file.
  Nearby requests can share work, while scattered ranks may require a
  separate sieve per request. See the [public control pilot](../benchmarks/results/public_controls.md).

## Outstanding decisions and evidence

1. Inspect remaining hosted results by job and interpreter. Retry capacity
   failures on the same revision. An unassigned job is neither a failed
   assertion nor a pass.
2. Finish the matched studies on both architectures. Retain unfavorable
   measurements and distinguish strict miss rejection from successful
   classic fallback. No automatic dispatch threshold is supported.
3. Reconcile all required IDs before freezing the API. Review package
   notices, CLI, manual and release workflow, then repeat the complete
   matrix and recovery rehearsal on the actual candidate.
4. Do not include a combined handle, 100M coverage, an optional native
   companion or parallel dispatch in the supported surface without their
   own evidence. The public C libraries are benchmark controls only.
   These evaluations do not delay the required Python work.

## 0.5.0.dev1 · local lifecycle repair

These are new M3 Max measurements after restoring lazy legacy imports and
rejecting nonregular files without waiting on a FIFO. All six independent
workers passed per access mode and profile, 180/180 total. The 3.14.4
interpreter was isolated in the temporary test directory. It did not
replace a system interpreter. Values below are bytes, installed / file.

| CPython | offset8 | wheel32 | sparse10 |
|---|---:|---:|---:|
| 3.10.22 | 18,006,016 / 17,612,800 | 17,924,096 / 17,711,104 | 18,202,624 / 18,202,624 |
| 3.11.15 | 20,561,920 / 20,348,928 | 20,283,392 / 20,299,776 | 20,692,992 / 20,611,072 |
| 3.12.8 | 18,661,376 / 18,907,136 | 18,907,136 / 18,907,136 | 19,333,120 / 19,349,504 |
| 3.13.13 | 20,938,752 / 20,971,520 | 21,020,672 / 20,938,752 | 21,544,960 / 21,479,424 |
| 3.14.4 | 22,626,304 / 22,331,392 | 22,380,544 / 22,315,008 | 22,757,376 / 22,724,608 |

These peaks describe this build and workload. They are not evidence for a
future release binary, an untested interpreter or a larger batch.

## 0.5.0.dev1 · Linux x86-64

At 241e537 all ten [native Linux jobs](https://github.com/RobLe3/lulzprime/actions/runs/52178036771)
passed. Each installed job recorded two 316-test passes and 6/6 in every
memory condition. Bytes, installed data / explicit file:

| CPython | offset8 | wheel32 | sparse10 |
|---|---:|---:|---:|
| 3.10 | 15,704,064 / 15,572,992 | 15,695,872 / 15,572,992 | 15,958,016 / 15,884,288 |
| 3.11 | 16,924,672 / 16,916,480 | 17,059,840 / 16,912,384 | 17,309,696 / 17,178,624 |
| 3.12 | 17,784,832 / 17,653,760 | 17,784,832 / 17,653,760 | 18,034,688 / 18,046,976 |
| 3.13 | 16,891,904 / 16,838,656 | 16,949,248 / 16,941,056 | 17,174,528 / 17,215,488 |
| 3.14 | 18,567,168 / 18,567,168 | 18,571,264 / 18,575,360 | 18,833,408 / 18,829,312 |

Together with the M3 Max, this is 360/360 fresh workers for the development
revision. It does not settle hosted macOS CI or performance qualification.

The [cost breakdown](../benchmarks/results/index_cost.md) measures each
offline build separately from import, verified open, first hit and reuse.
Do not size a builder from the installed reader's memory budget.
The [real fallback sample](../benchmarks/results/classic_misses.md) covers
one distinct miss repeated within a batch. Do not extrapolate its memory
or latency to many distinct misses.

## Packaged data refresh · 285c9e7

On 27 December 2026 the [paired staging script](ARTIFACTS.md) rebuilt
the committed tree on M3 Max. The core wheel was 0.5.0.dev1 and all
three data wheels were 1.0.0.dev1. Each fresh environment installed
only one data wheel at a time. After each removal, opening the missing
package failed and classic resolution still returned 29 for rank 10.
Each cell is peak bytes across six fresh interpreters per access
mode, installed / explicit file. All 180/180 met the reader budget.

| CPython | offset8 | wheel32 | sparse10 |
|---|---:|---:|---:|
| 3.10.22 | 17,989,632 / 17,711,104 | 18,006,016 / 17,727,488 | 18,726,912 / 18,677,760 |
| 3.11.15 | 20,332,544 / 20,283,392 | 20,496,384 / 20,299,776 | 21,250,048 / 21,364,736 |
| 3.12.8 | 18,972,672 / 18,972,672 | 18,907,136 / 18,874,368 | 19,873,792 / 19,578,880 |
| 3.13.13 | 21,020,672 / 20,922,368 | 21,020,672 / 20,955,136 | 22,315,008 / 22,233,088 |
| 3.14.4 | 22,380,544 / 22,298,624 | 22,380,544 / 22,282,240 | 23,166,976 / 23,232,512 |

The narrowest observed margin was **1,767,488 bytes**. Do not mix
these observations with earlier builds to claim coverage of another
target. The separate 26M-answer recovery rehearsal at the same commit
also passed, including damaged staging copies and independent removals.

Artifact SHA-256, local development comparison only:

| File | SHA-256 |
|---|---|
| Core wheel | `29f6ad51745829ed0db9b53c0c5abe17a7a7d75e3d94cb2be4ada819d524e12b` |
| offset8 wheel | `82496beb2ede238af1565e818b643bd93fa01d3b057b9ebcebb8d8665511cc13` |
| wheel32 wheel | `83ec65ce28577e22c45023b743f1850fbc0d0ba07131a3132de6065b6dbaac54` |
| sparse10 wheel | `1582eeb91addbebb055fe0a0d02454c2b9bf14a6cd8b694654da07835e450a54` |
| First sdist | `e8afdb7f8c923ac724502629d7065fc95dddce39e9808182822281d7d285dfd1` |
| Second sdist | `30913cf66f75968f8986cadb0fc71d30dc3e613d489dd7d96864a5e0a40580f1` |
| Shared sdist member manifest | `627512d827a20fa11c5a8dfab965ce55bd0c57a3d3ffb14ed7505e5cc565603b` |

## B5 · offset8 development qualification · 28 December 2026

At 77f003c (0.3.0.dev0), [20/20 source and artifact jobs](https://github.com/RobLe3/lulzprime/actions/runs/52174048939)
finished successfully on the same revision after macOS capacity retries.
Inspected the ten source logs (302/302, coverage 86.71–86.85%) and both
clean installs in each artifact log (302/302 in wheel and sdist).
Every cell below passed 6/6 in each mode: **120/120** hosted workers.
Peak process bytes for installed data / explicit file:

| CPython | Linux x86-64 | macOS arm64 |
|---|---:|---:|
| 3.10 | 15,773,696 / 15,568,896 | 17,088,512 / 16,908,288 |
| 3.11 | 16,916,480 / 16,924,672 | 19,234,816 / 19,120,128 |
| 3.12 | 17,850,368 / 17,715,200 | 19,709,952 / 19,562,496 |
| 3.13 | 16,912,384 / 16,879,616 | 21,053,440 / 20,971,520 |
| 3.14 | 18,673,664 / 18,468,864 | 22,560,768 / 22,511,616 |

The [rank study](../benchmarks/results/rank_study.md) at 3e28181 also
passed all ten configurations. Prefer offset8 for repeated clustered
and duplicate ranks. The eager gap control was faster for uniform ranks
in every 1,024-item comparison. See [public controls](../benchmarks/results/public_controls.md),
[setup costs](../benchmarks/results/index_cost.md) and
[miss costs](../benchmarks/results/classic_misses.md) for the additional
comparators and scope. No claim that every workload speeds up. These
are qualification results for a development milestone, not permission
to ship its superseded wheels or to skip the F1 candidate repeat.

## D1 · sparse10 verification · 28 December 2026

At e1d8afe the [full matrix](https://github.com/RobLe3/lulzprime/actions/runs/52176159221)
passed on the third attempt. Each of the ten source jobs passed
314/314 with coverage 87.97–88.09%. Both fresh installed suites
passed 314/314 in every artifact job. The 360/360 hosted memory probes
across three profiles passed, including 120/120 for sparse10. Each
number here is the maximum across six workers, installed / file.

| CPython | Linux x86-64 | Hosted macOS arm64 | M3 Max repeat |
|---|---:|---:|---:|
| 3.10 | 15,966,208 / 15,835,136 | 17,268,736 / 17,219,584 | 18,300,928 / 18,087,936 |
| 3.11 | 17,379,328 / 17,227,776 | 19,628,032 / 19,595,264 | 20,807,680 / 20,791,296 |
| 3.12 | 18,112,512 / 17,985,536 | 20,119,552 / 20,119,552 | 19,152,896 / 19,398,656 |
| 3.13 | 17,203,200 / 17,096,704 | 21,348,352 / 21,250,048 | 21,528,576 / 21,577,728 |
| 3.14 | 18,862,080 / 18,821,120 | 23,085,056 / 22,773,760 | 22,740,992 / 22,790,144 |

Local repeat: a clean export of e1d8afe, original data dev0, CPython
3.10.22, 3.11.15, 3.12.8, 3.13.13 and 3.14.4. All 15 source, wheel
and sdist environments passed 314/314. The five wheel installs each
ran both access modes and then removed the data. All 60 local sparse
memory workers passed. Missing-data opens failed explicitly and classic
rank 10 still returned 29. The corresponding [public comparison](../benchmarks/results/public_controls.md)
at 43f5726 covers both targets. No combined reader is supported.

## C2 · wheel32 artifact checks · 28 December 2026

All ten [artifact jobs at c4f3a87](https://github.com/RobLe3/lulzprime/actions/runs/52175229362)
passed 307/307 for wheel and sdist separately. Each tested both offset8
and wheel32 in separate installations. All 240/240 whole-process probes
passed across the two profiles. The table shows wheel32 only: peak bytes
in six fresh processes for each installed / explicit file condition.

| CPython | Linux x86-64 | Hosted macOS arm64 | M3 Max repeat |
|---|---:|---:|---:|
| 3.10 | 15,704,064 / 15,581,184 | 17,039,360 / 16,695,296 | 18,006,016 / 17,760,256 |
| 3.11 | 17,088,512 / 16,969,728 | 18,907,136 / 19,202,048 | 20,332,544 / 20,299,776 |
| 3.12 | 17,793,024 / 17,788,928 | 19,693,568 / 19,693,568 | 18,923,520 / 18,890,752 |
| 3.13 | 16,838,656 / 16,846,848 | 21,217,280 / 21,118,976 | 20,922,368 / 20,938,752 |
| 3.14 | 18,657,280 / 18,526,208 | 22,806,528 / 22,773,760 | 22,380,544 / 22,560,768 |

The M3 Max repeat used a clean export of c4f3a87 and CPython 3.10.22,
3.11.15, 3.12.8, 3.13.13 and 3.14.4. All 15 source, wheel and sdist
environments passed 307/307, with 60/60 wheel32 memory checks. Removing
the optional package on each interpreter gave an explicit missing-data
error. Classic rank 10 still returned 29. Use [the bitmap comparison](../benchmarks/results/bitmap_study.md)
to choose between direct lookup and membership. These are separate
configurations, not a simultaneous-load measurement.

## Hosted 0.5.0.dev1 follow-up · 241e537

[Attempt four](https://github.com/RobLe3/lulzprime/actions/runs/52178036771)
ended with 19/20 jobs passing. The macOS 3.14 artifact job was not
assigned a runner. Inspected the ten source jobs: 316/316, coverage
87.64–87.75%. Nine artifact jobs passed both installed suites, 316/316
each, and every measured memory trial, 324/324. The Linux values are
above. Hosted Mac sparse10 peaks, installed / explicit file:

| CPython | Peak bytes |
|---|---:|
| 3.10 | 17,367,040 / 17,186,816 |
| 3.11 | 19,726,336 / 19,382,272 |
| 3.12 | 20,054,016 / 20,086,784 |
| 3.13 | 21,528,576 / 21,315,584 |
| 3.14 | Not run on the hosted Mac |

The local M3 Max 3.14 result and the earlier 0.5.0.dev0 matrix do not
substitute for the missing hosted artifact run. Retry the one unassigned
job once capacity is available. Do not retry successful jobs or waive
the matrix requirement.
