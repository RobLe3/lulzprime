# Part 6: Forecasting and approximation

The classic resolver uses a Prime Number Theorem estimate to choose a starting point. The estimate is not a certificate of primality or rank. This section describes the 0.2.x implementation in [forecast.py](../../src/lulzprime/forecast.py) and [lookup.py](../../src/lulzprime/lookup.py).

## Refinement levels

For the first 25 ranks the current implementation returns a small table entry. For larger ranks n, let L = log(n) and l = log(L). The calculations use floating point and round the final positive estimate with `int(estimate + 0.5)`.

| Level | Calculation |
|---|---|
| 1 (default) | Start with n × (L + l − 1). |
| 2 | Add n × (l − 2) / L. |
| 3 | Also add n × (l² − 6l + 11) / (2L²). |

All three levels are implemented. More terms do not necessarily reduce the error. For example, the millionth prime is 15,485,863. At that rank, level 2 misses by 736 and level 3 by 6,342.

```python
from lulzprime import forecast

assert [forecast(1_000_000, level) for level in (1, 2, 3)] == [
    15_441_302, 15_486_599, 15_492_205
]
```

These examples are observations, not uniform error bounds. Extremely large integers can exceed the range of the floating-point calculation.

## From estimate to exact answer

The classic resolver starts near 95% and 105% of the default forecast, checks the prime counts, and widens the interval when necessary. It uses binary search and local correction, then verifies the count. The initial interval is not a guaranteed bound on the error. There is no automatic ±0.1% lookup mode.

A forecast benchmark measures only the estimate. An exact resolution benchmark also includes repeated prime counts, navigation and verification. Do not use the former as a time estimate for the latter.

[Next: Part 7](part_7.md)
