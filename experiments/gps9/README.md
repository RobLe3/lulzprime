# Experimental sparse10 pages

Use a trusted checkout of this branch and a matching installed development
core. This directory is deliberately outside src. No command here installs
a new runtime dependency or activates caching for ordinary callers.

```sh
python -I -m pytest --import-mode=importlib -q tests experiments/gps9
python -I tools/build_index.py --profile sparse10 "$work/data"
table="$work/data/sparse10-v1.lpx"
python -I -B experiments/gps9/memory.py "$table"
python -I -B experiments/gps9/compare.py "$work/scalar" 1 "$table"
python -I -B experiments/gps9/compare.py "$work/batch" 32 "$table"
```

Set `work` to an absolute, new scratch directory outside Git. The memory
probe creates inputs in another interpreter. Each fresh reader imports
the experiment, verifies its file, checks a first result, visits 16
areas twice and checks five separate 1,024-request batches including
uniform ranks. It reports process peaks, not incremental allocations.
The comparison is a separate timing driver, not a memory test.

## Policy and accounting

`SparsePages.open(path=table, policy="second")` is a local research
handle, not a public import. Use it as a context manager. It inherits the
installed reader's verification, identity checks, file descriptor, lock,
scalar routing and error types. Reset discards only this handle's history
and statistics. Calls never consult OMPC. No mutable global cache exists.

- **base:** the real installed PrimeIndex. The experimental handle's
  **off** mode delegates to the same implementation.
- **immediate:** create a full interval on first non-anchor access.
- **second:** admit when the interval appears again within the last 16
  interval groups. Keep the existing within-batch sieve for bypasses.
- **adaptive:** use the same second-visit rule, but also admit new areas
  when at least eight of the previous sixteen groups were repeats.
  The threshold is exploratory, not tuned on the holdout.
- **answers:** remember individual ranks using LRU. The pilot allows
  256 answers vs 16 pages. This is not a byte-matched cache comparison.

One batch counts as one visit per distinct non-anchor interval. The
first call that builds a page is not a cache hit. Hits count distinct
ranks served from existing pages per call. New offsets count previously
unrequested positions served by a resident page since admission. An
eviction resets that page's tracking. Input order and duplicates are
restored after validation. The final shorter interval ends at the exact
last prime. The factor list, descriptor and profile are unchanged.

Each full page has 1,024 unsigned 16-bit offsets and a 128-byte observation
bitmap. At 16 pages the nominal payload is 34,816 bytes plus the original
78,192-byte file. This is not a full cache object-size bound: Python
containers, allocation slack, keys, bases and counters are additional.
Do not declare a map-plus-cache pass based on payload arithmetic.

## Matched timing protocol

Each method receives 64 matched IDs plus 64 independent holdout IDs,
six fresh processes, one worker at a time per study. Rotate the first
method and reverse adjacent rounds. Each ID starts with empty state.
The oracle is an independent sieve in a separate process. The timer
includes the public call and return construction, not oracle validation.
Per ID use the median total elapsed time across six trials. Then report
median and nearest-rank p95 across 64 IDs, throughput at median time,
and paired baseline / experimental ratios with 2,000 resampled ID sets.
Counters come from the first deterministic replay, not sixfold totals.

Size one means 48 consecutive scalar calls. The shift trace changes
from a 1,024-rank window to global draws for calls 17–32, then returns.
Larger sizes use four calls per trace. Ordered and shuffled clusters
have identical ranks. Four areas, repeated duplicate pools and strict
mixed misses are separate. At size 32 a scalar loop uses the same
inputs as the true shuffled batch. Uniform and scalar-loop workloads
above 32 are excluded from this first study because the existing
1,024-rank scattered reader took about 392 ms for one call. Mixed
rejection has no successful throughput. Do not equate any of these
results with the archive's single cold group of 32 native queries.

## Cost and public controls

Run the five sizes in separate, new directories. To summarize existing
runs use prefix.py without overwriting the original timing files.

```sh
python -I -B experiments/gps9/accounting.py "$table"
for size in 1 32 256 1024 16384; do
  python -I -B experiments/gps9/compare.py "$work/pages-$size" "$size" "$table"
  python -I -B experiments/gps9/prefix.py "$work/pages-$size" "$size"
done
```

The optional [public control workflow](../../.github/workflows/page-costs.yml)
builds primecount 9.1 with primesieve 12.18 from a pinned source revision.
For a local repetition use the absolute library paths pc and ps from that
build. Do not load unknown libraries. These controls are not imported by
the core. all_pages.py checks every interval from both builders against an
independent full sieve in a separate process, not under the memory limit.

```sh
python -I -B experiments/gps9/all_pages.py "$table" "$ps"
for size in 1 32; do
  python -I -B experiments/gps9/matched.py "$work/controls-$size" "$size" "$table" "$pc" "$ps"
done
```

The Python and public-sieve page readers use the same verified file,
16-slot LRU, admission rules, bypass path, grouping, restoration and
offset representation. Only page creation changes. The public builder
includes the Python cost of converting its native array and frees that
array even on a failed check. The driver requires identical statistics
on every paired trace. Two additional public controls run uncached
scalar calls in a Python loop. Primecount starts from the requested
rank. Primesieve uses the nearer of the same preloaded sparse10
waypoints. Neither loop is a native batch API. See the [pilot](../../docs/GPS9_PILOT.md).

## Ordered-scan follow-up

With policy `resident`, use the same immediate 16-page cache but read
already resident groups first if the batch could cause eviction. Only
groups from the current validated call may be reordered. Restore caller
order and duplicates at return. No lookahead to later calls. The original
immediate policy and public API remain available unchanged.

```sh
for size in 16384 32; do
  python -I -B experiments/gps9/resident_trial.py "$work/resident-$size" "$size" "$table"
done
```

This separate pilot uses fresh resident-v1 seeds, 64 study IDs, 64
holdout IDs, four calls per trace and six fresh processes per method.
Compare installed base, ordinary 16-page immediate admission, resident
first at 16, and the same ordinary policy with one extra page (17).
Use the same window for ordered and shuffled 16,384-rank traces.
Include size-32 clustered and scattered controls. Check the original
regression before attributing any change to ordering. A change to a
large-batch result is not a change to the 1,024-request RSS gate.
The memory script now includes a sixth condition, resident first.
