"""Domain tests for food cost %, contribution margin and suggested prices (M4).

Expected values are the owner's hand calculations. Menu prices include 10% VAT, so
every percentage and margin is computed on the net price (menu_price / 1.10).
"""

import duckdb
import pytest

from food_cost.db import connect

HALF_CENT = 0.005
TENTH_OF_A_POINT = 0.001  # 0.1 percentage points, food_cost_pct is a fraction


@pytest.fixture
def con():
    # Function scope: some tests change the settings, each test gets a fresh database
    return connect()


def margins(con, recipe_id: str) -> dict:
    row = con.execute("SELECT * FROM recipe_margins WHERE recipe_id = ?", [recipe_id])
    columns = [c[0] for c in row.description]
    return dict(zip(columns, row.fetchall()[0], strict=True))


def flagged(con) -> set[str]:
    rows = con.execute("SELECT recipe_id FROM recipe_margins WHERE above_threshold")
    return {r[0] for r in rows.fetchall()}


# --- Food cost % and contribution margin --------------------------------------------------


def test_margherita(con):
    m = margins(con, "margherita")
    assert m["net_price"] == pytest.approx(7.73, abs=HALF_CENT)  # 8.50 / 1.10
    assert m["food_cost_pct"] == pytest.approx(0.137, abs=TENTH_OF_A_POINT)
    assert m["contribution_margin"] == pytest.approx(6.67, abs=HALF_CENT)


def test_marinara(con):
    m = margins(con, "marinara")
    assert m["food_cost_pct"] == pytest.approx(0.056, abs=TENTH_OF_A_POINT)
    assert m["contribution_margin"] == pytest.approx(5.58, abs=HALF_CENT)


def test_every_pizza_has_margins(con):
    rows = con.execute(
        "SELECT count(*) FROM recipe_margins WHERE food_cost_pct > 0 AND contribution_margin > 0"
    ).fetchall()
    assert rows[0][0] == 15


# --- Threshold and suggested price ----------------------------------------------------------


def test_only_bufala_crudo_is_above_the_default_25_percent(con):
    assert flagged(con) == {"bufala_crudo"}


def test_lower_threshold_flags_more_pizzas(con):
    con.execute("UPDATE settings SET food_cost_threshold = 0.20")
    assert flagged(con) == {"bufala_crudo", "crudo_rucola", "capricciosa", "prosciutto"}


def test_suggested_price_for_bufala_crudo(con):
    # 3.3845 / 0.25 = 13.54 net -> x 1.10 VAT = 14.89 -> rounded up to 0.50 = 15.00
    assert margins(con, "bufala_crudo")["suggested_menu_price"] == pytest.approx(15.00)


def test_suggested_price_with_a_20_percent_target(con):
    # 3.3845 / 0.20 = 16.92 net -> x 1.10 VAT = 18.61 -> rounded up to 0.50 = 19.00
    con.execute("UPDATE settings SET food_cost_target = 0.20")
    assert margins(con, "bufala_crudo")["suggested_menu_price"] == pytest.approx(19.00)


def test_suggested_price_brings_food_cost_to_the_target(con):
    price = margins(con, "bufala_crudo")["suggested_menu_price"]
    cost = margins(con, "bufala_crudo")["ingredient_cost"]
    assert cost / (price / 1.10) <= 0.25


def test_no_suggested_price_below_the_threshold(con):
    assert margins(con, "margherita")["suggested_menu_price"] is None


# --- Settings are validated ------------------------------------------------------------------


@pytest.mark.parametrize(
    "bad_update",
    [
        "UPDATE settings SET food_cost_threshold = 1.5",
        "UPDATE settings SET vat_rate = -0.1",
        "UPDATE settings SET price_rounding = 0",
        "INSERT INTO settings SELECT 2, * EXCLUDE (id) FROM settings",  # a second row
    ],
)
def test_invalid_settings_are_rejected(con, bad_update):
    with pytest.raises(duckdb.ConstraintException):
        con.execute(bad_update)
