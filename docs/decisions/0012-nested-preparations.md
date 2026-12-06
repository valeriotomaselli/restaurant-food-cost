# 0012 — Preparations can contain other preparations

- **Status:** Accepted
- **Date:** 2026-12-06

## Context

In a real kitchen a preparation is often made from another one: a spicy sauce from the
tomato sauce, a pesto used in a cream. Until now `preparation_items` could only reference
ingredients.

## Decision

- `preparation_items(preparation_id, ingredient_id, sub_preparation_id, qty)`: **exactly
  one** of `ingredient_id` and `sub_preparation_id` is filled in each row (same pattern
  as `recipe_items`, ADR 0002). The quantity of a sub-preparation is in its yield unit.
- The cost is computed with a **recursive CTE** (`WITH RECURSIVE`) that expands every
  preparation down to raw ingredients. Each level keeps its own yield and waste.
- At load time the data is rejected if a preparation contains itself, directly or
  indirectly (**cycle**), or if nesting is deeper than **5 levels**.

## Alternatives considered

- **Separate table** `preparation_subpreparations`: cleaner constraints, but the recipe of
  a preparation is split in two places (the reason ADR 0002 rejected the same idea).
- **No nesting**: simpler SQL, but real kitchens could not describe their preparations.

## Consequences

- The cost SQL is more complex (recursion) and is covered by dedicated tests.
- Cycles and excessive depth are caught with a clear error instead of an endless query.
- The sample data has no nested preparation yet; tests build their own small dataset.
