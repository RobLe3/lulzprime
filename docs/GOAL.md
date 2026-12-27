# LULZprime standing goal: deliver a verified 1.0.0 candidate

## Instruction for the next working session

Continue developing LULZprime from the current checkout through **1.0.0**, using revision 2 of `artifacts_architecture/LULZprime-Improvement-Plan.zip`. Implement, test, measure, package and document the features below. Do not stop at a plan, a passing patch, a prototype, a version bump or an intermediate release. The endpoint is a reproducible 1.0.0 candidate that a maintainer can install, verify, upgrade and roll back. Publication is a separate decision.

A user who installs only the core must still be able to resolve exact primes without precomputed data. A user who opts in must be able to reuse a verified local index for the first eight million primes, choose compact membership lookup, or navigate to ten million ranks with sparse waypoints. Keep the OMPC simulator and estimates separate from exact results. Evaluate larger coverage and native acceleration without making either a prerequisite for Python 1.0.

## How to continue

1. Read this file, [current tasks](todo.md), [open issues](issues.md), [verified milestones](milestones.md) and the relevant [release plan](RELEASE_PLAN.md) section. Follow [repository defaults](defaults.md) and [startup guidance](autostart.md). Check the branch, working tree and actual implementation before assuming a task is still open. Preserve uncommitted changes and the original archive. Do not reset a working tree to the ZIP baseline.
2. Select the earliest unfinished, unblocked deliverable. For each change, define an observable acceptance test, reproduce the problem or establish a reference, implement the smallest complete change, run focused checks and the full relevant suite, and record the result. Then select the next task **without waiting for a new prompt at each milestone**.
3. Treat dependencies as acceptance gates. If a target machine is unavailable, record the missing run precisely. Continue independent local work such as format drafts, fixtures, isolated prototypes, negative tests and benchmark tooling. Keep future changes separable from the patch candidate. Do not accept a dependent milestone, freeze an unverified design or claim platform support early.
4. Ask for a decision only where the work actually requires it. Continue other safe work while an answer is pending. Stop only when the goal is met, the user pauses work, or all remaining useful work requires access, authorization or a material decision. When a session ends, leave the next executable task and its acceptance test in [todo.md](todo.md).
5. Push verified milestones to the project GitHub repository under the rules below. Do not spend money, change services, weaken permissions or relax acceptance criteria to make a milestone pass. Never put full tables, wheels, the ZIP or raw benchmark dumps in Git. Preserve the last verified code and data through migrations.

## GitHub milestone policy

- When a coherent milestone passes its applicable tests, commit the reviewed files with the backlog ID, target version and evidence. Push the versioned development branch to `RobLe3/lulzprime`. This includes reviewable, tested increments that need GitHub CI to finish platform qualification. Distinguish such milestones from finished releases. Do not push every edit or every dashboard.
- Reuse the active branch for related fixes. Start a new versioned branch for the next distinct milestone (for example `fix/0.2.1-runtime-dispatch` or `feat/0.3.0-prime-index`). Base work on the appropriate verified predecessor. Document dependencies if a predecessor has not merged. Never overwrite another contributor’s branch, force-push, or write directly to main.
- Before pushing, verify the repository, remote branch state, staged diff, tests, package version agreement and artifact exclusions. Push only the intended branch without tags. Verify the remote commit, follow the applicable CI results, and report the branch link, short SHA and remaining checks. On failure, repair the branch or record the blocker. An unverified push is not a successful milestone.
- Keep package metadata, exported version and changelog in sync for each development or candidate version. Do not claim a final version before its gates pass. Branch pushes are authorized; merging, creating tags or GitHub Releases and publishing packages require separate approval. Treat tags as potentially triggering publication.

## Delivery sequence and progress

The ZIP's `04-Backlog.csv` defines 17 items. The 12 required items lead to F1. D2 and E1–E4 are a separate evaluation track. B0 is an additional investigation prompted by local memory measurements. The [release plan](RELEASE_PLAN.md) records the source fingerprint and technical evidence. The earlier Part 9 outlook is historical for this work.

