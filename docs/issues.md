# Current issues

- **A1 · fixed locally, not released:** In 0.2.0 at x = 250,000 after import, disabling Meissel or raising its threshold still selects Meissel. Both routes give 22,044. The new tests demonstrated three failing switches before repair and none afterward.
- **A3 · packaging:** The archive reports duplicate CLI files in a prior wheel. Neither is in the source tree. Both fresh install methods passed the inventory check. Synthetic extra files were rejected. The original build cause is unknown.
- **A3 · documentation:** Corrected unsupported auto mode, parallel batch and timing claims in the README and Parts 2 and 6. Other historical benchmark statements are not candidate evidence.
- **B0 · memory:** On M3 Max, neither eager prototype passed the 25,000,000-byte budget in six runs each. The [bounded follow-up](../benchmarks/results/offset8_feasibility.md) fit locally but was slower than eager bytes. No supported index yet.
- **A3 · resolved:** [20/20 CI jobs](milestones.md) after retrying two unassigned macOS jobs. No patch release has been published.
- **B0 · resolved:** The first Linux cache measurements included the sieve launcher's resident footprint. [Isolated replay](../benchmarks/results/offset8_feasibility.md) removed this confounder.
- **B1 · decision:** [ADR 0006](adr/0006-optional-index.md) adopts explicit handles and strict misses in development. No public API change in 0.2.1.
- **B5 · open:** Qualify the installed public handle, including verification and fallback. The prototype alone cannot establish the memory or performance envelope.
- **B5 · workload limit:** On the M3 Max, dispersed 1,024-rank batches were slower than the in-memory gap control, unlike clusters and duplicates. An actual first uncovered rank took about 30 s via classic fallback. [Scope and measurements](../benchmarks/results/rank_study.md). Do not advertise a uniform speedup. The local public library pilot is recorded. Cross-platform comparison remains open.
- **C2 · open:** The bitmap pilot covers only one size and one local interpreter. Wider cross-platform results are still needed. The 8-rank directory is a benchmark control only.
- **D1 · performance:** For a uniform batch of 32 ranks the owned sieve was slower than calling public primesieve with the nearest waypoint. Do not promise uniform speed gains. [Conditions and limitations](../benchmarks/results/public_controls.md).
- **Hosted capacity:** The macOS arm64 queue has delayed qualification across versions. Check individual job results and retry unassigned jobs without relaxing platform coverage.
