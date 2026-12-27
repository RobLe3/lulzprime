# C2 · single-worker bitmap pilot

27 December 2026. macOS arm64 M3 Max, CPython 3.12.8 installed 0.4.0.dev0
wheel. Put only offset8-v1.lpx and wheel32-v1.lpx in a fresh directory
outside Git, then run `python -I -B benchmarks/bitmap_study.py DIR`. Keep
the generated timing CSVs outside the checkout. The producer regenerates
the experimental wheel8 control, checks its pinned digest against the
revision 2 payload with a test header, and generates independent sieve
answers. Only the worker process handling this control registers it.

For each workload, 64 matched IDs plus 64 independent holdout IDs, 1,024
items per batch, six fresh processes per method, rotating order and reversing
adjacent pairs. All answers matched. Below are holdout medians in milliseconds
after taking the median of six trials per ID. The paired intervals use 2,000
bootstrap resamples of IDs. Disk cache was not flushed.

| Rank workload | offset8 | wheel32 | wheel8 | wheel8 / wheel32 time [95%] |
|---|---:|---:|---:|---:|
| Shuffled cluster | 0.247 | 2.091 | 1.896 | 0.907 [0.901, 0.911] |
| Uniform | 1.586 | 2.221 | 2.025 | 0.912 [0.907, 0.921] |
| Duplicates | 0.180 | 0.183 | 0.179 | 0.974 [0.970, 0.979] |

| Membership inputs | wheel32 | is_prime | is_prime / contains time [95%] |
|---|---:|---:|---:|
| Uniform integers | 1.600 | 0.934 | 0.585 [0.573, 0.602] |
| Uniform primes | 2.772 | 11.754 | 4.240 [4.213, 4.264] |

Peak RSS in bytes: offset8 18,923,520; wheel32 rank 19,218,432;
wheel8 19,169,280; wheel32 membership 18,857,984; is_prime 15,974,400.
The dedicated [memory check](../../docs/milestones.md) is separate.

Prefer offset8 for repeated rank lookups and wheel32 for a smaller file
with membership. The extra 3 MB directory of wheel8 improved selection on
this machine but did not beat offset8 for clusters or uniform requests.
Keep it experimental. Membership was faster on the prime-only workload,
not on uniform integers. Do not extrapolate to other sizes or platforms.

## Expanded installed study · 0.5.0.dev0

Use a fresh output directory with verified offset8 and wheel32 files for
each size. With the installed wheel's interpreter run
`python -I -B benchmarks/bitmap_study.py DIR SIZE`, for 1, 32, 256, 1,024
and 16,384 (pass digits without separators). The default remains 1,024.
The initial pilot's 1,024-item seeds are retained. The expanded run adds
ordered clusters, edge hits and batches with out-of-coverage ranks. Mixed
cases time strict rejection, not successful fallback. Use
[the separate controls](rank_study.md) for the observed cost of a real
classic miss.

The producer runs separately from the launcher and verifies the experimental
wheel8 payload. Every condition has 64 study IDs and 64 holdout IDs. The five
methods rotate across six fresh interpreters each, reversing adjacent rounds.
Membership uses scalar calls on the same integer arrays; rank lookup uses
scalar calls for size 1 and complete batch calls otherwise. The runner reports
warm median and p95 latency, throughput for successful calls, paired 95%
resampling intervals and process peaks. No disk-cache flush or parallel
dispatch. Retain the CSV files outside Git. Repeating the original size
is a regression check, not an additional independent holdout.

M3 Max, CPython 3.12.8 wheel at e1d8afe, 27 December 2026. All 84,480
timed records (150 worker processes) passed the expected-answer or
strict-rejection checks. Selected holdout time ratios below compare the
first method with the second. Below 1 favours the first. Intervals use
the same 2,000 paired resamples per condition as the pilot.

| Size | Cluster offset8 / wheel32 | Uniform wheel8 / wheel32 | Random integers is_prime / contains | Primes is_prime / contains |
|---:|---:|---:|---:|---:|
| 1 | 0.858 [0.842, 0.871] | 0.952 [0.935, 0.974] | 0.157 [0.143, 0.185] | 4.401 [4.225, 4.471] |
| 32 | 0.179 [0.176, 0.180] | 0.923 [0.919, 0.930] | 0.510 [0.439, 0.653] | 4.252 [4.206, 4.267] |
| 256 | 0.125 [0.124, 0.126] | 0.941 [0.937, 0.948] | 0.568 [0.536, 0.615] | 4.245 [4.231, 4.277] |
| 1,024 | 0.116 [0.116, 0.117] | 0.921 [0.916, 0.924] | 0.586 [0.570, 0.602] | 4.258 [4.237, 4.276] |
| 16,384 | 0.119 [0.119, 0.119] | 0.906 [0.902, 0.913] | 0.606 [0.600, 0.613] | 4.371 [4.352, 4.391] |

The largest peak through 1,024 requests was 19,447,808 bytes. At 16,384,
the experimental wheel8 control reached 25,378,816 bytes. Keep it out of
the runtime. The 16,384 stress result does not change the separate
1,024-item memory criterion.

## Linux repeat

[Run 52177632581](https://github.com/RobLe3/lulzprime/actions/runs/52177632581)
on Linux x86-64, CPython 3.12 at e34d746, completed all five sizes
without mismatches. Selected paired holdout ratios below report the same
time comparisons as the M3 Max table. The job summary logs include the
individual medians, p95, throughput and confidence intervals.

| Size | Cluster offset8 / wheel32 | Uniform wheel8 / wheel32 | Random integers is_prime / contains | Primes is_prime / contains |
|---:|---:|---:|---:|---:|
| 1 | 0.841 | 0.935 | 0.158 | 4.579 |
| 32 | 0.205 | 0.901 | 0.528 | 4.879 |
| 256 | 0.146 | 0.903 | 0.615 | 4.891 |
| 1,024 | 0.139 | 0.897 | 0.639 | 4.900 |
| 16,384 | 0.141 | 0.898 | 0.640 | 4.895 |

On both architectures the results depend on the input distribution.
Do not install a bitmap solely to speed up tests of uniform random
integers. A bounded membership domain and a smaller stored profile are
separate benefits.

## Hosted macOS arm64 repeat

The macOS job of the same run at e34d746 completed all five sizes without
a mismatch. At 1,024 requests the paired ratios were 0.114 for clustered
offset8 / wheel32 ranks and 0.916 for uniform wheel8 / wheel32 ranks.
The is_prime / contains ratio was 0.572 for random integers and 4.491
for primes. The direction agrees with the separate M3 Max and Linux
results. Keep wheel8 experimental. The comparison does not certify
installation on every Python version.