| Version | Required outcome | Acceptance depends on |
|---|---|---|
| 0.2.1 | A1 live configuration → A2 compatibility → A3 clean artifacts | 0.2.0 baseline |
| 0.3.0 | B1 format → B2 builder → B3 reader → B4 dispatch → B5 qualified data package | A3; use B0 before choosing the reader |
| 0.4.0 | C1 bitmap membership → C2 comparison and published limits in the candidate docs | B5 |
| 0.5.0 | D1 exact sparse navigation through 10M | C2 |
| 0.5.0 experiment | D2 separate 100M evaluation | D1; optional |
| 0.6.0 evaluation | E1 shared contract → E2 comparison → E3 decision → E4 selective parallelism if justified | D1; optional for 1.0 |
| 1.0.0 | F1 supported Python subset, migration, recovery and release evidence | D1, not D2 or E1–E4 |

### Dashboard and evidence rules

During active work, post a brief dashboard **in this chat every 15 minutes**. Use Berlin local time. No Mac monitor, background scheduler or hourly substitute. Report what changed, current work, passed/total and percentage per active domain, tests and platform, blockers, and the next action. When there is no progress, say why. A dashboard is not a request to stop.

- **Overall 1.0 progress:** count fully accepted required IDs out of 12. A1–A3, B1–B5 and C1 are accepted: **9/12 (75%)**. D1 has passed its technical checks but depends on C2. F1 remains open. Report optional items separately; never count a deferral as a shipped feature.
- **Domain progress:** count checked boxes divided by all boxes in that domain. Each counts once, not as a measure of effort, time or confidence. For example, 19/20 is 95% of the patch checks, not 95% of 1.0. Keep B0 separate from B1–B5. Do not average milestone percentages.
- Mark a check complete only with evidence in [milestones.md](milestones.md) or a linked report. Reopen a check if a regression invalidates it. Record the version or revision, environment, commands, results, limitations and relevant artifact identifiers. Keep proposed, implemented, locally tested, qualified and released states distinct.

## 0.2.1 · Protect existing callers

### Dispatch (A1)
- [x] Show both configuration failures on the unchanged baseline with route spies.
- [x] Respect disabling and restoring Meissel without reimporting.
- [x] Respect raising and restoring the threshold without reimporting.
- [x] Verify routes and values on both sides of 100,000 and 250,000, including small-input priority.

### Compatibility (A2)
- [x] Test forward and backward correction by observing behaviour.
- [x] Pin rank types, boolean behaviour and batch error positions.
- [x] Verify all baseline coverage plus additions in the source suite.
- [x] Verify signatures, CLI, seed reproducibility and batch order.

### Packaging (A3)
- [x] Audit a clean wheel for module inventory, metadata and dependencies.
- [x] Run the suite and CLI against a fresh wheel install outside the checkout.
- [x] Repeat from a source distribution and verify import origin.
- [x] Add independent source and artifact CI jobs without source-path masking.

### Documentation (A3)
- [x] Record goal, issues, backlog and baseline.
- [x] Correct runtime configuration, examples and rollback instructions.
- [x] Reconcile the public API, batch and measurement claims in the README and manual.
- [x] Update candidate changelog, version consistency and release checklist.

### Qualification (A3)
- [x] Pass formatting and lint checks.
- [x] Pass static typing.
- [x] Pass the project coverage threshold (>80%).
- [x] Verify supported Python versions on Linux x86-64 and macOS arm64 with recorded results.

## 0.3.0 · B0: measure reader feasibility

See the [reader measurements](../benchmarks/results/offset8_feasibility.md). Track this investigation separately from patch readiness. A completed experiment can still reject the tested design.

