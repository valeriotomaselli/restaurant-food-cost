# 0007 — Twelve months of reproducible synthetic sales

- **Status:** Accepted
- **Date:** 2026-12-06

## Context

The repository is public: real sales data cannot be published. Sample data must still
show realistic patterns (weekdays, seasons) for the dashboard and menu engineering.

## Decision

- Period: **12 months** (2025-12-01 → 2026-11-30), one row per day and pizza.
- Open 7 days a week; average pizzas per day from the owner's experience
  (Tuesday ~30, Saturday ~90). June-July +25%, August and December -25%.
- Daily total ~ Poisson; daily mix drifts around fixed popularity shares.
- Fixed random **seed** (42): the same data every time the script runs.

## Alternatives considered

- **6 months** (original plan): cannot show summer peak, August dip and December dip
  in the same dataset.

## Consequences

- ~5,500 rows: small enough for a CSV in the repo.
- Tests can assert on the data (weekday volumes, seasonality) without being flaky.
- The popularity shares are chosen so that the menu falls into all four menu
  engineering classes; some pizzas sit close to the popularity threshold.
