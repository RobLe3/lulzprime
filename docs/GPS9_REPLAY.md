# GPS9 replay · 27–28 December 2026

**Finding:** reuse, not splitting the list, is the useful idea to test.
On a Mac the immediate policy lost on the mixed workload even though
the archived Linux result favored it. Test admission separately on the
installed Python implementation. This is not a release benchmark.

## What was verified

See the [standing goal](GOAL_1_1.md) for the ZIP hash and baseline.
SHA-256 identities from the verified manifest:

| Input | SHA-256 |
|---|---|
| gps-1024.bin | `ce189b02501a4a90b58f892ded0fe973e9fde28acc20747ce99b3672a6eded9f` |
| gps-33554.bin | `f016b9281e82ec2f4cf6d7ccbb2b7344e5bebd58df2a267de937dbfed66a7456` |
| coarse.bin | `b9d6ee01e9d71e13eb4b93affa4c292880cfdf713ac6a4701d330a8a1e210932` |
| odd.bin | `34af6815c90f3fa80fd3abf2b2eabf6c2812e133095db5226e9f35137d953ea8` |

- Preserved the ZIP. Checked exact file inventory, paths, types, sizes
  and all 99 contents before and after scratch extraction. The 423 regular
  files in the bundled upstream source archive matched the separate
  primecount 9.1 checkout at 3933e97981319503b62d86cce3ebe8127fda0c21.
- Ran the supplied Python summary and both example programs, then
  check_zoom.py in a copy. Both recalculated result tables matched the
  originals. All 8,320 recorded two-level requests passed.
- Native smoke on macOS and Linux arm64: eight maps, 812 sampled
  boundary and random lookups, lower-only, nearest, public iterator and
  primecount agreement. Missing rank 0 and the first out-of-domain rank
  rejected. The checks walked every marker for order and parity, not
  independent primality and rank proof of every marker.
- Linux arm64 regenerated all eight maps and both split lists with three
  build workers. All ten regenerated files matched the original bytes.
  Shard boundaries use primecount and each stream checks overlap. The
  widest rebuild took 194.286 s there. Do not compare it directly with
  the archive's eight-worker time.
- Both fresh replays matched the archived rank and answer files byte for
  byte: 31,744 initial, 1,536 tuning holdout, 18,432 final single-map and
  8,320 dual requests, **60,032 rows per replay**. Checked method order
  and counters against the original timing files. These are replayed
  rows, not necessarily distinct ranks or an exhaustive test of 100B.

## Native results

Single-map elapsed time divided by the named alternative, paired by
group. Values above 1 favor the alternative. Each dual condition resets
the direct-mapped cache for 65 groups of 32 distinct ranks. The paired
95% intervals resample groups 4,000 times. All methods use the same
4,554,488,833-rank domain. No Python batch result enters this table.

| Workload / admission | Archived Linux x86-64 | Fresh Linux arm64 [95%] | Fresh macOS arm64 [95%] |
|---|---:|---:|---:|
| Cluster / immediate | 16.03 | 14.63 [9.51, 16.43] | 10.42 [6.74, 11.30] |
| Cluster / second | 10.02 | 8.31 [5.29, 8.89] | 6.72 [4.71, 7.04] |
| Four / immediate | 4.46 | 4.01 [3.79, 4.22] | 2.36 [2.22, 2.50] |
| Four / second | 2.64 | 2.35 [2.25, 2.49] | 1.68 [1.62, 1.75] |
| Mixed / immediate | 1.36 | 1.25 [1.16, 1.28] | 0.72 [0.70, 0.75] |
| Mixed / second | 1.58 | 1.45 [1.34, 1.52] | 1.22 [1.17, 1.29] |
| Uniform / immediate | 0.74 | 0.72 [0.71, 0.72] | 0.40 [0.39, 0.40] |
| Uniform / second | 0.96 | 0.93 [0.92, 0.94] | 0.77 [0.74, 0.79] |

For interleaving, every paired interval included 1 on Linux arm64.
On macOS cluster timing slightly favored the single list: 0.980
[0.961, 0.997]. Every one of the 4,447,744 interleaved markers matched
the original list. No reason to ship a second fixed-list layout.

Immediate mode yielded 1,987 hits from 93 builds for clustered ranks,
but zero hits from 2,080 uniform builds on each replay. Second visit
avoided all uniform builds and still lost to the single, denser map.
The sparse first visit still has a longer search. Mixed here means
nearby plus dispersed valid ranks, not coverage errors.

The separate 33,554-spacing single map occupied 8,999,330 bytes. On
1,024 full-range requests the median group time per answer was 473 µs
on macOS and 679 µs on Linux arm64. Paired primecount / navigator
ratios were 15.97 [15.41, 16.83] and 11.61 [11.38, 11.81]. The separate
64-request Python samples took 78.43 and 45.63 ms respectively at the
median. Do not compare these as matched language speeds.

## Reproduction and limits

Use fresh external scratch copies of the verified sources. Run the
four Python commands in the original prompt before modifying any copy.
On Linux run `bash replay.sh --smoke` then `JOBS=3 bash replay.sh --rebuild`.
The actual Linux runner was a network-disabled arm64 container on the
same M3 Max, Debian bookworm tools, CMake 3.31.6 and Ninja 1.11.1.4.
It is not a second physical host or native x86-64 confirmation.

For macOS, compile the supplied programs with C++17 and -O3 against
primecount 9.1 and primesieve 12.18. Use -DWIDE only for the 33,554
variants. The project [public control recipe](../benchmarks/results/public_controls.md)
builds the libraries. From a disposable scratch copy with a separate
read-only original at `$original`:

```sh
for driver in measure confirm final dual; do
  python3 -I "$checkout/experiments/gps9/recorded.py" "$original" "$driver"
done
```

Compile the resulting matched-*.cpp instead of the corresponding drivers,
using the same archive headers and library flags. For example, run
`./matched-final 1024 < matched-final-1024.in` and
`./matched-dual < matched-dual.in`. Repeat the measure and final drivers
for all eight spacings and confirm for 1,024, 4,096 and 33,554. Use
`python/replay.py STRIDE` after measure. Retain the original group counts
and work sizes. The adapter substitutes the archived measured ranks and
method order **before** timing. Generated warmups are not part of the
timed sets. Standard-library shuffling may otherwise differ. Compare the
output answers with the originals. Run query on each full-range final set
in a separate process and convert Darwin's peak bytes to KiB before
summarize.py. Keep raw results outside Git.

macOS did not use Linux CPU affinity. File caches were not flushed.
Concurrent development trials shared the host. Native comparisons are
within-run observations. No end-to-end startup, steady-state deployment,
cross-platform superiority or publication is implied.
