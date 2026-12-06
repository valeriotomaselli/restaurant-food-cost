# 0014 — Menu engineering: analysis period in `settings`, every menu item counts

- **Status:** Accepted
- **Date:** 2026-12-06

## Context

Menu engineering (Kasavana & Smith) classifies each pizza by popularity and
contribution margin. Classes change with the season, so the owner wants to analyse a
chosen period (a month, the summer) and not only the whole year. The popularity rule
also depends on how many items are counted.

## Decision

- The analysis period is stored in `settings` as `period_start` / `period_end`
  (inclusive dates; empty = no limit on that side), like the other parameters
  (ADR 0013). The popularity factor (default 0.70) is stored there too.
- **Every pizza on the menu counts**, including pizzas with no sales in the period:
  popularity threshold = `(1 / number of pizzas on the menu) × popularity_factor`.
  A pizza with no sales has a 0% share.
- Ties count as "high": share ≥ threshold, margin ≥ sales-weighted average margin.
- If the period has no sales at all, shares and classes are empty instead of misleading.

## Alternatives considered

- **DuckDB table macro** `menu_engineering(start, end)`: no state, but DuckDB-specific
  (already rejected in ADR 0013).
- **Filter and re-classify in Python**: immediate for the dashboard, but the rules would
  be written twice (SQL and Python), against ADR 0010.
- **Count only pizzas sold in the period**: a new pizza with no sales would not lower the
  threshold, but it would disappear from the analysis instead of showing as a problem.

## Consequences

- One `UPDATE settings` changes the period for every view.
- A brand-new pizza starts as a Dog or a Puzzle until it sells: this is intended.
- The dashboard (M6) must show the selected period next to the classes.
