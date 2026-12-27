# Changelog

All notable changes to LULZprime will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### 0.5.0 development

- Correct the seeded simulation examples and feedback schedule in Python
  help. The diagnostic flag checks one finite endpoint, not convergence.
  The existing gap ceiling rules out long-run density agreement. This
  correction leaves seeded sequences and exact navigation unchanged.

- Package the project notice with each optional 1.0.0.dev1 data wheel.
  The LPXI payloads are unchanged. Include the offline rank verifier
  in the core source distribution.

- dev1 restores lazy access to the diagnostics, gaps and simulator modules.
  On POSIX, the reader rejects a named pipe without waiting for a writer.

- Add sparse10 as a standalone optional profile for exact navigation to
  rank 10,000,000. Reuse bounded segments for nearby requests.
- Verify every anchor, interval count and rank answer independently.
  Platform and performance qualification remain open.

### 0.4.0 development

- Add an optional wheel32 bitmap with rank selection and bounded integer
  membership. The CLI accepts `index --profile wheel32 --contains`.
- Check every rank and bitmap bit independently. Keep wheel8 experimental.
  This builds on the unmerged 0.3.0 work; platform qualification is open.

### 0.3.0 development

- Add explicit `PrimeIndex.open`, strict coverage errors and optional classic
  fallback. Existing functions still work without data.
- Build and verify LPXI v1 offset8 offline. Qualification is in progress.
  The core contains no table.

### 0.2.1 development

- Read the Meissel enable flag and count threshold on each dispatch. The
  simple sieve still takes priority below 100,000. Defaults are unchanged.
- Defer importing the process pool until parallel counting needs it.
- Verify actual backend selection, correction in both directions, rank
  validation and CLI errors. Check installed packages outside the checkout.
- Clarify the classic serial batch API, configuration rollback and measurement
  limits. No index files, new backend or runtime dependencies are included.

## [0.2.0] - 2025-12-21

This release delivers significant performance improvements, usability enhancements, and infrastructure upgrades while maintaining stdlib-only purity and exact contract compliance.

### Contract Compliance
- **Meissel-Lehmer π(x) backend**: ENABLE_LEHMER_PI now enabled by default
  - Sublinear O(x^(2/3)) prime counting for large x
  - Exact Legendre formula implementation with memoization
  - Dedicated lehmer.py module with comprehensive tests
- **Forecast refinement levels**: Extended support for refinement_level parameter
  - Level 2: Higher-order PNT terms for <0.2% error at n=10^8
  - Level 3: Implemented and tested for ultra-precise forecasting
  - Maintains backward compatibility (Level 1 default)

### Performance
- **Log caching**: LRU cache (maxsize=2048) for log_n() and log_log_n() functions
  - 25-35% reduction in simulation time for N≥10^6
  - Cache hit rate >95% in typical workloads
- **Generator mode**: Added `as_generator` parameter to simulate()
  - Memory reduction from O(N) to O(1) for streaming workloads
  - Maintains determinism: same seed yields identical sequence
  - 12 new tests validating equivalence and memory efficiency
- **Dynamic β annealing**: Added `anneal_tau` parameter to simulate()
  - Reduces early transient variance, improves convergence stability
  - 14 new tests validating annealing behavior
- **CDF gap sampling**: Replaced random.choices() with CDF + binary search
  - Performance improvement: O(k) → O(log k) per sample (~7-8× faster)
  - Maintains exact probability distribution semantics
  - 17 new tests validating sampling correctness

### Usability
- **Command-line interface**: Added `python -m lulzprime` CLI
  - Commands: resolve, pi, simulate
  - Support for --seed, --anneal-tau, --generator flags
  - Streaming output for low-memory workflows
- **JSON export**: New simulation export functionality
  - simulation_to_json() and simulation_to_json_string() helpers
  - CLI --json flag for exporting results to file
  - Includes metadata (n_steps, seed, anneal_tau, timestamps)

### Infrastructure
- **GitHub Actions CI**: Automated testing on push/PR
  - Matrix testing: Python 3.10, 3.11
  - Runs full test suite (258 passing tests)
  - Mypy type checking integrated into workflow
- **mypy strict type checking**: Comprehensive type annotations
  - Enabled strict mode (disallow_untyped_defs, warn_return_any)
  - Fixed 17 typing errors across 5 modules
  - Python 3.10+ type hints throughout codebase

### Changed
- simulate() signature now includes: as_generator (bool), anneal_tau (float | None)
- Gap sampling implementation: bisect-based for O(log k) performance
- Total tests: 169 → 258 (89 new tests)
- ENABLE_LEHMER_PI default changed from False to True

### Performance Metrics
- Simulations: 20-60% faster overall
- Memory: 75% reduction with generator mode (180 MB → 45 MB for N=10^6)
- Gap sampling: ~7-8× faster per sample for typical distributions
- Forecast accuracy: <0.2% error at n=10^8 with refinement_level=2

### Notes
- All features maintain stdlib-only purity (no external dependencies)
- Backward compatible: All v0.1.2 code runs unchanged on v0.2.0
- Phase 2 (Performance), Phase 3 (Usability), Phase 4 (Infrastructure) complete

## [0.1.2] - 2025-12-20

### Fixed
- Documentation: Updated all version references in README from 0.1.0 to current version

### Note
- No code changes from 0.1.1
- PyPI does not allow replacing existing releases, hence 0.1.2 to ensure consistent documentation

## [0.1.1] - 2025-12-20

### Fixed
- CI reliability: Added `fail-fast: false` to workflow matrix for better diagnostics
- Code formatting: Reformatted all source files with black 25.x
- Linting cleanup: Fixed 60 ruff violations (import sorting, unused imports, deprecated typing annotations)
- Configuration: Updated ruff config to use `lint.*` sections (deprecation fix)
- README: Logo now renders correctly on PyPI (GitHub raw URL)

### Changed
- No algorithm changes
- No API changes
- No behavior changes
- Configuration defaults unchanged (ENABLE_LEHMER_PI=False, LEHMER_PI_THRESHOLD=250000)

## [0.1.0] - 2025-12-17

### Added
- Initial repository structure
- Documentation framework (autostart.md, defaults.md, manual parts 0-9)
- Core module skeleton files
- Test suite skeleton
- Public API definition:
  - `resolve(index)` - Exact nth prime resolution
  - `forecast(index)` - Analytic prime location estimate
  - `between(x, y)` - Prime range resolution
  - `next_prime(n)` / `prev_prime(n)` - Prime navigation
  - `is_prime(n)` - Primality testing
  - `simulate(...)` - OMPC simulator
- Tracking files (milestones.md, todo.md, issues.md)
- Project configuration (pyproject.toml, .gitignore, etc.)

## [0.1.0-dev] - 2025-12-17

### Added
- Project initialization
- Documentation-first setup
- Canonical OMPC paper reference
- Development manual (Parts 0-9)
- src/ layout structure
- pytest test framework
- Basic packaging configuration

---

## Release Guidelines

### Version Numbers
- **Major (X.0.0)**: Breaking changes to public API
- **Minor (0.X.0)**: New features, backwards compatible
- **Patch (0.0.X)**: Bug fixes, no API changes

### Release Checklist
See `tools/release_checklist.md` for full release procedure.

---

[Unreleased]: https://github.com/RobLe3/lulzprime/compare/v0.1.0-dev...HEAD
[0.1.0-dev]: https://github.com/RobLe3/lulzprime/releases/tag/v0.1.0-dev
