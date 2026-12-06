"""Queries behind the Streamlit dashboard (M6).

Every number comes from the SQL views (ADR 0010); this module only selects, combines
and returns them as pandas DataFrames or dicts. It does not import Streamlit, so it is
tested with pytest like the rest of the project.
"""

from dataclasses import dataclass
from datetime import date

import duckdb
import pandas as pd

# The only `settings` columns the dashboard may change. Column names cannot be query
# parameters, so they are checked against this fixed list (ADR 0016).
SETTINGS_COLUMNS = (
    "vat_rate",
    "food_cost_threshold",
    "food_cost_target",
    "price_rounding",
    "popularity_factor",
    "period_start",
    "period_end",
)


def update_settings(con: duckdb.DuckDBPyConnection, **values) -> None:
    """Change business parameters, e.g. ``update_settings(con, food_cost_threshold=0.22)``.

    Values are passed as query parameters, never pasted into the SQL text.
    Invalid values are rejected by the CHECK rules of the table.
    """
    unknown = set(values) - set(SETTINGS_COLUMNS)
    if unknown:
        raise ValueError(f"unknown settings: {sorted(unknown)}")
    if not values:
        return
    assignments = ", ".join(f"{column} = ?" for column in values)
    con.execute(f"UPDATE settings SET {assignments}", list(values.values()))


def get_settings(con: duckdb.DuckDBPyConnection) -> dict:
    result = con.execute(f"SELECT {', '.join(SETTINGS_COLUMNS)} FROM settings")
    return dict(zip(SETTINGS_COLUMNS, result.fetchall()[0], strict=True))


def sales_date_range(con: duckdb.DuckDBPyConnection) -> tuple[date, date]:
    """First and last day with sales: the limits of the period filter."""
    first, last = con.execute("SELECT min(date), max(date) FROM sales").fetchall()[0]
    return first, last


def kpis(con: duckdb.DuckDBPyConnection) -> dict:
    """Headline numbers for the analysis period.

    ``avg_food_cost_pct`` is weighted by sales: cost of the pizzas sold / net revenue.
    It is ``None`` when the period has no sales.
    """
    row = con.execute(
        """
        SELECT
            SUM(e.qty_sold) AS pizzas_sold,
            SUM(e.qty_sold * m.net_price) AS net_revenue,
            SUM(e.qty_sold * m.ingredient_cost) AS ingredient_cost,
            SUM(e.total_contribution) AS total_contribution,
            COUNT(*) FILTER (WHERE m.above_threshold) AS pizzas_above_threshold
        FROM menu_engineering AS e
        JOIN recipe_margins AS m USING (recipe_id)
        """
    ).fetchall()[0]
    pizzas_sold, net_revenue, ingredient_cost, total_contribution, above = row
    return {
        "pizzas_sold": int(pizzas_sold),
        "net_revenue": net_revenue,
        "avg_food_cost_pct": ingredient_cost / net_revenue if net_revenue else None,
        "total_contribution": total_contribution,
        "pizzas_above_threshold": above,
    }


def pizza_table(con: duckdb.DuckDBPyConnection) -> pd.DataFrame:
    """One row per pizza: price, cost, margins and menu engineering class."""
    return con.execute(
        """
        SELECT
            m.recipe_id,
            m.name,
            m.menu_price,
            m.ingredient_cost,
            m.food_cost_pct,
            m.contribution_margin,
            m.above_threshold,
            m.suggested_menu_price,
            e.qty_sold,
            e.popularity_share,
            e.menu_class,
            e.recommended_action
        FROM recipe_margins AS m
        JOIN menu_engineering AS e USING (recipe_id)
        ORDER BY m.food_cost_pct DESC
        """
    ).df()


def menu_engineering_thresholds(con: duckdb.DuckDBPyConnection) -> tuple[float, float]:
    """(popularity threshold, sales-weighted average margin): the lines of the matrix."""
    threshold, avg_cm = con.execute(
        "SELECT max(popularity_threshold), max(weighted_avg_cm) FROM menu_engineering"
    ).fetchall()[0]
    return threshold, avg_cm


def cost_lines(con: duckdb.DuckDBPyConnection, recipe_id: str) -> pd.DataFrame:
    """The ingredients and preparations of one pizza, with their cost."""
    return con.execute(
        """
        SELECT component_name, component_type, qty, unit, unit_cost, line_cost
        FROM recipe_cost_lines
        WHERE recipe_id = ?
        ORDER BY line_cost DESC
        """,
        [recipe_id],
    ).df()


def ingredients(con: duckdb.DuckDBPyConnection) -> pd.DataFrame:
    return con.execute(
        "SELECT id, name, unit, pack_price, pack_size FROM ingredients ORDER BY name"
    ).df()


@dataclass
class Simulation:
    pizzas: pd.DataFrame  # one row per pizza, "_before" and "_after" columns
    kpis_before: dict
    kpis_after: dict


# Columns compared before / after in a simulation
_COMPARED = [
    "menu_price",
    "ingredient_cost",
    "food_cost_pct",
    "contribution_margin",
    "above_threshold",
    "suggested_menu_price",
    "menu_class",
]


def simulate(
    con: duckdb.DuckDBPyConnection,
    ingredient_changes: dict[str, float] | None = None,
    menu_prices: dict[str, float] | None = None,
) -> Simulation:
    """What-if (ADR 0015): ingredient price changes and/or new menu prices.

    ``ingredient_changes``: ingredient id -> change, e.g. ``{"fiordilatte": 0.15}`` (+15%).
    ``menu_prices``: pizza id -> new menu price (VAT included), e.g. ``{"margherita": 9.0}``.

    The changes are written inside a transaction that is always rolled back, so the
    database is unchanged afterwards. Sales volumes are assumed to stay the same.
    """
    before, kpis_before = pizza_table(con), kpis(con)
    con.execute("BEGIN TRANSACTION")
    try:
        if ingredient_changes:
            con.executemany(
                "INSERT INTO ingredient_price_changes VALUES (?, ?)",
                list(ingredient_changes.items()),
            )
        if menu_prices:
            con.executemany(
                "INSERT INTO menu_price_changes VALUES (?, ?)", list(menu_prices.items())
            )
        after, kpis_after = pizza_table(con), kpis(con)
    finally:
        con.execute("ROLLBACK")

    pizzas = before[["recipe_id", "name", *_COMPARED]].merge(
        after[["recipe_id", *_COMPARED]], on="recipe_id", suffixes=("_before", "_after")
    )
    pizzas["newly_above_threshold"] = (
        pizzas["above_threshold_after"] & ~pizzas["above_threshold_before"]
    )
    pizzas = pizzas.sort_values("food_cost_pct_after", ascending=False, ignore_index=True)
    return Simulation(pizzas, kpis_before, kpis_after)
