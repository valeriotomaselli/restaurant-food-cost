# 0002 — `recipe_items` references an ingredient *or* a preparation

- **Status:** Accepted
- **Date:** 2026-12-06

## Context

A pizza is made of raw ingredients (mozzarella, oil) and in-house preparations
(dough balls, tomato sauce). Each row of a recipe must point to one or the other.

## Decision

One table, `recipe_items(recipe_id, ingredient_id, preparation_id, qty)`, where
**exactly one** of `ingredient_id` and `preparation_id` is filled in each row.
A test enforces it.

## Alternatives considered

- **Two tables** (`recipe_ingredients`, `recipe_preparations`): cleaner constraints, but
  the recipe is split in two places and every cost query needs a `UNION`.
- **Generic `component_type` + `component_id`**: compact, but the database cannot check
  that the id exists (no real foreign key).

## Consequences

- A recipe is read in one place, in the order it is made.
- The cost query needs two `LEFT JOIN`s and a `COALESCE` to pick the right unit cost.
- Both columns are nullable: the "exactly one" rule lives in a test (and later in a
  `CHECK` constraint in the SQL schema).
