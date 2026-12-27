# Installed 0.3.0.dev0 rank study · B5

The M3 Max result depends on the requests. For 1,024 nearby ranks in
shuffled order the verified reader beat the previous in-memory gap algorithm.
For 1,024 ranks spread across the table the gap algorithm was faster. Do not
transfer the research fixture's uniform speedup to the production API.

## Design

From the checkout run the installed interpreter with a **new** work directory
outside Git, retaining the CSV files there. Use absolute paths.

```sh
"$py" -I -B benchmarks/rank_study.py "$work" "$file"
"$py" -I benchmarks/replay_requests.py "$archive" "$file" offset8
```

The [runner](../rank_study.py) builds controls, inputs and reference answers
in a separate process. It uses a full numerical sieve, 64 fixed batch IDs plus
64 independent holdout IDs per workload and size, one worker at a time,
six fresh processes per method, rotating the order and reversing adjacent
pairs. All warm calls receive lists, including duplicates. Size 1 uses the
scalar API. The timer includes result construction and excludes checking.
The control for gap128 implements the earlier two-sided 128-rank gap sum
using an in-memory anchor array and bytes. Dense is an unchecked array
upper bound. Both controls skip digest verification and use scalar list
comprehensions for batches. Their memory cost is not the reader budget.

Use ranks 1–32 at sizes 1 and 32 only for the slow classic control. A single
classic rank 8,000,001 took 34.6 s in the preliminary run. The mixed timed
cases measure **strict rejection**, never successful resolution throughput.
Earlier summaries at 3e28181 also printed a rate in this column for rejected
requests. Disregard those ten rates. The revised reporter leaves them blank
and rejects missing or duplicate cold trials before computing break-even.
See the [real duplicate miss sample](classic_misses.md) and the separate
[public controls](public_controls.md). No parallel dispatch or native code
is enabled in the Python reader.

For each matched ID, take the median of six trials. Report the median,
nearest-rank p95 and requests per second at median latency. Ratio is the
median of per-ID control / reader times. The 95% interval resamples 64 IDs
with replacement 2,000 times using fixed seeds. An interval wholly above
one favours the reader. Charge the full mean verified open cost against
positive mean savings per request, rounding up. A dash means no positive
saving. The OS page cache is uncontrolled, not flushed. Fresh interpreter
does not imply cold disk.

## Local development run

27 December 2026, macOS 27.3 arm64, M3 Max, CPython 3.12.8 wheel at
77f003c. No incorrect results or silent misses. The original archive corpus
matched on 113,743 covered ranks and correctly rejected 17,329 others.
The first matched run had median open including verification 7.359 ms
and median first rank-10 call 11.625 µs. Holdout results below compare
1,024-item batches against gap128.

| Requests | Median µs | p95 µs | Requests/s | Gap / reader [95%] | Break-even requests |
|---|---:|---:|---:|---:|---:|
| Ordered cluster | 251 | 257 | 4,080,531 | 1.81 [1.79, 1.82] | 37,169 |
| Shuffled cluster | 251 | 255 | 4,085,280 | 1.84 [1.83, 1.86] | 35,722 |
| Uniform | 1,642 | 1,699 | 623,626 | 0.310 [0.307, 0.315] | — |
| Duplicates | 180 | 187 | 5,691,529 | 2.58 [2.57, 2.61] | 26,414 |
| Edges | 170 | 176 | 6,017,998 | 2.18 [2.16, 2.21] | 37,767 |

For a scalar rank in 1–32 the classic / reader ratio was 3.52 [2.47, 4.20],
with an estimated break-even of 627 requests. For batches of 32 on this same
narrow range it was 20.71 [19.87, 22.13], break-even 1,136 requests.
These estimates do not apply to other distributions. A separate mixed call
with ranks 8,000,000; 8,000,001; 1; 8,000,001 returned 141,650,939;
141,650,963; 2; 141,650,963 in 30.0 s, peak 20,135,936 bytes.
That is one observation, not an interval.

Large-batch stress processes including input and answer buffers peaked at
27,099,136 bytes for the reader, 37,666,816 for gap128 and 85,393,408 for
dense. **Do not extend the 25 MB claim to 16,384 requests.** The separate
[installed-memory probes](../../docs/milestones.md) stop at 1,024.

## Native Linux x86-64

All five Linux jobs in [run 52174623364](https://github.com/RobLe3/lulzprime/actions/runs/52174623364)
completed without mismatches at 3e28181. Each 1,024-request holdout favoured
the direct reader for nearby shuffled ranks and the gap control for uniform
ranks. These are paired gap / reader time ratios, with 95% intervals.

| CPython | Shuffled cluster | Uniform |
|---|---:|---:|
| 3.10 | 1.745 [1.737, 1.748] | 0.261 [0.259, 0.263] |
| 3.11 | 1.712 [1.703, 1.720] | 0.212 [0.211, 0.213] |
| 3.12 | 1.801 [1.794, 1.807] | 0.377 [0.375, 0.378] |
| 3.13 | 1.445 [1.440, 1.450] | 0.224 [0.223, 0.225] |
| 3.14 | 1.480 [1.473, 1.485] | 0.213 [0.213, 0.214] |

## M3 Max repeat · installed core 0.5.0.dev1

27 December 2026. Repeated the full study using the driver at 285c9e7,
the data file from the e3dc666 rebuild and the five previously tested
development wheels' installation environments. One sparse stress process
was active separately. The study compared one worker per method. No
absolute latency comparison to an idle host is implied.

All five runs returned 67,584 checked timing records each. Each summary
contained 234 rows, including ten rejection cases with no throughput
value. For 1,024 requests the paired gap128 / offset8 holdout ratios and
estimated break-even counts were:

| CPython | Shuffled cluster [95%] | Break-even requests | Uniform [95%] |
|---|---:|---:|---:|
| 3.10.22 | 1.483 [1.469, 1.490] | 57,348 | 0.261 [0.260, 0.263] |
| 3.11.15 | 1.784 [1.777, 1.792] | 34,977 | 0.252 [0.251, 0.255] |
| 3.12.8 | 1.858 [1.851, 1.864] | 36,018 | 0.304 [0.301, 0.308] |
| 3.13.13 | 1.565 [1.556, 1.573] | 38,710 | 0.267 [0.262, 0.272] |
| 3.14.4 | 1.610 [1.601, 1.616] | 45,545 | 0.229 [0.228, 0.231] |

No positive uniform saving was measured on any of the five interpreters.
The estimated thresholds are specific to repeated shuffled clusters and
the preloaded gap baseline. They are not dispatch rules.

## Hosted macOS arm64 · 3e28181

The remaining macOS job passed on the third attempt after earlier
capacity cancellations. [All 10 jobs](https://github.com/RobLe3/lulzprime/actions/runs/52174623364)
finished successfully. The five macOS jobs also favor offset8 on clustered
ranks and gap128 on scattered ranks. These are the paired gap128 / offset8
holdout ratios for 1,024 requests. The hosted Mac is not the M3 Max test.

| CPython | Shuffled cluster [95%] | Uniform [95%] |
|---|---:|---:|
| 3.10 | 1.331 [1.313, 1.351] | 0.257 [0.251, 0.266] |
| 3.11 | 1.754 [1.677, 1.870] | 0.315 [0.298, 0.342] |
| 3.12 | 1.575 [1.570, 1.585] | 0.271 [0.269, 0.273] |
| 3.13 | 1.459 [1.343, 1.527] | 0.252 [0.239, 0.262] |
| 3.14 | 1.592 [1.576, 1.617] | 0.267 [0.264, 0.270] |
