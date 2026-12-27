# What it costs to build and open each profile

This is a cost breakdown, not a throughput comparison. Use the
[rank](rank_study.md), [membership](bitmap_study.md) and
[sparse](public_controls.md) trials to decide when reuse pays off.

From a matching installed wheel, run
`python -I -B /checkout/benchmarks/index_cost.py /new/external/path`.
The [driver](../index_cost.py) saves offline.csv and runtime.csv there.
For each profile it generates a file, checks it against an independent
sieve, then builds a data wheel. A separate set of fresh processes opens
one verified file each. Neither the builder nor the parent process loads
the data into an interpreter that later serves queries.

## M3 Max, macOS arm64, CPython 3.12.8

27 December 2026, 0.5.0.dev1 (core 241e537). One offline run per profile.
Times in milliseconds. Peak is the builder's high-water RSS, including
the parity check. These files matched the previous clean builds byte for
byte. File writes do not include a durability barrier.

| Profile | Generate | Write | Parity | Package | Peak bytes | File bytes | Wheel bytes |
|---|---:|---:|---:|---:|---:|---:|---:|
| offset8 | 2,102 | 1.010 | 2,622 | 254 | 219,512,832 | 9,000,056 | 6,276,628 |
| wheel32 | 2,140 | 0.690 | 2,374 | 371 | 208,388,096 | 5,721,754 | 4,279,352 |
| sparse10 | 2,204 | 0.293 | 1,730 | 4 | 219,529,216 | 78,192 | 52,244 |

Median of six fresh interpreters per profile, one for each order of the
three profiles. All 18 first lookups and all 18 batches matched. Peak is
the largest process reading, not an average.

| Profile | Import ms | Verified open ms | First hit µs | Warm batch µs | Second verification ms | Peak bytes |
|---|---:|---:|---:|---:|---:|---:|
| offset8 | 7.321 | 7.311 | 12.19 | 156.69 | 3.977 | 18,612,224 |
| wheel32 | 7.271 | 5.779 | 16.48 | 136.19 | 2.465 | 18,333,696 |
| sparse10 | 7.156 | 3.561 | 273.02 | 451.96 | 0.046 | 18,513,920 |

Open includes verification. The second verification uses a separate
descriptor after the handle closes. Do not subtract it from open or
add it to startup. The interpreter is fresh, not the OS file cache.
First hit is rank 1,000,000. The warm batch repeats four ranks 256 times:
1, 10, 1,000,000 and the last covered rank. It measures reuse with heavy
duplication, not the cost of 1,024 independent lookups.

The 25,000,000-byte target applies to the installed one-profile
[reader workload](../../docs/QUALIFICATION.md), not offline construction.
In particular, the 78 KB sparse file still costs over 200 MB to build
and check with this implementation. Use prebuilt data where construction
is impractical.
