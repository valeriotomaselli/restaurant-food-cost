"""Tests for the DuckDB schema and the cost views (M3).

Expected values are the owner's hand calculations (domain tests): the code must agree
with them within half a cent, not the other way round.
"""

from itertools import pairwise
from pathlib import Path

import pandas as pd
import pytest

from food_cost.db import InvalidDataError, connect
from food_cost.generate_sample import build_catalog

HALF_CENT = 0.005


@pytest.fixture(scope="module")
def con():
    return connect()


def recipe_cost(con, recipe_id: str) -> float:
    return con.execute(
        "SELECT ingredient_cost FROM recipe_cost WHERE recipe_id = ?", [recipe_id]
    ).fetchall()[0][0]


def preparation_cost(con, preparation_id: str) -> float:
    return con.execute(
        "SELECT unit_cost FROM preparation_unit_cost WHERE preparation_id = ?",
        [preparation_id],
    ).fetchall()[0][0]


def write_dataset(folder: Path, tables: dict[str, pd.DataFrame]) -> Path:
    """Write a small dataset (catalog + one day of sales) as CSV files in ``folder``."""
    sales = pd.DataFrame([{"date": "2026-01-01", "recipe_id": "margherita", "qty_sold": 1}])
    for name, df in {**tables, "sales": sales}.items():
        df.to_csv(folder / f"{name}.csv", index=False)
    return folder


def add_rows(df: pd.DataFrame, rows: list[dict]) -> pd.DataFrame:
    return pd.concat([df, pd.DataFrame(rows)], ignore_index=True)


# --- Loading the sample data -----------------------------------------------------------


def test_loads_every_sample_row(con):
    counts = {
        table: con.execute(f"SELECT count(*) FROM {table}").fetchall()[0][0]
        for table in ["ingredients", "preparations", "recipes", "sales"]
    }
    assert counts == {"ingredients": 27, "preparations": 2, "recipes": 15, "sales": 5475}


def test_every_pizza_has_a_cost(con):
    costs = con.execute("SELECT recipe_id, ingredient_cost FROM recipe_cost").fetchall()
    assert len(costs) == 15
    assert all(cost is not None and cost > 0 for _, cost in costs)


# --- Domain tests: the owner's hand calculations ----------------------------------------


def test_margherita_costs_about_1_06(con):
    assert recipe_cost(con, "margherita") == pytest.approx(1.06, abs=HALF_CENT)


def test_marinara_costs_about_0_33(con):
    assert recipe_cost(con, "marinara") == pytest.approx(0.33, abs=HALF_CENT)


def test_dough_ball_costs_about_0_137(con):
    assert preparation_cost(con, "impasto") == pytest.approx(0.137, abs=0.0005)


def test_80_g_of_sauce_cost_about_0_12(con):
    assert 80 * preparation_cost(con, "salsa") == pytest.approx(0.12, abs=HALF_CENT)


def test_most_expensive_pizza_is_bufala_crudo(con):
    top = con.execute(
        "SELECT recipe_id, ingredient_cost FROM recipe_cost ORDER BY ingredient_cost DESC LIMIT 1"
    ).fetchall()[0]
    assert top[0] == "bufala_crudo"
    assert top[1] == pytest.approx(3.38, abs=HALF_CENT)


def test_recipe_lines_add_up_to_the_recipe_cost(con):
    lines_total = con.execute(
        "SELECT sum(line_cost) FROM recipe_cost_lines WHERE recipe_id = 'margherita'"
    ).fetchall()[0][0]
    assert lines_total == pytest.approx(recipe_cost(con, "margherita"))


def test_dearer_mozzarella_makes_the_margherita_dearer(tmp_path):
    # Fior di latte: 25.50 € -> 30.00 € per 3,000 g pack, 5% waste, 80 g on a margherita.
    # Expected increase: 4.50 / 3000 / 0.95 * 80 = 0.1263 €
    tables = build_catalog()
    ingredients = tables["ingredients"]
    ingredients.loc[ingredients["id"] == "fiordilatte", "pack_price"] = 30.0
    dearer = connect(write_dataset(tmp_path, tables))

    increase = recipe_cost(dearer, "margherita") - recipe_cost(connect(), "margherita")
    assert increase == pytest.approx(0.126, abs=0.0005)


# --- Nested preparations (ADR 0012) -----------------------------------------------------


