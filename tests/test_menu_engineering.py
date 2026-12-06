"""Domain tests for menu engineering (M5, Kasavana & Smith).

Expected classes are the owner's: 12 months of sample sales, 15 pizzas on the menu,
popularity threshold (1 / 15) x 0.70 = 4.67%, sales-weighted average margin 7.70 €.
"""

import duckdb
import pandas as pd
import pytest
from helpers import add_rows, write_dataset

from food_cost.db import SAMPLE_DIR, connect
from food_cost.generate_sample import build_catalog


@pytest.fixture
def con():
    return connect()


def classes(con) -> dict[str, str]:
    rows = con.execute("SELECT recipe_id, menu_class FROM menu_engineering").fetchall()
    return dict(rows)


def set_period(con, start: str | None, end: str | None) -> None:
    con.execute("UPDATE settings SET period_start = ?, period_end = ?", [start, end])


# --- Whole year -----------------------------------------------------------------------------


def test_thresholds_over_the_whole_year(con):
    row = con.execute(
        "SELECT DISTINCT popularity_threshold, weighted_avg_cm FROM menu_engineering"
    ).fetchall()
    assert len(row) == 1
    threshold, weighted_avg_cm = row[0]
    assert threshold == pytest.approx(0.0467, abs=0.0001)  # (1 / 15) x 0.70
    assert weighted_avg_cm == pytest.approx(7.70, abs=0.005)


def test_classes_over_the_whole_year(con):
    assert classes(con) == {
        "capricciosa": "Star",
        "bufalina": "Star",
        "salsiccia_friarielli": "Star",
        "crudo_rucola": "Star",
        "bufala_crudo": "Star",
        "quattro_formaggi": "Star",
        "margherita": "Plowhorse",
        "diavola": "Plowhorse",
        "prosciutto": "Plowhorse",
        "funghi": "Plowhorse",  # 4.70% share, just above the 4.67% threshold
        "della_casa": "Puzzle",
        "boscaiola": "Puzzle",
        "calzone": "Dog",
        "marinara": "Dog",
        "napoli": "Dog",
    }


def test_shares_add_up_to_100_percent(con):
    total = con.execute("SELECT sum(popularity_share) FROM menu_engineering").fetchall()[0][0]
    assert total == pytest.approx(1.0)


def test_every_class_has_a_recommended_action(con):
    missing = con.execute(
        "SELECT count(*) FROM menu_engineering WHERE recommended_action IS NULL"
    ).fetchall()[0][0]
    assert missing == 0


# --- Analysis period ----------------------------------------------------------------------


def test_period_limits_the_sales(con):
    set_period(con, "2026-07-01", "2026-07-31")
    total = con.execute("SELECT sum(qty_sold) FROM menu_engineering").fetchall()[0][0]
    direct = con.execute(
        "SELECT sum(qty_sold) FROM sales WHERE date BETWEEN '2026-07-01' AND '2026-07-31'"
    ).fetchall()[0][0]
    assert total == direct == 2074


def test_funghi_is_a_dog_in_summer(con):
    # June-August: funghi drops to a 4.64% share, below the 4.67% threshold
    set_period(con, "2026-06-01", "2026-08-31")
    assert classes(con)["funghi"] == "Dog"


def test_period_without_sales_has_no_classes(con):
    set_period(con, "2030-01-01", "2030-01-31")
    assert set(classes(con).values()) == {None}


def test_period_must_not_end_before_it_starts(con):
    with pytest.raises(duckdb.ConstraintException):
        set_period(con, "2026-08-01", "2026-07-01")


def test_higher_popularity_factor_makes_funghi_a_dog(con):
    # factor 1.0: threshold = 1 / 15 = 6.67%, funghi (4.70%) is no longer popular
    con.execute("UPDATE settings SET popularity_factor = 1.0")
    assert classes(con)["funghi"] == "Dog"


# --- A new pizza with no sales -----------------------------------------------------------


@pytest.fixture
def con_with_new_pizza(tmp_path):
    """Sample data + "nuova", a pizza just added to the menu with no sales yet."""
    tables = build_catalog()
    tables["recipes"] = add_rows(
        tables["recipes"],
        [{"id": "nuova", "name": "Nuova", "category": "classic", "menu_price": 30.0}],
    )
    tables["recipe_items"] = add_rows(
        tables["recipe_items"], [{"recipe_id": "nuova", "preparation_id": "impasto", "qty": 1}]
    )
    sales = pd.read_csv(SAMPLE_DIR / "sales.csv")
    return connect(write_dataset(tmp_path, tables, sales))


@pytest.mark.parametrize(
    ("start", "end"),
    [
        (None, None),  # whole year
        ("2026-07-01", "2026-07-31"),  # a chosen period, as the dashboard will do
    ],
)
def test_new_pizza_without_sales_is_visible_but_not_classified(con_with_new_pizza, start, end):
    # With a period set, a filter on sales in WHERE instead of ON would silently turn the
    # LEFT JOIN into an inner join and make the new pizza disappear from the view.
    set_period(con_with_new_pizza, start, end)
    new = con_with_new_pizza.execute(
        "SELECT qty_sold, menu_class, recommended_action "
        "FROM menu_engineering WHERE recipe_id = 'nuova'"
    ).fetchall()
    assert new == [(0, None, "No sales in the period: too early to classify")]


def test_new_pizza_does_not_lower_the_threshold(con_with_new_pizza):
    # Still 15 pizzas sold: (1 / 15) x 0.70, so the other classes do not change
    threshold = con_with_new_pizza.execute(
        "SELECT DISTINCT popularity_threshold FROM menu_engineering"
    ).fetchall()
    assert threshold == [(pytest.approx(0.70 / 15),)]
    assert classes(con_with_new_pizza)["funghi"] == "Plowhorse"
