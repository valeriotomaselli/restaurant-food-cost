# 0004 — Waste percentage on preparations too

- **Status:** Accepted
- **Date:** 2026-12-06

## Context

Waste is not only on raw ingredients (mozzarella liquid, basil leaves): in a pizzeria
a share of dough balls is thrown away unsold at closing time, and some sauce too.

## Decision

`preparations` has its own `waste_pct`, like `ingredients`:

- ingredient unit cost = `pack_price / pack_size / (1 - waste_pct)`
- preparation unit cost = `ingredients cost / yield_qty / (1 - waste_pct)`

Sample values: dough 5% (unsold balls), sauce 5%.

## Consequences

- Food cost reflects a real cost that is usually ignored.
- `waste_pct` must be in `[0, 1)`: at 100% the formula divides by zero. A test enforces it.
