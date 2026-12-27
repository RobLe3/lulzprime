# Current issues

- **A1 · fixed locally, not released:** In 0.2.0 at x = 250,000 after import, disabling Meissel or raising its threshold still selects Meissel. Both routes give 22,044. The new tests demonstrated three failing switches before repair and none afterward.
- **A3 · packaging:** The archive reports duplicate CLI files in a prior wheel. Neither is in the source tree. Both fresh install methods passed the inventory check. Synthetic extra files were rejected. The original build cause is unknown.
- **A3 · documentation:** Corrected unsupported auto mode, parallel batch and timing claims in the README and Parts 2 and 6. Other historical benchmark statements are not candidate evidence.
- **B0 · memory:** On M3 Max, neither eager prototype passed the 25,000,000-byte budget in six runs each. The [bounded follow-up](../benchmarks/results/offset8_feasibility.md) fit locally but was slower than eager bytes. No supported index yet.
- **A3 · release gate open:** Native Linux x86-64 and the complete macOS version matrix still need CI evidence. The available local Docker engine is Linux arm64, not x86-64. Do not infer native x86-64 results from it.
- **B1 · API-CHANGE-PROPOSAL:** [ADR 0006](adr/0006-optional-index.md) proposes explicit handles and strict misses. No public API change in 0.2.1.
