# 0003 — Human-readable text ids

- **Status:** Accepted
- **Date:** 2026-12-06

## Context

Rows need a stable identifier to be referenced by other tables. The owner checks costs
and sales by hand, often reading CSV files and query results directly.

## Decision

Use short, lowercase text ids such as `margherita`, `fiordilatte`, `impasto`
instead of numeric ids.

## Alternatives considered

- **Integer ids** (`1, 2, 3...`): standard and compact, but `recipe_items` rows like
  `(7, 12, NULL, 80)` are unreadable without a join.

## Consequences

- CSV files and query results can be checked by eye.
- Renaming an id means updating every reference (acceptable for a menu of ~15 pizzas).
- When importing real data (M8), ids will have to be generated from names
  (e.g. "Fior di latte" → `fior_di_latte`) and checked for duplicates.
