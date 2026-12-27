# Active work toward LULZprime 1.0.0

Follow [the standing goal](GOAL.md). This is the working queue, not a second definition of done. Update it after each verified increment. The [release plan](RELEASE_PLAN.md) and [milestones](milestones.md) distinguish proposals from completed work.

## Work now

1. **B5:** Inspect the remaining hosted macOS jobs for 77f003c and 3e28181. Check capacity failures and per-interpreter logs. Compare Linux with the [local fallback sample](../benchmarks/results/classic_misses.md). Keep the limits on uniform throughput and slow controls visible.
2. **C1–C2:** Check the installed bitmap and rank CI matrix. Verify the five-size hosted study against the local results. Do not accept C1 ahead of B5.
3. **D1:** Check the hosted sparse10 matrix and the five-size public primesieve comparison. Complete the local 16,384 stress case, compare all five sizes by architecture and check the separate builder/reader costs. Investigate scattered-input cost without weakening exactness.
4. **F1 preparation:** Check the hosted [recovery rehearsal](MIGRATION.md), then repeat it against the eventual candidate. Check 0.5.0.dev1 hosted compatibility and FIFO controls, then review the release checklist before freezing the API.
5. **F1 packaging:** Repeat [paired clean builds](ARTIFACTS.md) on the candidate commit. Match all ten deterministic files and the sdist member inventory, then test the exact selected archive and record its own SHA-256.
6. **F1 diagnostics:** Review the [OMPC density limitation](DEVELOPMENT_MANUAL.md#5-simulation) before freezing the support statement. Repeat the seed comparison against 0.2.0. Keep exact navigation independent. Any changed simulation model needs a separate opt-in contract and evidence.

## Continue without a new planning request

- **0.3.0 B1–B5:** Decide the file and API contract, build and independently verify all 8M ranks, implement the explicit Python reader and batch fallback, and qualify the optional data package.
- **0.4.0 C1–C2:** Implement bitmap membership and rank selection. Verify all bits and compare the two directory sizes on matched tasks.
- **0.5.0 D1:** Build and qualify the 10M sparse Python reference. D2 is the separate 100M option.
- **0.6.0 E1–E4:** Evaluate one native companion or defer with evidence. Do not block Python stability on the outcome.
- **1.0.0 F1:** Freeze the supported API and data policy, verify migration and recovery, then deliver the tested release candidate and evidence for review.

Push tested milestones using the [GitHub policy](GOAL.md#github-milestone-policy). Do not merge or publish automatically.
