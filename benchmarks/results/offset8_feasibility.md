# Offset8 memory feasibility · 27 December 2026

**Decision for the next experiment:** keep the 8M-rank fixture and prototype a bounded positional reader. Do not select a default reader on these results alone. On the M3 Max, positional reads stayed under 25 MB in all six trials on each interpreter. They also cost about four to five times as much per batch as keeping the payload in memory. The full in-memory load and read-only mapping both exceeded the target in every trial.

## Measurement

The [runner](../bench_index_memory.py) imported the installed 0.2.1.dev0 wheel, streamed SHA-256 and CRC checks over the same file descriptor, opened one representation, made one lookup, and decoded the same 1,024 widely spaced ranks. It checked the ordered answers against a digest derived from a separate sieve through 141,650,939. A damaged copy with a recalculated CRC failed the digest check. Each interpreter ran all six orderings of three methods, each in a fresh process. The OS file cache was not cleared.

Each cell is **maximum whole-process RSS in decimal MB / median time in milliseconds for one 1,024-rank batch**. Batch time excludes opening, validation, first hit, input construction and the answer check. Memory includes import through the completed output list. These are exploratory measurements on macOS arm64, not timings of an installed index API.

| CPython | Full bytes | Read-only mmap | Positional reads | Positional runs <25 MB | Smallest margin (bytes) |
|---|---:|---:|---:|---:|---:|
| 3.10.22 | 28.23 / 0.296 | 28.26 / 0.703 | 19.19 / 1.184 | 6/6 | 5,814,336 |
| 3.11.15 | 30.74 / 0.207 | 30.74 / 0.497 | 21.74 / 0.979 | 6/6 | 3,258,432 |
| 3.12.8 | 29.43 / 0.274 | 29.41 / 0.609 | 20.59 / 1.113 | 6/6 | 4,405,312 |
| 3.13.13 | 32.37 / 0.280 | 32.13 / 0.659 | 23.40 / 1.161 | 6/6 | 1,603,648 |

Median verification alone took 4.13–4.24 ms across these interpreters. All 72 output lists matched the reference. The same 1,024 ranks were reused, so this is not 73,728 distinct test cases. The preliminary source-tree comparison of eager versus deferred process-pool imports was separate: on 3.12.8, the positional reader's maximum fell from 25,427,968 to 21,282,816 bytes. The two source variants ran in a fixed order, so treat that comparison as diagnostic. No classic algorithm changed.

## Supplemental Linux arm64 check

With the same wheel and runner in offline Linux arm64 containers, the positional reader passed 6/6 on CPython 3.12.13 (maximum 23,846,912 bytes) and 6/6 on 3.14.6 (24,805,376 bytes). On the latter, only 194,624 bytes remained. The two other methods passed 0/6 each on each interpreter. These are not x86-64 results, and that narrow margin may vanish with production validation.

## Remaining questions

1. Repeat on native Linux x86-64. Keep interpreter, package, CPU budget and OS cache state visible.
2. Compare the public, validated implementation with the old gap reader and classic resolution on identical feasible inputs, including clusters and independent holdouts. This experiment measures neither a speed advantage over the gap reader nor actual fallback cost.
3. Check what remains of the smallest margin after public argument validation, handle lifetime management and mixed requests. Avoid full copies of the table. Reject incompatible or altered files; define file replacement and mutation semantics before shipping a reader.
4. Retain the classic path if the proposed index does not justify its installation, memory and latency costs.

