# 0015 — What-if simulator: change tables read by the views, inside a rolled-back transaction

- **Status:** Accepted
- **Date:** 2026-12-06

## Context

The dashboard (M6) must answer "what if": "if mozzarella goes up 15%, which pizzas go
above the threshold?" and "if the margherita costs 9 €, which class does it become?".
The answer must use exactly the same formulas as the rest of the project.

## Decision

- Two tables, empty by default:
  - `ingredient_price_changes(ingredient_id, pct_change)`: e.g. `+0.15` = +15%;
  - `menu_price_changes(recipe_id, new_menu_price)`: the simulated menu price.
- `ingredient_unit_cost` multiplies `pack_price` by `(1 + pct_change)`; `recipe_cost`
  uses the simulated menu price when there is one. Every later view (margins, menu
  engineering, suggested prices) follows automatically.
- A simulation runs **inside a transaction that is always rolled back**: read the
  "before" values, insert the changes, read the "after" values, `ROLLBACK`. The changes
  never stay in the database.
- Sales volumes are assumed unchanged by a menu price change (stated in the dashboard).

## Alternatives considered

- **Recalculate in pandas**: independent of the database, but every cost formula would
  exist twice, against ADR 0010.
- **Reload the CSV files with modified prices** in a second database: no schema change,
  but slow on every slider move and more complex code.

## Consequences

- One source of truth for real and simulated numbers.
- Two more tables in the schema, always empty outside a simulation.
- The simulator cannot predict how customers react to a new price (volumes stay the
  same): this is a limit of the tool, shown to the user.