- [x] Establish whole-process measurements and independently checked ranks.
- [x] Compare ordinary and deferred process-pool imports in isolated source trees.
- [x] Compare bytes, read-only mapping and positional reads in fresh processes.
- [x] Repeat on the rebuilt macOS wheels and report headroom and batch cost per interpreter.
- [x] Repeat on native Linux x86-64 before recommending a shared implementation.

## 0.3.0 · Exact Python index for repeated queries

### B1 · Specify the contract

- [x] Resolve [ADR 0006](adr/0006-optional-index.md). Specify `PrimeIndex.open`, optional profile or verified file, `resolve`, `resolve_many`, metadata, errors, close semantics and both miss policies. Decide the default explicitly; strict misses are proposed.
- [x] Write a versioned production format specification and compatible-reader matrix. Treat LPB1 as a research fixture. Include identifiers, byte order, signedness, widths, recipe, block size, rank and integer bounds, section lengths, exact file size and digest provenance.
- [x] Provide small valid and invalid fixtures. Reject unknown versions, impossible lengths, arithmetic overflow, swapped records, truncation, appended data and modified data with a recomputed CRC. Verify against a trusted SHA-256 manifest independent of the supplied file. Specify how to handle mutation during use.

### B2 · Generate exact, reproducible data

- [x] Implement a standard-library offline builder under `tools/` for `offset8`. Follow the [codec invariants](RELEASE_PLAN.md): 250,000 signed bases, blocks of 32, 8,000,000 unsigned corrections, rank 1 handled separately. Reject overflow and parity violations.
- [x] Produce identical files and manifests in two clean builds. Verify staged files before atomic replacement. Simulate an interrupted write and demonstrate that the previous valid data remain usable.
- [x] Decode and compare **8,000,000/8,000,000** answers against an independent sieve. Verify block boundaries, first base −427, maximum correction 226, rank 1,000,000 → 15,485,863 and rank 8,000,000 → 141,650,939. Replaying the archived table alone does not pass B2.

### B3 · Implement the reader

- [x] Add Python codecs and a read-only, context-managed handle in `src/lulzprime/index.py`. Export it only after the API decision. Open and verify one selected profile per handle. No implicit download, build, load or global table cache.
- [x] Exercise missing data, damaged files, read-only media, incompatible versions, simultaneous reads, closing during a read, repeated close, use after close and replacement of an open file. Demonstrate a valid open as well as each rejection.
- [x] Compare bounded positional reads with eager loading, mapping and selective reuse. Use [the local results](../benchmarks/results/offset8_feasibility.md) as hypotheses, not a production decision. Measure the final handle, including verification and its actual memory overhead.

### B4 · Route scalar and batch calls

- [x] Covered ranks use direct decoding with zero forecasts, global counts, primality checks or classic resolver calls. Keep the existing top-level functions independent of installed data.
- [x] Validate the entire iterable before doing work. Preserve one-based ranks, error types, zero-based error positions, input order and duplicates. Test empty inputs, generators, booleans, huge integers, invalid final items, shuffled and boundary requests.
- [x] Only valid ranks above coverage may use `on_miss="classic"`. Send distinct misses to one classic batch call. In a 10-rank fixture, `[10,11,1,11,12]` must call classic once with `[11,12]` and return `[29,31,2,31,37]`. Strict mode raises without fallback. Corruption and failed opens always raise.

### B5 · Package and qualify

- [x] Build an optional, versioned data wheel with only the primary table and support equivalent verified local bytes. Keep the core dependency-free. Check fresh installs with and without data, offline use and removal.
- [x] Document Python and CLI usage, diagnostics, covered ranks, valid integer bounds, fallback cost, profile identity, lifecycle and recovery. Confirm examples against installed artifacts.
- [x] Pass the shared qualification rules below on each claimed target. Measure the public API against classic lookup, the previous gap index and relevant controls. Report cold cost, repeated-use benefit and break-even. Do not silently narrow the promised 8M scope if a platform misses.

## 0.4.0 · Compact membership and rank lookup

### C1 · Add the wheel32 profile

