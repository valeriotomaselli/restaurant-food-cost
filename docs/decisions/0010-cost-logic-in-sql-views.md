# 0010 — Cost logic lives in SQL views (DuckDB); Python only wires it together

- **Status:** Accepted
- **Date:** 2026-12-06

## Context

From M3 on the project computes costs: unit cost of ingredients and preparations, cost
of each pizza, later food cost %, contribution margin and menu engineering. The logic
must be written once and used by tests, the Streamlit dashboard and, later, an online
Postgres database (Supabase).

## Decision

- Tables and validity rules are in `sql/schema.sql` (primary keys, foreign keys,
  `CHECK` constraints).
- Calculations are **SQL views** in `sql/views.sql`, built in steps:
  `ingredient_unit_cost` → `preparation_unit_cost` → `recipe_cost_lines` → `recipe_cost`.
- `src/food_cost/db.py` only creates the database, loads the CSV files, creates the
  views and checks the data; it contains no cost formulas.

## Alternatives considered

- **Calculations in pandas** (`costing.py`), DuckDB only as storage: one language and
  easy unit tests, but SQL stays marginal and the logic cannot be reused outside Python.
- **dbt** to manage the SQL: industry standard with built-in tests and docs, but too much
  setup for a handful of views. Moving from plain SQL files to dbt later is easy.

## Consequences

- One source of truth for every number shown in the dashboard.
- The views run almost unchanged on Postgres.
- Two languages in the project; SQL errors can be harder to read than Python ones.
- Tests call the views through Python (`pytest` + DuckDB).
