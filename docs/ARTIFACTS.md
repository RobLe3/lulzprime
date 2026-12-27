# Stage a private artifact set for review

Use a trusted checkout and a disposable build environment. The command
builds the **committed HEAD**, not uncommitted changes. It does not install
the results, upload files, create tags or publish anything.

```sh
parent=$(mktemp -d)
PYTHON=python3 bash tools/stage_artifacts.sh "$parent/review"
```

The build interpreter needs `build`, `setuptools` and `wheel`. The first
local comparison used CPython 3.12.8 with versions 1.5.0, 84.2.1 and
0.48.0 respectively. Use the same interpreter and tools for both builds.
The script uses no build isolation or package downloads. Budget for
[offline generation](../benchmarks/results/index_cost.md), not just reader RSS.

## What to check

1. Read `review/report.json`. Check the revision against the reviewed
   commit. A failed run may leave partial files or `report.tmp`; neither
   is a passing report. Keep each run in a new directory.
2. Compare the core version and independent data version. The four wheels,
   three LPXI files and three JSON manifests must match byte for byte
   across two clean exports. The [checker](../tools/artifact_evidence.py)
   also checks wheel inventories, RECORD entries, project notices,
   identities, table digests and manifest fields. It compares the
   payloads to the checked-out code and pinned profile definitions.
3. For the source distribution, compare member names, modes and contents.
   The report records both exact archive digests separately. Timestamps
   and owner fields are not included in the member comparison. Do not
   substitute the member digest for the SHA-256 of a distributed archive.
4. Retain the report, exact tested files and the previous known-good set
   outside Git. Keep the report separately from any untrusted copies.
   Matching rebuilds show consistency under these tools, not authorship
   or independent certification. A manifest next to an unknown download
   is not a trusted digest.
5. Install the selected files in fresh environments. Run [qualification](QUALIFICATION.md)
   and the [upgrade and rollback rehearsal](MIGRATION.md) before release
   review. A report alone is not acceptance. Use the [release checklist](../tools/release_checklist.md).

## Scope and dependencies

The core has no runtime dependencies. The optional data wheels each carry
one LPXI table, an empty package marker, the repository's MIT notice and
distribution metadata. Data version 1.0.0.dev1 adds the notice but does
not change LPXI format, recipe, trusted digests or supported rank bounds.
It does not indicate a 1.0.0 core release.

Public primecount and primesieve are external comparison tools, not
parts of the wheels. See the [control build](../benchmarks/results/public_controls.md)
for the source revision and scope. No native companion or external
benchmark library is required for installation or use.
