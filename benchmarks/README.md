# Benchmarks

Run qualification with an installed matching core and a new work directory
outside the checkout. The report pages specify the data and controls needed.
The earlier bench_* scripts are exploratory. They are not release gates.

| Question | Report and reproduction steps |
|---|---|
| What does construction cost compared with reader startup? | [Offline and installed costs](results/index_cost.md) |
| When does reusing an offset8 handle help? | [Paired rank study](results/rank_study.md) |
| How long can a real uncovered rank take? | [Explicit fallback sample](results/classic_misses.md) |
| When does wheel32 help with membership? | [Bitmap study](results/bitmap_study.md) |
| Can nearby sparse ranks share work? | [Public controls](results/public_controls.md) |
| Which installed processes fit the memory budget? | [Qualification ledger](../docs/QUALIFICATION.md) |

Keep raw data and artifacts outside Git. Record the revision, operating
system, architecture, interpreter, cache state, worker count and exact
inputs. Compare identical workloads. Report errors, median and p95
latency, throughput, paired uncertainty and peak whole-process RSS.
Analyze each condition separately. See [the shared rules](../docs/GOAL.md#shared-qualification-rules).
Strict rejection of a miss is not successful fallback.

## B0: offset8 reader experiment

With a local test installation of the package and the uncompressed revision 2
fixture outside Git, run:

```bash
python -B -s benchmarks/bench_index_memory.py /path/to/offset8.bin
```

The runner launches six fresh processes per method, one for each order of the
three methods. It verifies the file against the fixed fixture digest and CRC,
then checks the 1,024 ordered answers against a digest derived from an independent
sieve. The process peaks through the batch are in bytes; the last three columns
are durations in nanoseconds. Compare the maximum **batch** peak against
25,000,000 bytes for each method and interpreter independently.

The workload spans block and coverage boundaries plus deterministic, widely
spaced ranks. It is not a random holdout or a benchmark of a released API.
The operating system file cache is not cleared. Keep the fixture unchanged
throughout each run and store raw CSV outside Git.

### Page cache and selective batch experiment

Run these separately, using a local wheel installation, and keep the raw CSV
outside the checkout. The controller builds an independent sieve in memory.
Its memory cost is not part of the measured worker budget.

```bash
python -B -s benchmarks/bench_index_cache.py /path/to/offset8.bin
python -B -s benchmarks/bench_index_cache.py /path/to/offset8.bin --holdout
```

The first invocation compares positional reads with 16 and 64 reusable 4 KiB
pages. The second uses separate seeds, wider clusters, and a mixed stress case.
It compares positional reads with a fixed 16-page cache and a selective policy.
The output contains one row per method, workload, trial and batch ID. Timing
includes selection and decoding, not file verification, input generation or
output checks. Peak RSS includes import and verification. Retain the Python
version, architecture and whether bytecode already existed with each result.

For a full B0 replay without access to the private ZIP, install the core
in a fresh environment and run `python -B -s benchmarks/replay_offset8.py`.
The controller rebuilds LPB1 from a sieve, rejects bytes that do not match
the reviewed SHA-256, and runs memory, cache and holdout trials. It writes
only temporary data. A successful process indicates complete, correct trials;
read the per-condition peak counts separately. A slow or over-budget control
does not invalidate the experiment. This is not a production reader test.

## 0.3.0 installed index

The [rank study](results/rank_study.md) specifies how to replay the original
requests and run matched warm timings. Use a disposable directory outside Git.
For the separate memory gate, install the core and data wheel in a new
environment and run the installed Python with
`-I -B benchmarks/installed_index.py offset8 /absolute/path/to/offset8-v1.lpx`.
The [study of LPB1](results/offset8_feasibility.md) is not a production gate.