def with_spicy_sauce(extra_items: list[dict] | None = None) -> dict[str, pd.DataFrame]:
    """Sample catalog + "salsa piccante": 450 g of sauce + 50 g of chili -> 500 g, 10% waste."""
    tables = build_catalog()
    tables["ingredients"] = add_rows(
        tables["ingredients"],
        [
            {
                "id": "peperoncino",
                "name": "Peperoncino",
                "unit": "g",
                "supplier": "wholesaler",
                "pack_price": 10.0,
                "pack_size": 1000,
                "waste_pct": 0.0,
            }
        ],
    )
    tables["preparations"] = add_rows(
        tables["preparations"],
        [
            {
                "id": "salsa_piccante",
                "name": "Salsa piccante",
                "yield_qty": 500,
                "yield_unit": "g",
                "waste_pct": 0.10,
            }
        ],
    )
    tables["preparation_items"] = add_rows(
        tables["preparation_items"],
        [
            {"preparation_id": "salsa_piccante", "sub_preparation_id": "salsa", "qty": 450},
            {"preparation_id": "salsa_piccante", "ingredient_id": "peperoncino", "qty": 50},
            *(extra_items or []),
        ],
    )
    return tables


def test_preparation_made_from_another_preparation(tmp_path):
    # (450 g x 0.0014942 €/g of sauce + 50 g x 0.01 €/g of chili) / (500 g x 0.90)
    # = (0.67239 + 0.50) / 450 = 0.0026053 €/g
    con = connect(write_dataset(tmp_path, with_spicy_sauce()))
    assert preparation_cost(con, "salsa_piccante") == pytest.approx(0.0026053, abs=1e-7)


def test_cycle_between_preparations_is_rejected(tmp_path):
    # salsa_piccante contains salsa, and now salsa contains salsa_piccante
    tables = with_spicy_sauce(
        [{"preparation_id": "salsa", "sub_preparation_id": "salsa_piccante", "qty": 10}]
    )
    with pytest.raises(InvalidDataError, match="cycle: salsa -> salsa_piccante -> salsa"):
        connect(write_dataset(tmp_path, tables))


def chain_of_preparations(levels: int) -> dict[str, pd.DataFrame]:
    """p1 contains p2, which contains p3 ... down to p<levels>, made of flour."""
    tables = build_catalog()
    ids = [f"p{n}" for n in range(1, levels + 1)]
    tables["preparations"] = add_rows(
        tables["preparations"],
        [{"id": i, "name": i, "yield_qty": 100, "yield_unit": "g", "waste_pct": 0.0} for i in ids],
    )
    items = [
        {"preparation_id": parent, "sub_preparation_id": child, "qty": 100}
        for parent, child in pairwise(ids)
    ]
    items.append({"preparation_id": ids[-1], "ingredient_id": "farina_00", "qty": 100})
    tables["preparation_items"] = add_rows(tables["preparation_items"], items)
    return tables


def test_five_levels_of_preparations_are_accepted(tmp_path):
    con = connect(write_dataset(tmp_path, chain_of_preparations(5)))
    # Every level passes 100 g on unchanged: p1 costs the same as 1 g of flour
    flour = con.execute(
        "SELECT unit_cost FROM ingredient_unit_cost WHERE ingredient_id = 'farina_00'"
    ).fetchall()[0][0]
    assert preparation_cost(con, "p1") == pytest.approx(flour)


def test_six_levels_of_preparations_are_rejected(tmp_path):
    with pytest.raises(InvalidDataError, match="too deep"):
        connect(write_dataset(tmp_path, chain_of_preparations(6)))


# --- Invalid data is rejected at load time ------------------------------------------------


def both_component_columns(tables):
    tables["recipe_items"].loc[0, "ingredient_id"] = "aglio"  # row 0 is a preparation


def waste_of_100_percent(tables):
    tables["ingredients"].loc[0, "waste_pct"] = 1.0


def unknown_ingredient(tables):
    tables["recipe_items"].loc[2, "ingredient_id"] = "tartufo"


def recipe_without_items(tables):
    tables["recipes"] = add_rows(
        tables["recipes"],
        [{"id": "vuota", "name": "Vuota", "category": "classic", "menu_price": 5.0}],
    )


@pytest.mark.parametrize(
    ("break_data", "message"),
    [
        (both_component_columns, "recipe_items.csv"),
        (waste_of_100_percent, "ingredients.csv"),
        (unknown_ingredient, "recipe_items.csv"),
        (recipe_without_items, "vuota"),
    ],
)
def test_invalid_data_is_rejected(tmp_path, break_data, message):
    tables = build_catalog()
    break_data(tables)
    with pytest.raises(InvalidDataError, match=message):
        connect(write_dataset(tmp_path, tables))


def test_missing_file_is_rejected(tmp_path):
    with pytest.raises(InvalidDataError, match="missing file"):
        connect(tmp_path)
