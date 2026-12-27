# ADR 0006: Explicit local index for repeated exact rank queries

**Status:** Proposed, 27 December 2026. No API or production format has been adopted.

**Applies to:** 0.3.0 B1, following patch qualification and the B0 memory comparison.

## Decision to make

Should LULZprime offer a separately installed table for repeated lookups? The classic resolver needs no precomputed data. An index trades storage, validation time and peak memory for less work on each covered query. Whether that trade is worthwhile depends on how long callers reuse an open handle.

## Proposed contract

Keep the existing functions unchanged. Add an explicit read-only handle in a future feature release. Opening it must be a deliberate operation, never a side effect of importing the package, resolving one rank or installing the core.

| Event | Proposed observable behaviour |
|---|---|
| Open an approved profile or identical local file | Verify identity, size, compatible versions and digest before returning a usable handle. Report the profile and rank range. |
| Open missing, incompatible or damaged data | Raise a specific error. Do not fetch, regenerate or silently use classic resolution. |
| Resolve ranks 1–8,000,000 | Return exact integers without invoking forecast, counting or primality tests. |
| Resolve a higher valid rank | Raise a coverage error by default. Only an explicit classic miss policy may invoke the classic resolver. |
| Resolve an iterable | Consume and validate before resolving. Report the first invalid position, starting at zero. Preserve duplicates and order. Resolve distinct misses with one classic batch call. |
| Close | Reject new reads, allow started reads to finish, release the file exactly once. Repeated close is harmless. |

For a handle with ten ranks, the test batch `[10, 11, 1, 11, 12]` should produce `[29, 31, 2, 31, 37]` with classic fallback. The fallback sees only `[11, 12]`. An invalid rank at the end must prevent all resolution.

## Storage and trust

The supplied LPB1 file is a research fixture. Keep its known answers, not its implicit format assumptions. Specify the production layout independently of package versions. A release manifest should pin the profile, reader compatibility, recipe, length, digest, one-based range, last prime, block size, signedness, byte order and section sizes. The trusted digest cannot come solely from beside the user's file. CRC alone does not detect a change accompanied by a recomputed CRC.

The first payload candidate has 250,000 signed 32-bit bases and 8,000,000 one-byte corrections. Use the [codec invariants](../RELEASE_PLAN.md) as builder checks. Reject unrepresentable values. Do not widen coverage by silently truncating a correction or changing its interpretation.

For a file-backed reader, validation at open does not prove that the bytes remain unchanged during later reads. Opening one descriptor protects against accidentally reopening a different path, not in-place edits. Require immutable, versioned data releases. Stage replacements separately, validate before activation and retain the prior valid file. Specify and test behaviour under truncation, in-place changes and concurrent replacement before promising protection for arbitrary local paths.

## Alternatives and next experiment

- **Eager bytes:** fastest of the measured readers, but it exceeded the 25 MB budget in all four macOS configurations.
- **Read-only mapping:** opening was not the main problem. Access to widely spaced ranks raised peak resident memory beyond the limit.
- **Positional reads:** met the exploratory memory target in each macOS configuration but used two file reads per ordinary rank. The [measured batch penalty](../../benchmarks/results/offset8_feasibility.md) makes speed relative to gap summation an open question.

The [cache holdout](../../benchmarks/results/offset8_feasibility.md#holdout) favoured selective reuse for clusters and duplicates but exposed a small uniform-input penalty. Repeat on native Linux x86-64 before choosing a policy. Include the old gap reader and classic resolution where feasible. Treat cache size as part of the total process budget. Require independent correctness and memory passes per interpreter and workload. If neither candidate meets the budget and improves the target workload, retain the classic API and postpone the index rather than moving the threshold.

## Before acceptance

Record native Linux x86-64 results, select the supported platform matrix, decide whether local files can meet the integrity contract and confirm the default miss policy. Agree on the new public API before exporting it. No data release, new dependency or native implementation follows automatically from this proposal.