- [x] Provide a separately selectable bitmap and optional data. Resolve ranks 1–8,000,000. Support `contains(x)` for integers 0–141,650,939 inclusive. Outside the integer domain raise a coverage error; never return “composite” for an unknown value.
- [x] Check every rank and independently reconstruct or compare every bitmap bit. Test 0, 1, 2, 3, 5, all eight residues modulo 30, empty bytes, directory boundaries, the final partial group and both first out-of-domain values.
- [x] Distinguish rank and integer limits in metadata, CLI and exceptions. Verify that opening a bitmap does not also load the direct index.

### C2 · Choose supported bitmap layouts

- [x] Compare membership against `is_prime` on identical integers, and rank lookup against `offset8`, `wheel32` and `wheel8` on matched ranks. Measure memory and latency separately.
- [ ] Document which profile fits which workload and apply the shared gates. Keep `wheel8` experimental absent a demonstrated benefit. Keep `offset7`, dense arrays and gap sums as controls, not extra default installations.

## 0.5.0 · Wider exact coverage

### D1 · Qualify the 10M sparse Python reference

- [x] Build exact waypoints at ranks 1, 1 + 1,024 and so on, ending exactly once at 10,000,000. Do not use simulated gaps. Start with a sparse-only handle.
- [x] Return anchor hits immediately. Choose the closer anchor by rank, lower on ties. Sieve bounded segments from just beyond the anchor in the correct direction. Share repeated interval work and restore batch order and duplicates.
- [x] Verify every anchor and interval count independently. Test one rank, stride 1, midpoint ties, both directions, partial final intervals, mixed requests and misses above coverage.
- [x] Compare the owned sieve with the public primesieve interface. No private primecount APIs or new core dependencies. Qualify sparse memory, timing and installation separately. A combined handle requires its own measurements.

### D2 · Optional 100M experiment

- [ ] Assess a separate 100,000,000-rank profile after D1. Record feasibility and cost. A small waypoint file is not proof of low runtime memory.
- [ ] Support it only after rechecking the larger data, every interval, accuracy, timing and memory. Otherwise document the deferral. Do not delay F1.

## 0.6.0 · Evaluate at most one optional native companion

### E1–E4 · Conditional track, independent of Python stability

- [ ] **E1:** Freeze shared file versions, errors, test vectors and buffer ownership. Verify equivalent C++ and Rust candidates against the same Python reference for direct, bitmap and sparse work.
- [ ] **E2:** Compare installed bindings, standalone kernels, public primecount and installed Python on both architectures under equal CPU budgets. Include list conversion and output restoration, fresh holdouts and portable CPU paths.
- [ ] **E3:** Record a decision to select C++, Rust or neither. Require at least 2× installed Python throughput or verified coverage gain within budget. A speed-based C++ choice additionally requires ≥10% higher throughput than Rust for shuffled and uniform requests on both targets, with paired 95% intervals excluding parity. Otherwise evaluate Rust against the same Python value target.
- [ ] **E4, only if selected:** Keep the companion separately installable. Test 1, 2, 4 and 8 workers where available. Enable parallelism only where median throughput improves ≥15% and p95 batch latency worsens ≤5% versus one worker. Start with one worker for direct and bitmap calls; prioritize sparse batches.
- [ ] **E4 lifecycle:** Test checked arithmetic, portable instruction paths, buffer lifetimes, disjoint outputs, private scratch space, exception translation, cancellation, concurrent callers, shutdown, sanitizer builds where supported, and clean removal. Verify pure Python still works. If no candidate qualifies, record E4 as not applicable, not passed.

## 1.0.0 · F1: deliver the stable Python candidate

