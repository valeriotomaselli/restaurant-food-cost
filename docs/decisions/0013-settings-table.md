# 0013 — Business parameters live in a one-row `settings` table

- **Status:** Accepted
- **Date:** 2026-12-06

## Context

Margins depend on parameters that differ between businesses and that the dashboard (M6)
must let the owner change: the VAT rate on menu prices, the food cost alert threshold,
the food cost target used to suggest a new menu price, and how suggested prices are
rounded.

## Decision

- A `settings` table with **exactly one row** (`id = 1`) and one typed column per
  parameter, each with its own `CHECK` rule. Defaults are inserted by `sql/schema.sql`:
  VAT 10%, threshold 25% (ADR 0006), target 25%, rounding up to 0.50 €.
- The views read the parameters with a `CROSS JOIN settings`; changing a value is an
  `UPDATE settings SET ...`.

## Alternatives considered

- **DuckDB table macro with parameters** (`recipe_margins(threshold := 0.25)`): no state
  to manage, but DuckDB-specific (a Postgres function would be needed) and less readable.
- **Threshold logic in Python**: immediate for a dashboard slider, but splits the logic
  between SQL and Python, against ADR 0010.
- **Key/value table** (`key, value`): flexible, but every value would be text, with no
  per-parameter type or rule.

## Consequences

- One place to read and change every business parameter; invalid values are rejected.
- Portable to Postgres as it is.
- The same pattern (a table the app updates, read by the views) will serve the what-if
  simulator in M6.
- A new parameter means a new column (a schema change), which is acceptable for a handful
  of parameters.