See [replay instructions](../README.md#b0-offset8-reader-experiment). No table or raw dump is tracked.

## Follow-up: should the reader cache pages?

**Do not enable a fixed page cache for every query.** In a separate macOS experiment, locality determined the result. For 1,024 requests drawn within a window of 4,096 ranks, a 16-page cache improved throughput by 2.90–3.86× relative to uncached positional reads across the four CPython builds. With uniform ranks it delivered only 0.65–0.73× the throughput. A 64-page cache helped duplicates, but only 4/6 processes per workload on 3.13 stayed under the limit when package bytecode had not been generated. A repeat with bytecode present passed 6/6 in each workload. Record the import state rather than treating the better run as decisive.

### Holdout

The [cache runner](../bench_index_cache.py) generated new inputs from separate seeds. It used 64 matched batches of 1,024 ranks per workload and all six method orderings in fresh processes. All methods returned the expected ordered values from the separate reference sieve. Each timing includes classification and lookup, not generating inputs, opening the handle or checking outputs.

- **Cluster:** sample 1,024 distinct ranks within a randomly placed window of 8,192 ranks.
- **Duplicates:** shuffle 32 different ranks, each occurring 32 times.
- **Uniform:** sample 1,024 distinct ranks across the full index.
- **Mixed stress case:** a repetitive first half followed by 512 widely distributed requests. This is not a representative workload estimate.

The selective policy uses up to 16 pages of 4 KiB for tightly grouped ranks. Otherwise, when the first 64 requests include at most 40 distinct ranks, it remembers up to 64 decoded answers for this batch only. Other requests use plain positional reads. These thresholds describe the experiment, not public settings.

For each batch ID, take the median elapsed time over six processes per method. The table gives the median of 64 paired ratios (uncached time / selective time) and the central 95% resampling interval from 5,000 draws of 64 paired IDs with replacement, seed 222. A number above 1 favours the selective policy. The intervals describe these batches, not different machines.

| CPython | Cluster | Duplicates | Uniform | Mixed stress | Selective maximum RSS |
|---|---:|---:|---:|---:|---:|
| 3.10 | 2.82 [2.81, 2.83] | 11.37 [11.28, 11.51] | 0.985 [0.980, 0.989] | 1.62 [1.62, 1.63] | 20,611,072 B |
| 3.11 | 3.73 [3.71, 3.75] | 11.41 [11.25, 11.49] | 0.987 [0.981, 0.995] | 1.58 [1.57, 1.59] | 23,134,208 B |
| 3.12 | 2.71 [2.68, 2.72] | 10.33 [10.26, 10.43] | 0.988 [0.974, 0.993] | 1.58 [1.57, 1.60] | 21,889,024 B |
| 3.13 | 3.12 [3.07, 3.14] | 11.35 [11.23, 11.53] | 1.001 [0.993, 1.014] | 1.64 [1.62, 1.65] | 24,920,064 B |

In every interpreter/workload pair, both selective and uncached methods stayed below 25 MB in 6/6 processes. The fixed 16-page control stayed below in 5/6 clustered and 5/6 uniform processes on 3.13, and 6/6 elsewhere. On 3.13 the selective policy had only **79,936 bytes** to spare in the worst run. Memory varies across launches. This is not enough evidence to promise an installed reader under budget.

On 3.12, median batch times (uncached / fixed 16 pages / selective) were 0.982 / 0.350 / 0.364 ms for clusters, 1.003 / 1.340 / 0.097 ms for duplicates, 1.085 / 1.628 / 1.105 ms for uniform inputs, and 1.075 / 1.551 / 0.677 ms for mixed inputs. Uniform traffic therefore remains a small but measurable trade-off. Keep uncached reads as the comparison and do not assume one policy wins for everyone.

## Linux replay and measurement control · B0

[Run 52172028993](https://github.com/RobLe3/lulzprime/actions/runs/52172028993)
at 67cdb6b reproduced the LPB1 digest and checked all timed answers on native
Linux x86-64. In the single-batch comparison, positional reads passed 6/6
on each of CPython 3.10–3.14 (maximum peaks in order: 17,539,072; 18,796,544;
19,566,592; 19,714,048; 20,025,344 bytes). Both bytes and mapping failed
6/6 in every configuration. The positional median for 1,024 requests ranged
from 1.008 to 2.380 ms. These are control measurements, not public API claims.

Do **not** use that run's cache trial peaks to choose a policy. Every selective
workload on a given runner had exactly the same high floor (141–145 MB).
The launcher had itself generated the full reference sieve before spawning
workers. Move that work into a separate process and check corpus lengths.
A local repeat on CPython 3.12.8 arm64 with the new launcher checked all
18 single-batch trials and 8,064 cache trial batches using
`python benchmarks/replay_offset8.py`. Recheck Linux before crediting the
cache memory results.

[Corrected replay 52173201372](https://github.com/RobLe3/lulzprime/actions/runs/52173201372)
at ef97124 passed all five native Linux x86-64 jobs. Each interpreter checked
the LPB1 identity, 18 single-batch trials and 8,064 cache trial batches. The
table reports the maximum of six independent memory runs and the worst
selective maximum across four holdouts. Every positional and selective
condition below passed 6/6; eager and mapped controls each passed 0/6.

| CPython | Positional peak (bytes) | Selective peak (bytes) | Positional median (ms/1,024) |
|---|---:|---:|---:|
| 3.10 | 17,530,880 | 17,920,000 | 1.221 |
| 3.11 | 18,784,256 | 19,066,880 | 1.453 |
| 3.12 | 19,767,296 | 20,164,608 | 0.981 |
| 3.13 | 19,525,632 | 19,685,376 | 1.205 |
| 3.14 | 20,013,056 | 20,430,848 | 1.133 |

This resolves B0. Start with positional reads and batch-local duplicate
reuse. Do not promise that the public handle, verification or new package
has the same memory footprint. Measure them separately.
