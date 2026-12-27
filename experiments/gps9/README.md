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
