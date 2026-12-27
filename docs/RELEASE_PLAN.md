# LULZprime: from 0.2.0 to a stable Python release

**Proposal · 27 December 2026 · baseline `d211df4` (0.2.0)**

**Execution:** Follow the [standing goal through 1.0.0](GOAL.md) and [local verification](milestones.md). Findings below describe the pre-patch baseline unless stated otherwise.

## Goal

Give Python callers two dependable ways to get the exact nth prime. Existing programs keep using `resolve(n)` without installing data or changing code. Programs that repeatedly request ranks 1 through 8,000,000 can explicitly open a verified local index and reuse it. Both paths return the exact prime or a clear error. Neither substitutes an estimate or a simulated value.

**First milestone: 0.2.1.** Make the documented backend switch work after import and prove it in clean installations. **First feature: 0.3.0.** Make repeated lookup faster than the previous gap index, with a measured cost to open the table. Test memory feasibility before freezing the format. On this M3 Max, the Python process was already near the proposed limit before the table loaded.

Keep the core pure Python and standard-library only. Preserve the classic forecast, count and correction path for ordinary calls. Keep the Optimus Markov Prime Conjecture (OMPC) simulator separate. Reading previously computed answers does not establish faster prime generation or validate the statistical model.

## Why this order

| Evidence | Decision |
|---|---|
| Local source: all 258 tests passed. At x = 250,000, disabling Meissel or raising its threshold to 500,000 still called the Meissel branch. All three configurations returned 22,044. | Test the route as well as the value. The documented rollback can fail without changing the answer. |
| Archive `evidence/trace.txt`: one resolution at rank 1,000,000 spent over 99.9% of its time in 26 prime counts. Three identical ranks triggered three resolver calls despite count caching. | Avoid counts altogether on covered ranks. Deduplicate misses in the new indexed batch API. Leave classic batch behaviour alone in the patch. |
| Archive `compressed/results/summary.txt`: on Linux x86-64, warm Python `offset8` was 2.27× faster than summing gaps on shuffled requests and 1.82× on uniform requests. Peak process memory was 23,461,888 bytes. A full array was faster but peaked at 46,530,560 bytes. | Start with direct decoding. Keep gaps and the full array as controls. The Linux result leaves only 1,538,112 bytes below the proposed limit. |
| Separate `compressed/results/versus.txt` comparison: median load 9.93 ms. Estimated break-even against primecount 9.1 through ctypes was 314 shuffled or 174 uniform requests. | Offer prebuilt data and reuse a handle. These are not thresholds against classic LULZprime. Do not hard-code an automatic switch. |

The archive baseline matches this checkout. All 119 files in its top-level SHA-256 manifest matched, with no extra entries except the manifest. This checks internal consistency, not publisher identity. A separate local odd-number sieve agreed with the supplied `offset8` data through rank 8,000,000, accounting for the special case for 2. The last prime was 141,650,939. This checks the fixture, not a future installed reader or builder. The archived Linux timing and native studies were not rerun here.

### M3 Max: measure the process, not just the table

Local exploratory check: macOS arm64, CPython 3.12.8, source package and archived reader. Six fresh processes per layout, alternating which ran first. Each streamed a SHA-256 check, opened one table with the prototype's CRC check and collected 1,024 scalar lookup results in a list. The first and last answers were checked. Values below are peak resident set size (RSS), in decimal MB.

| Stage | Minimum–maximum | Runs below 25,000,000 bytes |
|---|---:|---:|
| Core imported, before reader and hashing imports | 21.66–21.94 MB | 12/12 |
| Reader and hashing imported, file digest checked, index not yet open | 24.97–25.41 MB | 1/12 |
| After lookup list, `offset8` | 34.06–34.47 MB | 0/6 |
| After lookup list, `wheel32` | 30.75–31.16 MB | 0/6 |

The Linux worker used a different interpreter build, a wheel, different requests and CRC without the additional digest pass. This Mac check used source imports and a scalar loop, not the proposed installed batch API. It does not isolate a cause or rule out a better reader. It does show why switching to a smaller table alone is a poor first bet.

## 0.2.1 — repair the classic package (A1–A3)

**Before implementation:** [the startup guide](autostart.md) and [release checklist](../tools/release_checklist.md) expect `issues.md`, `todo.md` and `milestones.md` directly under `docs/`. They are absent at this commit. Establish current trackers or explicitly revise the process. Do not import the archived 0.1.2 issues as current work. Record the dispatch defect first.

