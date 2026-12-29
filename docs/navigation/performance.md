[Overview](../../.github/README.md) · [Guided search](guide.md#inspect-a-correction) · [Indexes](indexes.md) · [Scientific replay](research.md)

# When does a correction help?

For rank **190,527**, the guided method took **680.70 ms** on the Mac. Classic lookup took **651.00 ms**, and midpoint search took **454.83 ms**. Guided search made 24 counting calls, compared with 23 and 16. A more informed next guess can still mean more work.

## Same ranks, three search strategies

The study compared classic lookup in 1.1.0, midpoint correction (`steer=False`) and guided correction. None used an index. The figures below cover **48 previously studied ranks**, not a new random sample. Four rotations varied execution order. Cold means the first query after setup. Warm means a query after resolving rank 2,001. Neither includes installation or interpreter startup.

Each ratio is the median across ranks of the comparator time divided by the guided time, with a 95% bootstrap interval over ranks. A ratio above one favours guided lookup. It is not the ratio of two overall medians. The last column shows guided query latency in milliseconds, not batch throughput.

| Machine | Query | Classic / guided | Midpoint / guided | Guided median / p95 (ms) |
|---|---|---:|---:|---:|
| Mac | Cold | 2.686 [2.518, 2.882] | 1.973 [1.822, 2.025] | 86.68 / 372.74 |
| Mac | Warm | 2.679 [2.521, 2.875] | 1.982 [1.820, 2.023] | 86.65 / 376.01 |
| Linux | Cold | 2.672 [2.500, 2.806] | 1.955 [1.796, 2.002] | 109.54 / 451.06 |
| Linux | Warm | 2.679 [2.512, 2.872] | 1.945 [1.831, 2.006] | 108.38 / 455.51 |

- **Mac:** Apple M3 Max, macOS ARM64, CPython 3.12.8.
- **Linux:** x86-64, M7i-flex.large, CPython 3.12.13. One timed worker on a two-vCPU host with a 40% baseline per vCPU. The four cold classic-to-guided ratios ranged from 2.648 to 2.681. Compare methods within each host.

Three additional regression cases, ranks 28, 123,113 and 190,527, were tracked separately. The last also lost on Linux: 834.18 ms cold guided, 798.01 ms classic and 559.76 ms midpoint.

The midpoint control is the closer test of steering. The classic comparison also reflects differences in stopping and verification. Counting calls were instrumented. Native primecount and primesieve controls were faster in a separate small comparison on the Mac. These results neither establish a general speed advantage nor justify changing the classic default.

## Maps change the work

A batch of nearby ranks may share a single sieve interval. The same number of scattered requests can touch hundreds of intervals. For a one-off query, opening and verifying the file alone can outweigh the saving. Compare construction, verification, first lookup and repeated lookups separately on your own inputs. The table above measures none of these map costs.

Across **600 fresh reader trials** on the two platforms, the largest measured whole-process peaks were **22,855,680 bytes** on the Mac and **19,853,312 bytes** on Linux. Trials included verification, opening and covered batches of 1,024 requests. The 25,000,000-byte reader target does not bound construction, out-of-coverage computation, every Python environment or an application's own memory.

[File size](indexes.md#three-ways-to-store-useful-information) is a different constraint. The offset8 file alone uses 9,000,056 bytes, 56 bytes over a 9,000,000-byte map-plus-cache budget. Automatic caching is off.
