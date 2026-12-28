# Active work toward LULZprime 1.0.0

Follow [the standing goal](GOAL.md). This is the working queue, not a second definition of done. Update it after each verified increment. The [release plan](RELEASE_PLAN.md) and [milestones](milestones.md) distinguish proposals from completed work.

## Work now

1. **C2:** When runner capacity returns, retry only the unassigned macOS 3.12 source job in [the c4f3a87 run](https://github.com/RobLe3/lulzprime/actions/runs/52175229362): `gh run rerun 52175229362 --failed`. Verify 307/307 tests and coverage above 80%. All ten artifact logs passed. B5 and C1 passed their development gates.
2. **D1:** Accept D1 only after C2. All 20 source and artifact jobs passed at e1d8afe. Keep the 16,384 stress case separate from the reader budget. The [five-size comparison](../benchmarks/results/public_controls.md) passed on both hosts.
3. **F1 compatibility:** When macOS capacity returns, retry only the unassigned 3.14 artifact job at 241e537: `gh run rerun 52178036771 --failed`. Check the two 316-test installs and 36 memory trials. Keep the [scattered workload limits](../benchmarks/results/rank_study.md) and [slow fallback](../benchmarks/results/classic_misses.md) visible.
4. **F1 preparation:** Repeat the [recovery rehearsal](MIGRATION.md) against the eventual candidate. Check 0.5.0.dev1 hosted compatibility and FIFO controls, then review the release checklist before freezing the API.
5. **F1 packaging:** Repeat [paired clean builds](ARTIFACTS.md) on the candidate commit. Match all ten deterministic files and the sdist member inventory, then test the exact selected archive and record its own SHA-256.
6. **F1 diagnostics:** Keep the [OMPC convergence conflict](DEVELOPMENT_MANUAL.md#5-simulation) open for owner review. The legacy model cannot meet a long-run convergence requirement. Repeat the seed comparison against 0.2.0 on the candidate and preserve the original diagnostic threshold. Do not treat finite agreement as proof of convergence.

## Continue without a new planning request

- **0.3.0 B1–B5:** Decide the file and API contract, build and independently verify all 8M ranks, implement the explicit Python reader and batch fallback, and qualify the optional data package.
- **0.4.0 C1–C2:** Implement bitmap membership and rank selection. Verify all bits and compare the two directory sizes on matched tasks.
- **0.5.0 D1:** Build and qualify the 10M sparse Python reference. D2 is the separate 100M option.
- **0.6.0 E1–E4:** Evaluate one native companion or defer with evidence. Do not block Python stability on the outcome.
- **1.0.0 F1:** Freeze the supported API and data policy, verify migration and recovery, then deliver the tested release candidate and evidence for review.

Push tested milestones using the [GitHub policy](GOAL.md#github-milestone-policy). Do not merge or publish automatically.

The [next 1.1 research objective](https://github.com/RobLe3/lulzprime/blob/aabc74a/docs/GOAL_1_1.md)
has a separate worktree. Its provisional comparisons do not satisfy or
replace a 1.0 gate. Repeat decisive tests against the eventual candidate.
