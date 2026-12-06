# 0014 — Menu engineering: analysis period in `settings`, only pizzas sold are classified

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
- **Only pizzas with at least one sale in the period are counted and classified**:
  popularity threshold = `(1 / number of pizzas sold in the period) × popularity_factor`.
  A pizza with no sales (e.g. just added to the menu) stays in the view with no class and
  the action "too early to classify", so it is visible but does not lower the threshold
  or end up as a Dog after one week.
- Ties count as "high": share ≥ threshold, margin ≥ sales-weighted average margin.
- If the period has no sales at all, shares and classes are empty instead of misleading.

## Alternatives considered

- **DuckDB table macro** `menu_engineering(start, end)`: no state, but DuckDB-specific
  (already rejected in ADR 0013).
- **Filter and re-classify in Python**: immediate for the dashboard, but the rules would
  be written twice (SQL and Python), against ADR 0010.
- **Count every pizza on the menu**, also with no sales: simpler, but a pizza added
  yesterday would lower the threshold and be classified as a Dog or a Puzzle without any
  real data.
- **Remove pizzas with no sales from the view**: a cleaner table, but a pizza on the menu
  that sells nothing would become invisible.

## Consequences

- One `UPDATE settings` changes the period for every view.
- A brand-new pizza has no class until its first sale in the period.
- The dashboard (M6) must show the selected period next to the classes.