- [ ] Demonstrate the complete supported path from clean install to classic resolution, explicit `offset8` lookup, `wheel32` membership and 10M sparse navigation. Reconcile all A1–D1 acceptance evidence. Do not silently drop a required feature or platform to declare 1.0 complete.
- [ ] Freeze public signatures, return values, errors, validation order, fallback, diagnostics, handle lifetime, data compatibility, migration, deprecation and support policy. Label experimental configurations separately.
- [x] Test an upgrade from 0.2.0, compatible old data, incompatible or damaged data, an interrupted upgrade, downgrade, data rollback, operation without optional packages and companion removal if applicable. Retain prior verified files until the migration is validated.
- [ ] Build from clean source. Run the complete supported matrix, verify installed examples and CLI, and attach parity, memory, latency and portability reports. Resolve critical defects and document limitations by platform and profile.
- [ ] Prepare version-consistent core and optional artifacts, reproducible manifests, release notes, user guide, profile selection examples, migration and rollback instructions, dependency notices and a completed [release checklist](../tools/release_checklist.md) through the pre-publication stage.
- [ ] Deliver the candidate for owner review with a concise account of what passed, what remains experimental, what was deferred and how to reproduce the result. Report **candidate ready** only after all required gates pass. Do not describe it as published without actual publication evidence.

The [migration rehearsal](MIGRATION.md) has run locally through 0.5.0.dev1. Repeat it and the [paired clean builds](ARTIFACTS.md) against the actual candidate before release review.

## Shared qualification rules

- **Correctness first.** Require zero wrong answers and zero silent data failures per condition. Exact results must never be replaced with a forecast or simulation. Test both successful and rejected cases. Preserve the classic suite and regression coverage. Run lint, formatting, typing, CLI and coverage checks.
- **Platforms and installation.** Test native Linux x86-64 and macOS arm64 including M3 Max, CPython 3.10 through the newest supported version. Verify source, clean wheel and source-distribution installs, imported origins and package contents outside the checkout. ARM64 Linux or an archived prototype is not a substitute for native x86-64.
- **Memory.** Require 6/6 fresh processes below 25,000,000 bytes of whole-process peak RSS for each claimed one-index configuration through import, verification, opening and a covered 1,024-item batch. Measure offline building, larger batches, mixed fallback and multiple workers separately. If a target misses, keep it experimental or propose a separately qualified smaller profile; flag any scope change.
- **Performance.** Retain regression inputs. Use 64 matched batch IDs and 64 independent holdout batches per workload and size, with counterbalanced order and equal worker budgets. Cover ordered and shuffled clusters, uniform draws, duplicates, edges and mixed misses at sizes 1, 32, 256, 1,024 and 16,384. Predeclare feasible ranges for slow controls. Compare scalar with scalar and batch with batch.
- **Evidence.** Separate construction, package size, verification, cold open, first hit, warm reuse, fallback, kernel and conversion costs. Record median, p95, throughput, paired 95% intervals by batch ID, memory, cache state and correctness per condition. Claim speed improvements only where supported. Compute break-even only when measured per-request savings are positive.
- **Recovery.** Reject a bad profile explicitly. Restore the previous verified data or choose the classic API deliberately. Disable a failed companion independently. Repeat the failing case and full parity checks before re-enabling. Never delete existing work to produce a clean result.

## Resume here

See [todo.md](todo.md) for the next executable slice. If the ZIP is unavailable, use this goal, the [release plan](RELEASE_PLAN.md) and existing source to keep working on tasks that do not require its bytes. Name the missing fixture rather than inventing a replay. Update this handoff when the next task changes.

## Following 1.0 · separate 1.1 research goal

The [1.1 checkpoint](https://github.com/RobLe3/lulzprime/blob/b37593c/docs/GOAL_1_1.md)
and [GPS9 pilot](https://github.com/RobLe3/lulzprime/blob/b37593c/docs/GPS9_PILOT.md)
are maintained in a separate experimental worktree. They ask whether
fixed waypoints, temporary local pages and feedback improve exact
navigation enough to support. Keep the 1.0 gates above intact. Repeat
the decisive experiments against the eventual supported 1.0 candidate.
No experimental profile, native dependency or cache is required for 1.0.
