# Active work toward LULZprime 1.0.0

Follow [the standing goal](GOAL.md). This is the working queue, not a second definition of done. Update it after each verified increment. The [release plan](RELEASE_PLAN.md) and [milestones](milestones.md) distinguish proposals from completed work.

## Work now

1. **B3/B5:** Measure the installed LPXI handle on the two native targets, including six independent process peaks per configuration and exact 1,024-item reference batches. Record each failure rather than averaging across platforms.
2. **B5:** Verify the data-only wheel, core-only use, CLI diagnostics, optional installation, removal, rollback and performance controls. Run the full source and installed suites before accepting.
3. **C1 preparation:** Check the independent bitmap reconstruction and directory vectors. Do not mark the dependent milestone accepted before B5.

## Continue without a new planning request

- **0.3.0 B1–B5:** Decide the file and API contract, build and independently verify all 8M ranks, implement the explicit Python reader and batch fallback, and qualify the optional data package.
- **0.4.0 C1–C2:** Implement bitmap membership and rank selection. Verify all bits and compare the two directory sizes on matched tasks.
- **0.5.0 D1:** Build and qualify the 10M sparse Python reference. D2 is the separate 100M option.
- **0.6.0 E1–E4:** Evaluate one native companion or defer with evidence. Do not block Python stability on the outcome.
- **1.0.0 F1:** Freeze the supported API and data policy, verify migration and recovery, then deliver the tested release candidate and evidence for review.

Push tested milestones using the [GitHub policy](GOAL.md#github-milestone-policy). Do not merge or publish automatically.