The [Part 9 outlook](0.2.0/part_9.md#3-roadmap-outlook) assigns 0.3.0 to ultra-large ranks and simulation tools. Before beginning feature work, record a maintainer decision to adopt or amend revision 2 instead. Retain the former ideas as research questions rather than promising them alongside the index.

### Pull request 1: prove and repair dispatch

1. **A1, regression first.** In [test_pi.py](../tests/test_pi.py), wrap the real backends and observe the top-level route without reloading the module. Include working Meissel and segmented controls. Reproduce the two failing switches below. Restore settings after each test.
2. **A1, minimal fix.** In [pi.py](../src/lulzprime/pi.py), read `config.ENABLE_LEHMER_PI` and `config.LEHMER_PI_THRESHOLD` at dispatch rather than importing their values once. Keep the defaults and small-input priority. Correct the stale comments about a disabled backend and a five-million threshold.
3. **A2, compatibility.** Preserve signatures, one-based ranks, error types, zero-based batch error positions and seeded simulation. Keep `True → 2` and `False → ValueError` for rank lookup until an explicit compatibility change. In [test_resolve.py](../tests/test_resolve.py), exercise correction in both directions using controlled bracketing and observable calls instead of inspecting source strings. Keep this test on the classic path.

| Input to π(x), the count of primes up to x | Runtime settings | Required top-level route |
|---|---|---|
| 99,999 | Default, then a lower Meissel threshold | Simple sieve both times |
| 100,000; 100,001; 249,999 | Default | Segmented sieve |
| 250,000; 250,001 | Default | Meissel |
| 250,000 | Disable after import, then re-enable | Segmented, then Meissel |
| 250,000 | Raise threshold to 500,000, then restore 250,000 | Segmented, then Meissel |

At 250,000 every applicable row must return 22,044. The value of **the 250,000th prime** is a different question. Check both kinds of examples in the documentation.

### Pull request 2: test what users install (A3)

- Build from a clean checkout. The archive reports extra `__main__ 2.py` and `cli 2.py` in the tested wheel; neither appears in this source directory. Inspect a fresh wheel and a wheel built from the source distribution before assigning a cause. Check the module inventory, metadata and absence of bundled tables or runtime dependencies.
- [Current CI](../.github/workflows/ci.yml) tests editable source on Ubuntu with Python 3.10 and 3.11. Add clean wheel and source-distribution jobs. Run installed tests outside the checkout without `PYTHONPATH=src`, verify the imported path is inside the environment and exercise `python -m lulzprime --help`. Test ordinary use without network, index or native package.
- Reconcile the README, [Part 2](0.2.0/part_2.md), docstrings and release checklist with callable signatures. Remove unsupported auto-mode, parallel batch, range and blanket memory claims. Document serial count caching, measured workloads and rollback. Synchronize version metadata and changelog for the candidate.

**Exit:** preserve the coverage of all 258 baseline cases plus the new tests in all three install modes. Require passing route checks, CLI, package audit, formatting, lint, typing and the existing coverage gate. Attach the failing-before/passing-after route table and artifact inventories. No index or new backend in this patch. If a candidate regresses, hold it and document the limitation in 0.2.0.

## 0.3.0 — optional exact Python index (B1–B5)

### B0 — proposed addition: test memory feasibility first

Measure interpreter startup, core import, reader imports, digest verification, table open, first hit and a 1,024-result batch separately. Compare the current eager reader with two changes, one at a time:

1. Defer unused heavy imports. Measure the process-pool import in `pi.py` and eager package exports first. Recheck public imports, CLI and fallback before keeping any change.
2. Compare eager bytes with a read-only file-backed reader using bounded reads. Test a read-only mapping separately: touching or hashing every page can still raise peak RSS. Verify the same file that will be read, avoid a second full payload copy and never skip integrity checks to save memory.

Use identical batches and six fresh processes per candidate per target, rotating order. Require **6/6 peaks below 25,000,000 bytes and zero incorrect answers** for each claimed configuration. Do not subtract interpreter memory. If imports alone exceed the budget, fix the baseline first. If the full profile still misses, qualify a smaller named profile or label that combination experimental. Changing the budget requires a separate decision.

### Implementation order

| ID | Deliverable | Acceptance evidence |
|---|---|---|
| B1 | Architecture decision and versioned format. Treat the 16-byte `LPB1` header as a fixture. Specify byte order, signedness, counts, bounds, section lengths, recipe and supported reader versions. | Reject unknown versions, bad sizes and profile mismatches before allocation. Pin trusted release digests outside the supplied file. Test a modified file with a recomputed CRC. |
| B2 | Offline builder under `tools/`, independent verifier, small test vectors and a generated manifest. Stage and verify files before atomic replacement. | Two clean builds produce identical bytes and digests. Check all 8,000,000 ranks against a separate sieve. Reject bad parity, overflow, truncation, appended data, swapped records and unsupported partial blocks. |
| B3 | Explicit `PrimeIndex` in `src/lulzprime/index.py`, codec, public export, context manager and deterministic close. One read-only table per handle. | Importing or calling the classic API never downloads, builds or loads data. Test missing and damaged files, read-only media, close during use, repeated close, use after close and incompatible data. |
| B4 | Scalar and batch dispatch using the existing validators. Leave classic calls unchanged. | No forecast, global count, primality test or classic resolver on hits. Preserve order and duplicates without sorting hits. Test generators, empty input, huge integers, an invalid last element and mixed misses. |
| B5 | Optional versioned data wheel containing only `offset8`, or an equivalent verified local file. Document installation, limits, diagnostics, errors and removal. | Installed API passes correctness, memory and timing checks below. Test clean installations with and without data. Keep generated tables, the research ZIP and raw benchmark dumps out of Git per [repository rules](defaults.md#4-files-and-artifacts-that-must-never-be-committed). |

**Codec invariants.** The 9,000,000-byte payload has 250,000 signed 32-bit bases and 8,000,000 unsigned correction bytes. For rank n, take block and position j from `divmod(n - 1, 32)`. Encode 3 in the first slot and return 2 explicitly for rank 1. Use the minimum of `p - 18*j` as each base. The residual must be even and in 0…510 before halving. Decode with widened arithmetic as `base + 18*j + 2*correction`. Check first base −427, maximum correction 226 and ranks 1, 2, 31, 32, 33, 1,000,000, 7,999,999 and 8,000,000. Do not extrapolate byte fit to a larger range.

### Proposed behaviour, not available in 0.2.0

```python
from lulzprime import PrimeIndex, resolve

with PrimeIndex.open(profile="offset8", on_miss="raise") as primes:
    assert primes.resolve(1_000_000) == 15_485_863
    assert primes.resolve_many([10, 1, 10]) == [29, 2, 29]
    assert primes.resolve(8_000_000) == 141_650_939

assert resolve(10) == 29  # No index needed.
```

I recommend strict misses by default for a new handle so one unexpected rank cannot silently turn a fast batch into a long computation. Confirm this default in B1. With `on_miss="classic"`, only a valid rank above coverage may fall back. An invalid rank, failed open or corrupt table must raise.

Use a tiny fixture covering ranks 1–10. For `[10, 11, 1, 11, 12]`, classic fallback must receive **one batch** containing `[11, 12]` and the caller must receive `[29, 31, 2, 31, 37]`. In strict mode the call raises without fallback. With a final 0 appended, both modes must report invalid position 5 before doing any resolution.

## After 0.3.0: expand only the capabilities that pass

### 0.4.0 · C1–C2 after B5 — membership

Offer `wheel32` separately. Its Linux prototype used about 5.72 MB of data. Compare every bit and all 8M ranks with an independent sieve. Test 0, 1, 2, 3, 5, residue and directory boundaries and the final partial group. `contains(x)` covers integers 0…141,650,939; outside that interval raise, never report composite. Compare membership with `is_prime` on identical integers. Keep `wheel8` experimental until a measured advantage warrants the extra memory. Never load both layouts by default.

### 0.5.0 · D1 after C2 — wider coverage

Start with a sparse-only Python handle: exact anchors at rank 1, every 1,024 ranks thereafter and a final endpoint at 10M. Sieve bounded segments from the nearer anchor, choosing the lower on ties. Start just beyond the anchor; share work within repeated intervals and restore order. Check every interval count, both directions, hits, midpoint ties, stride 1, one-rank and partial final intervals. Compare with the public primesieve interface. Qualify combined handles separately.

**Optional D2:** try 100M only after D1. Rebuild and verify anchors and intervening intervals, then remeasure timings and whole-process memory. A small waypoint file is not a measurement of runtime memory.

### Optional 0.6.0 · E1–E4 after D1 — one native companion or none

The direct native pilot reached only 57–62% of single-worker throughput with four workers. The earlier sparse pilot reached 2.68–2.78×. These were different algorithms and Linux experiments. Start direct and bitmap calls with one worker. Prioritize sparse batches for parallel testing.

- **E1–E2:** freeze shared vectors, errors and formats. Compare equivalent C++ and Rust candidates on both targets. Report kernel, binding and installed calls separately, including list conversion. Exercise portable CPU paths, buffer lengths, checked arithmetic, exception translation, held lifetimes, cancellation, concurrent callers, shutdown and sanitizer builds.
- **E3:** require at least 2× installed Python throughput or verified coverage gain within budget. A speed-based C++ choice also needs ≥10% higher throughput than Rust on both shuffled and uniform requests on both targets, with paired 95% intervals excluding parity. Otherwise assess Rust against the same Python value target. If neither qualifies, stay with Python.
- **E4:** compare 1, 2, 4 and 8 workers where available. Enable extra workers only for measured sizes with ≥15% median throughput gain and ≤5% worse p95 latency versus one worker. Use disjoint outputs, private scratch space and no nested pools.

### 1.0 · F1 after D1 — stabilize the supported Python subset

Freeze only qualified profiles, errors, lifecycle, compatibility and deprecation policy. Publish a support matrix by OS, architecture, Python, profile and coverage. Exercise upgrades from 0.2.0, compatible old data, rejected versions, interrupted upgrade, downgrade and companion removal. Neither native code nor 100M coverage is required.

## How to qualify each candidate

- **Test like for like.** Target Linux x86-64 and macOS arm64 including M3 Max, CPython 3.10 through the newest supported version. Keep the original corpus for regression. For each workload and batch size, use 64 new fixed batch IDs plus a separate 64-batch holdout, six fresh processes per condition, rotating execution order. Use ordered and shuffled clusters, uniform draws, duplicates, boundary hits and mixed misses. Compare 1, 32, 256, 1,024 and 16,384 requests. If classic calls are impractical, predeclare a smaller shared rank range and report exclusions.
- **Measure complete calls.** Compare classic, gap, direct, bitmap, sparse, full array and public primecount where applicable. Match scalar with scalar and batch with batch at equal CPU budgets. Separate generation, package size, load and verification, first query, warm reuse and fallback. Report median and p95 batch latency, throughput, paired ratios with 95% resampling intervals by batch ID, OS cache state and peak RSS. For similar requests, divide load time by positive mean savings per query and round up. With no savings there is no break-even.
- **Pass each condition independently.** Require zero mismatches and zero silent data failures. Peak RSS must stay below 25,000,000 bytes through import, validation, one loaded index and a covered 1,024-item batch. Measure builder, large batches, misses and multi-worker modes separately. For a speed claim, require a paired interval wholly favouring the chosen method on each named workload and platform. Do not pool platforms or substitute prototype numbers.
- **Release and recovery.** Attach build identities, manifests, parity report, timing summary, reproduction steps and rollback test. Stage privately first. Preserve the last verified data file through migration. On mismatch, stop using that profile, explicitly restore the prior verified file or use the classic API, and rerun the failing case plus full parity before re-enabling. Disable a failed native companion independently. Keep publication and tagging separate from testing.

## Evidence and replay notes

Archive: `artifacts_architecture/LULZprime-Improvement-Plan.zip`, SHA-256 `283491cdb0ab942d7e202cb8dda9d79dd1a24461259f16109df9acec6db3695a`. Inside `LULZprime-Plan/`, use `00-Roadmap.pdf` and `01-Plan.md` for priorities, `02-Research.md` for experiment boundaries, `03-Qualification.md` for acceptance and `04-Backlog.csv` for dependencies. The native comparisons are in `offset-test/evidence/` and `evidence/`.

To repeat the local memory check on macOS, use the reviewed revision 2 files outside the checkout. From the extracted `compressed/` directory, run the following as a fresh `python3 -B -s -c` program with the absolute checkout `src/` as `PYTHONPATH`. Pass the profile and its hex digest from the verified manifest as the two arguments. Alternate `offset8` and `wheel32` first in successive pairs. The printed peaks are in bytes. This diagnostic reopens the fixture after hashing; it is not the proposed production integrity design.

```python
import sys, resource
def rss():
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
assert sys.platform == "darwin" and __debug__
start = rss()
import lulzprime
core = rss()
import hashlib, prime_index
reader = rss()
mode, digest = sys.argv[1:]
with open(prime_index.location(mode), "rb") as f:
    h = hashlib.sha256()
    for chunk in iter(lambda: f.read(65536), b""):
        h.update(chunk)
    del chunk
assert h.hexdigest() == digest
verified = rss()
idx = prime_index.open_index(mode)
loaded = rss()
ranks = [1 + (i*7919 % 8000000) for i in range(1024)]
ranks[-1] = 8000000
answers = [idx.resolve(n) for n in ranks]
assert (answers[0], answers[-1]) == (2, 141650939)
print(mode, start, core, reader, verified, loaded, rss())
```

**Next action:** Follow the [current queue](todo.md). The dispatch regressions and fix are recorded in [milestones](milestones.md).
