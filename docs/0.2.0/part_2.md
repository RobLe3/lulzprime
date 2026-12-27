# Part 2: Classic Python API contracts

This section covers the 0.2.x API. The runtime configuration fix applies to the 0.2.1 development build. It does not change function signatures. The optional index in the [release plan](../RELEASE_PLAN.md) is not part of this interface.

## Exact rank lookup (Tier A)

`resolve(index: int) -> int` finds the prime at a one-based rank. For example, `resolve(10)` returns 29. There is no `mode` keyword. The resolver forecasts a location, refines it by counting primes, and checks the result. It does not return the forecast as a substitute if verification fails.

`resolve_many(indices)` consumes the iterable, validates every item before any lookup, then resolves in sorted order using a per-call count cache. It runs serially. Duplicates may reuse counts but still invoke the resolver separately. The output list preserves input order and duplicates. Empty input yields an empty list.

- A non-integer rank raises `TypeError`. A rank below 1 raises `ValueError`. Batch errors include the zero-based position of the invalid item.
- The 0.2.x validator uses `isinstance(index, int)`, so `True` behaves like rank 1 and `False` fails validation. Prefer explicit integers.
- Python integer input alone does not ensure the forecast can represent an arbitrarily large value or that the lookup is practical.

## Counting and navigation

`from lulzprime.pi import pi` exposes the prime count through an inclusive integer bound. For example, `pi(10) == 4`. The bound is not a rank. The Python function accepts 0 and 1 and returns zero; the CLI requires a bound of at least 2.

Below 100,000, nontrivial counts use the simple sieve. Otherwise, when `config.ENABLE_LEHMER_PI` is true and the bound is at least `config.LEHMER_PI_THRESHOLD`, counting uses Meissel. The defaults are true and 250,000. Other counts use the segmented sieve. The 0.2.1 patch reads both settings on each call. The original 0.2.0 import captured the initial values. See the [rollback example](../../README.md#counting-configuration).

The Tier B operations `is_prime(n)`, `next_prime(n)`, `prev_prime(n)` and `between(x, y)` check values rather than estimating them. Navigation includes a prime starting value. Intervals include both endpoints. `between_many(ranges)` preserves range order. Do not extrapolate the fixed-base primality check beyond its documented 64-bit domain.

## Estimates and simulation (Tier C)

`forecast(index, refinement_level=1)` returns a navigation estimate. Its input is a positive integer rank. Levels 1, 2 and 3 select successive terms. An estimate need not be prime. See [Part 6](part_6.md).

`simulate(n_steps, *, seed=None, diagnostics=False, as_generator=False, initial_q=2, beta_initial=1.0, beta_decay=0.99, anneal_tau=None)` returns a list by default. A positive step count is required. With diagnostics it returns the sequence and diagnostic records. Generator mode streams values instead and cannot be combined with diagnostics. Set a seed for repeatability under the same implementation. Simulated values are not answers to rank queries.

## Measurement boundaries

The maximum practical rank depends on the workload, interpreter and hardware. Report exact resolution separately from counting, forecasting and simulation. Report peak process memory, not just Python allocations, and state what was loaded. The 25 MB target is not a universal bound. A forecast error measured at a few ranks does not give a latency guarantee for exact resolution.

[Next: Part 3](part_3.md)
