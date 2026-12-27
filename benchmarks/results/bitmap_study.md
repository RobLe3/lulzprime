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
