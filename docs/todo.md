# Active work toward LULZprime 1.0.0

Follow [the standing goal](GOAL.md). This is the working queue, not a second definition of done. Update it after each verified increment. The [release plan](RELEASE_PLAN.md) and [milestones](milestones.md) distinguish proposals from completed work.

## Work now

1. **A3 · 0.2.1:** Verify the pushed milestone branch and inspect its GitHub CI matrix. Check each interpreter and architecture, not just the aggregate status. Reproduce and repair any failures. Retain the successful local source, wheel and source-distribution evidence. Do not treat Linux arm64 as x86-64.
2. **B0 · 0.3.0:** Repeat the [reader and cache experiments](../benchmarks/README.md) with the verified research fixture on authorized native Linux x86-64. Do not upload the archive to CI. If the fixture is unavailable there, separate the ordinary package checks from the private-data experiment. Require 6/6 in-budget peaks per claimed profile and zero mismatches.
3. **B1 preparation while waiting:** Draft the versioned profile schema and tiny valid and corrupted test vectors for [ADR 0006](adr/0006-optional-index.md). Include an invalid profile, wrong lengths and a payload change with a recalculated CRC. Verify that a valid fixture succeeds and each invalid fixture fails. Keep this independent of the patch. Record the production format decision only after its prerequisites.

## Continue without a new planning request

- **0.3.0 B1–B5:** Decide the file and API contract, build and independently verify all 8M ranks, implement the explicit Python reader and batch fallback, and qualify the optional data package.
- **0.4.0 C1–C2:** Implement bitmap membership and rank selection. Verify all bits and compare the two directory sizes on matched tasks.
- **0.5.0 D1:** Build and qualify the 10M sparse Python reference. D2 is the separate 100M option.
- **0.6.0 E1–E4:** Evaluate one native companion or defer with evidence. Do not block Python stability on the outcome.
- **1.0.0 F1:** Freeze the supported API and data policy, verify migration and recovery, then deliver the tested release candidate and evidence for review.

Push tested milestones using the [GitHub policy](GOAL.md#github-milestone-policy). Do not merge or publish automatically.
