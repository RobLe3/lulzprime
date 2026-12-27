# What a real miss costs

For latency-sensitive callers, leave strict coverage on. A single
distinct miss can dominate an entire batch, even when most ranks are
covered. For rank 8,000,001, sparse10 covers the answer directly.
Installing sparse10 does not make another profile switch to it.

## Protocol

Run `python -I -B /checkout/benchmarks/classic_misses.py` from outside the
checkout with the core and all three [data wheels](../../docs/ARTIFACTS.md)
installed. The [driver](../classic_misses.py) runs each profile six times
in fresh processes using all six profile orders. Each process opens one
handle at a time. First it tests strict rejection. It then opens a new
handle with explicit classic fallback, times the full batch call and
compares every answer. Neither timing includes opening or verifying the
file. Peak RSS includes both sequential opens, import, inputs and answers.
The OS cache was not flushed.

For last covered rank R, repeat this eight-element pattern 128 times:

```text
R, R+1, 1, R+1, 10, 1000000, 2, R
```

That makes 1,024 requests with 256 uncovered positions but only **one**
distinct miss. The earlier rank study observed over 30 seconds for a
single classic miss. This deliberately small sample bounds cost. It is
not the 64+64 paired throughput study. The strict and successful calls
return different outcomes, so there is no speed ratio or break-even.
The six repeats do not establish an independent workload distribution.

## M3 Max, CPython 3.12.8

27 December 2026. Core 0.5.0.dev1, data 1.0.0.dev1. All 18 strict calls
raised CoverageError. All 18 successful calls returned every answer in
order. Successors were independently checked by trial division above
each known endpoint. A separate single-worker sparse stress trial was
active on the same host. Do not rank the profiles by the small differences
between their timings.

| Profile | Prime at R+1 | Strict median µs | Fallback median s | Fallback range s | Peak bytes |
|---|---:|---:|---:|---:|---:|
| offset8 | 141,650,963 | 123.75 | 30.782 | 30.200–32.727 | 20,856,832 |
| wheel32 | 141,650,963 | 105.08 | 30.466 | 30.021–32.548 | 20,807,680 |
| sparse10 | 179,424,691 | 103.15 | 39.682 | 38.848–43.787 | 21,233,664 |

With six trials the nearest-rank p95 is simply the maximum. These peaks
are separate from the [covered-reader memory gate](../../docs/QUALIFICATION.md).
They do not establish a bound for multiple distinct misses.

## Native Linux x86-64, CPython 3.12

[Run 52181856712](https://github.com/RobLe3/lulzprime/actions/runs/52181856712)
at 285c9e7 completed 18/18 strict and 18/18 explicit fallback cases.
Medians and peaks are for this host and this pattern only.

| Profile | Strict median µs | Fallback median s | Peak bytes |
|---|---:|---:|---:|
| offset8 | 205.76 | 70.488 | 19,419,136 |
| wheel32 | 175.91 | 71.051 | 19,484,672 |
| sparse10 | 183.25 | 88.821 | 19,685,376 |
