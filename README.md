# Deal Monte

Monte Carlo Simulation on Commissions

# Params

A deal in progress has a value and a commission. Simulate expected amount by running expected commission is.

# Benchmark: commission for 100 deals

| Approach | Time | What's timed |
|---|---|---|
| C (`engine.c`, `-O2`) | ~0.12 µs | multiply loop over in-memory structs |
| Python (`main.py`) | ~100 µs | list comprehension with `Decimal` math |
| Postgres (`main.py`) | ~400 µs | full query: round trip, join, multiply, results |

- **C** is roughly 1000x faster than Python because the loop compiles down to a handful of float multiplies. At this size it mostly measures the clock calls. It's the right choice for running millions of Monte Carlo iterations.
- **Python** is slowed by creating objects and by `Decimal` arithmetic. `Decimal(value)` also exposes float noise (`32267.98009799999808…`) because `deal.value` is `double precision`.
- **Postgres** costs the most here, but its time includes the network round trip and the join that the other two get for free. For one-off aggregates over data already in the database, it's still the simplest option.
- These numbers aren't directly comparable. Each approach times a different amount of work, and at 100 rows overhead dominates. A fair benchmark would time the same work at a much larger N.
