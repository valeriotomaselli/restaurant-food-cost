"""Tests for the dashboard queries (M6): KPIs, settings, simulator and security.

Expected values are the owner's: 12 months of sample sales.
"""

from datetime import date

import duckdb
import pytest

from food_cost import dashboard
from food_cost.db import connect

HALF_CENT = 0.005


@pytest.fixture
def con():
    return connect()


# --- KPIs ----------------------------------------------------------------------------------


def test_kpis_over_the_whole_year(con):
    kpis = dashboard.kpis(con)
    assert kpis["pizzas_sold"] == 19_385
    # weighted by sales: cost of the pizzas sold / net revenue
    assert kpis["avg_food_cost_pct"] == pytest.approx(0.183, abs=0.001)
    assert kpis["total_contribution"] == pytest.approx(149_309, abs=1)
    assert kpis["pizzas_above_threshold"] == 1


def test_kpis_follow_the_period(con):
    dashboard.update_settings(con, period_start=date(2026, 7, 1), period_end=date(2026, 7, 31))
    assert dashboard.kpis(con)["pizzas_sold"] == 2_074


def test_kpis_without_sales(con):
    dashboard.update_settings(con, period_start=date(2030, 1, 1), period_end=date(2030, 1, 31))
    kpis = dashboard.kpis(con)
    assert kpis["pizzas_sold"] == 0
    assert kpis["avg_food_cost_pct"] is None


def test_pizza_table_has_every_pizza(con):
    table = dashboard.pizza_table(con)
    assert len(table) == 15
    assert table.iloc[0]["recipe_id"] == "bufala_crudo"  # highest food cost first


# --- Settings -------------------------------------------------------------------------------


def test_update_settings_changes_the_results(con):
    dashboard.update_settings(con, food_cost_threshold=0.20)
    assert dashboard.kpis(con)["pizzas_above_threshold"] == 4
    assert dashboard.get_settings(con)["food_cost_threshold"] == 0.20


def test_update_settings_rejects_unknown_columns(con):
    # Column names cannot be query parameters: only the fixed list is allowed
    with pytest.raises(ValueError, match="unknown settings"):
        dashboard.update_settings(con, **{"vat_rate = 0; DROP TABLE sales; --": 1})


def test_update_settings_values_are_parameters(con):
    # A text value is never executed as SQL: the CHECK/type rules reject it instead
    with pytest.raises(duckdb.Error):
        dashboard.update_settings(con, vat_rate="0; DROP TABLE sales")
    assert con.execute("SELECT count(*) FROM sales").fetchall()[0][0] == 5_475


# --- What-if simulator ------------------------------------------------------------------------


def row(sim, recipe_id):
    return sim.pizzas.set_index("recipe_id").loc[recipe_id]


def test_fior_di_latte_plus_15_percent(con):
    sim = dashboard.simulate(con, {"fiordilatte": 0.15})
    margherita = row(sim, "margherita")
    assert margherita["ingredient_cost_before"] == pytest.approx(1.056, abs=HALF_CENT)
    assert margherita["ingredient_cost_after"] == pytest.approx(1.163, abs=HALF_CENT)
    # the sample menu holds: no new pizza above 25%
    assert not sim.pizzas["newly_above_threshold"].any()


def test_all_mozzarellas_plus_15_percent(con):
    sim = dashboard.simulate(con, {"fiordilatte": 0.15, "bufala": 0.15, "provola": 0.15})
    bufala_crudo = row(sim, "bufala_crudo")
    assert bufala_crudo["food_cost_pct_after"] == pytest.approx(0.274, abs=0.001)
    assert bufala_crudo["suggested_menu_price_before"] == 15.00
    assert bufala_crudo["suggested_menu_price_after"] == 16.00


def test_new_menu_price(con):
    # Margherita from 8.50 to 9.00 €: net 8.18 €, margin 8.18 - 1.06 = 7.13 €
    sim = dashboard.simulate(con, menu_prices={"margherita": 9.0})
    margherita = row(sim, "margherita")
    assert margherita["menu_price_after"] == 9.0
    assert margherita["contribution_margin_after"] == pytest.approx(7.13, abs=HALF_CENT)
    assert sim.kpis_after["total_contribution"] > sim.kpis_before["total_contribution"]


def test_simulation_leaves_the_database_unchanged(con):
    before = dashboard.kpis(con)
    dashboard.simulate(con, {"fiordilatte": 0.50}, {"margherita": 20.0})
    # approx: DuckDB sums in parallel, so the last of ~16 digits can differ between runs
    assert dashboard.kpis(con) == pytest.approx(before)
    for table in ["ingredient_price_changes", "menu_price_changes"]:
        assert con.execute(f"SELECT count(*) FROM {table}").fetchall()[0][0] == 0


def test_invalid_simulation_is_rejected_and_rolled_back(con):
    with pytest.raises(duckdb.Error):
        dashboard.simulate(con, {"fiordilatte": -1.0})  # a price cannot drop by 100%
    # the connection still works and nothing stayed behind
    assert dashboard.kpis(con)["pizzas_sold"] == 19_385


# --- Isolation and security (ADR 0016) --------------------------------------------------------


def test_two_visitors_do_not_affect_each_other():
    visitor_a, visitor_b = connect(), connect()
    dashboard.update_settings(visitor_a, food_cost_threshold=0.20)
    assert dashboard.kpis(visitor_a)["pizzas_above_threshold"] == 4
    assert dashboard.kpis(visitor_b)["pizzas_above_threshold"] == 1


def test_queries_cannot_read_files_after_loading(con):
    with pytest.raises(duckdb.PermissionException):
        con.execute("SELECT * FROM read_csv('pyproject.toml')")


def test_lock_cannot_be_undone(con):
    with pytest.raises(duckdb.Error):
        con.execute("SET enable_external_access = true")
