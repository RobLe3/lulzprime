# Public library controls · B5 and D1

This is a local comparison, not a platform qualification. The runtime
does not import or link either control. Reproduction requires the installed
0.5.0.dev0 Python wheel and a new directory containing offset8-v1.lpx
and sparse10-v1.lpx. The test uses Kim Walisch's
[primecount 9.1 source](https://github.com/kimwalisch/primecount/tree/3933e97981319503b62d86cce3ebe8127fda0c21)
and its bundled primesieve 12.18. Keep the upstream notices with the source.
No upstream code or binaries are redistributed here.

```sh
# src points to the pinned source above; build is a new external directory.
cmake -S "$src" -B "$build" -DCMAKE_BUILD_TYPE=Release \
  -DBUILD_STATIC_LIBS=OFF -DBUILD_SHARED_LIBS=ON \
  -DBUILD_PRIMECOUNT=OFF -DWITH_MULTIARCH=OFF
cmake --build "$build" --parallel 3
python -I -B benchmarks/public_controls.py "$work" \
  "$build/libprimecount.dylib" "$build/lib/primesieve/libprimesieve.dylib"
```

27 December 2026, macOS arm64 M3 Max, CPython 3.12.8. The [runner](../public_controls.py)
checks library versions and a single worker, using public C calls via ctypes.
The primecount control computes each requested prime from its rank. The
primesieve control selects the closer preloaded waypoint and calls
`primesieve_nth_prime` with a signed distance, returning exact anchor hits
without a call. It does not share interval work across requests. This
comparison includes binding overhead; it is not a comparison of native
kernels or optimized native batch algorithms.

Two sets of 64 matched IDs per condition, six fresh processes per method,
rotating order with adjacent reversals. Shuffled clusters span 1,024 ranks;
uniform ranks cover the respective profile. Size one uses scalar calls;
the public controls use list comprehensions for batches. All answers
matched an independent sieve. Holdout median / p95 in microseconds below,
using the median of six trials per ID. The ratio is paired control time
divided by reader time, with 95% intervals from 2,000 resamples of IDs.
Only warm calls were timed. OS cache state was not controlled.

| Reader / control | Requests | Reader µs | Control µs | Ratio [95%] |
|---|---|---:|---:|---:|
| sparse10 / primesieve | Uniform 1 | 414 / 551 | 19 / 26 | 0.050 [0.049, 0.053] |
| sparse10 / primesieve | Uniform 32 | 12,832 / 14,126 | 585 / 641 | 0.045 [0.045, 0.046] |
| sparse10 / primesieve | Cluster 32 | 1,018 / 1,181 | 585 / 696 | 0.588 [0.582, 0.596] |
| sparse10 / primesieve | Cluster 256 | 1,100 / 1,324 | 3,948 / 4,699 | 3.65 [3.60, 3.68] |
| offset8 / primecount | Uniform 1 | 3.50 / 3.65 | 39 / 51 | 11.04 [9.36, 12.19] |
| offset8 / primecount | Uniform 32 | 54 / 57 | 1,082 / 1,172 | 19.85 [19.48, 20.10] |
| offset8 / primecount | Cluster 32 | 12 / 12 | 985 / 1,292 | 83.62 [70.19, 94.17] |
| offset8 / primecount | Cluster 256 | 64 / 66 | 6,737 / 9,777 | 104.32 [89.03, 121.44] |

The Python sparse reader is not a speed improvement for scattered requests.
For 256 nearby ranks the shared interval pass outweighed the cost of
repeated scalar calls in this specific control. The direct table reads
already computed primes; comparisons with primecount are not evidence of
faster generation. Do not extrapolate to larger batches or other platforms.

## Linux repeat

The [native Linux x86-64 job](https://github.com/RobLe3/lulzprime/actions/runs/52176606911)
on CPython 3.12 at e70ea87 repeated the same controls after full upgrade
and downgrade testing. All references agreed. The independent holdout
shows why a single speedup figure would mislead.

| Requests | primesieve / sparse10 time [95%] | primecount / offset8 time [95%] |
|---|---:|---:|
| Uniform 1 | 0.049 [0.047, 0.051] | 7.61 [6.32, 8.37] |
| Uniform 32 | 0.047 [0.047, 0.048] | 14.51 [14.22, 14.57] |
| Cluster 1 | 0.048 [0.046, 0.050] | 7.11 [6.04, 8.50] |
| Cluster 32 | 0.617 [0.605, 0.633] | 66.49 [56.27, 75.64] |
| Cluster 256 | 4.22 [4.14, 4.36] | 86.68 [71.33, 104.18] |

These columns compare separate pairs on different rank domains. They
are not a direct comparison between primecount and primesieve.

## Expanded sparse protocol

At 0.5.0.dev1 the runner also accepts
`python -I -B benchmarks/public_controls.py --sparse-size SIZE DIR LIBPRIMESIEVE`.
Use a new private directory containing sparse10-v1.lpx for each size
(1, 32, 256, 1,024 and 16,384, passed as digits). Use the same public
primesieve version and the same one-thread limit as above. The
[workflow](../../.github/workflows/sparse-study.yml) builds only that library.

For each size use 64 matched IDs plus 64 independent holdout IDs, six
separate processes per method, reversing order in adjacent rounds. The
sparse-only seeds differ from the earlier pilot. A shuffled cluster and
its sorted counterpart use the same ranks within a window of width
max(1,024, batch size). Other cases sample uniform ranks, a pool of 32
ranks with replacement, boundaries including the partial final interval,
and exact regular waypoints. The mixed condition includes one or more
out-of-domain ranks and must raise CoverageError. It has no C timing
because the control isn't a bounded API. Median and p95 are nanoseconds
per call. For successful calls divide one billion times batch size by the
median for requests per second. Keep individual timings outside Git.

M3 Max repeat at 241e537 (0.5.0.dev1, CPython 3.12.8): the first three
sizes passed 29,952 timing records, including strict rejections. For
256 requests, the shuffled cluster had median 0.986 ms and p95 1.305 ms,
compared with 100.430 ms and 103.061 ms on uniform ranks. The latter
required visiting many more intervals. Matched holdout ratios below are
public primesieve time divided by time for the installed Python reader.

| Size | Shuffled cluster [95%] | Ordered cluster [95%] | Uniform [95%] |
|---:|---:|---:|---:|
| 1 | 0.049 [0.048, 0.050] | 0.046 [0.045, 0.047] | 0.048 [0.046, 0.049] |
| 32 | 0.610 [0.596, 0.618] | 0.578 [0.568, 0.589] | 0.047 [0.046, 0.047] |
| 256 | 3.653 [3.623, 3.708] | 2.923 [2.887, 2.965] | 0.047 [0.046, 0.047] |
| 1,024 | 11.090 [10.910, 11.258] | 8.073 [8.026, 8.197] | 0.049 [0.048, 0.049] |
| 16,384 | 19.841 [19.487, 20.529] | 11.325 [11.083, 11.560] | 0.090 [0.090, 0.091] |

The 1,024-request run added 9,984 checked records. Median / p95 was
1.376 / 1.568 ms for shuffled clusters, 1.348 / 1.549 ms when sorted
and 391.689 / 399.060 ms for uniform requests. The public control took
19.069 / 19.767 ms for uniform requests. For the duplicate pool the
interval included parity [0.981, 1.014]. Mixed batches raised the
expected error in 77.604 µs at the median. This is not a fallback time.

The M3 Max 16,384-request stress run added 9,984 rows. Across all five
sizes that is 49,920 checked rows. Median / p95 was 14.980 / 17.498 ms
for shuffled clusters, 14.462 / 17.002 ms for ordered clusters and
3,473.989 / 3,513.024 ms for scattered ranks. The latter took 313.785 /
320.703 ms with the public control. Strict rejection took 1.204 ms at
the median. CPU load varied as other development checks ran. Each method
used one worker. These are not 1,024-item memory results or evidence
for another host.

## Hosted five-size sparse study · 43f5726

[Linux x86-64 and macOS arm64](https://github.com/RobLe3/lulzprime/actions/runs/52178617303)
both completed all five sizes on CPython 3.12. Each job checked 49,920
timing records, including strict rejection. Verified 70 distinct summary
conditions per platform (two splits, seven workloads, five sizes).
These are the paired public primesieve / installed sparse10 holdout ratios
with 95% intervals. Values below one favor the public control.

| Host | Size | Shuffled | Ordered | Uniform |
|---|---:|---:|---:|---:|
| Linux | 1 | 0.052 [0.050, 0.054] | 0.051 [0.050, 0.053] | 0.050 [0.049, 0.051] |
| Linux | 32 | 0.702 [0.685, 0.723] | 0.647 [0.633, 0.667] | 0.050 [0.049, 0.050] |
| Linux | 256 | 4.794 [4.743, 4.831] | 3.527 [3.491, 3.585] | 0.050 [0.050, 0.050] |
| Linux | 1,024 | 15.668 [15.439, 15.850] | 9.865 [9.773, 9.900] | 0.052 [0.052, 0.052] |
| Linux | 16,384 | 23.019 [22.772, 24.079] | 13.751 [13.635, 14.511] | 0.097 [0.097, 0.097] |
| macOS | 1 | 0.064 [0.055, 0.074] | 0.089 [0.080, 0.098] | 0.047 [0.044, 0.048] |
| macOS | 32 | 0.636 [0.606, 0.679] | 0.553 [0.506, 0.586] | 0.045 [0.041, 0.048] |
| macOS | 256 | 6.019 [5.672, 6.370] | 4.143 [3.905, 4.392] | 0.061 [0.059, 0.065] |
| macOS | 1,024 | 13.245 [12.981, 13.785] | 8.106 [7.890, 8.278] | 0.051 [0.049, 0.052] |
| macOS | 16,384 | 18.296 [17.704, 19.042] | 11.173 [10.939, 11.437] | 0.091 [0.090, 0.092] |

Intervals rounded to three decimals can have identical printed endpoints.
Both hosts and the M3 Max show the same crossover between the tested
32- and 256-rank local batches. The public waypoint loop wins on every
uniform size. No universal crossover or native companion follows.
