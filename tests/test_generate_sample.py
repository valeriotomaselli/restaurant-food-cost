"""Data-quality tests for the synthetic sample catalog."""

import pandas as pd
import pytest

from food_cost.generate_sample import (
    MONTH_FACTOR,
    POPULARITY,
    SEED,
    build_catalog,
    build_sales,
)


@pytest.fixture(scope="module")
def catalog():
    return build_catalog()


def test_ids_are_unique(catalog):
    for table in ["ingredients", "preparations", "recipes"]:
        ids = catalog[table]["id"]
        assert ids.is_unique, f"duplicate ids in {table}: {ids[ids.duplicated()].tolist()}"


def test_foreign_keys_point_to_existing_rows(catalog):
    ingredient_ids = set(catalog["ingredients"]["id"])
    preparation_ids = set(catalog["preparations"]["id"])
    recipe_ids = set(catalog["recipes"]["id"])

    prep_items = catalog["preparation_items"]
    assert set(prep_items["preparation_id"]) <= preparation_ids
    assert set(prep_items["ingredient_id"].dropna()) <= ingredient_ids
    assert set(prep_items["sub_preparation_id"].dropna()) <= preparation_ids

    recipe_items = catalog["recipe_items"]
    assert set(recipe_items["recipe_id"]) <= recipe_ids
    assert set(recipe_items["ingredient_id"].dropna()) <= ingredient_ids
    assert set(recipe_items["preparation_id"].dropna()) <= preparation_ids


def test_each_recipe_item_has_exactly_one_component(catalog):
    items = catalog["recipe_items"]
    has_ingredient = items["ingredient_id"].notna()
    has_preparation = items["preparation_id"].notna()
    # "!=" between two booleans is an XOR: True only when exactly one is True
    assert (has_ingredient != has_preparation).all()


def test_each_preparation_item_has_exactly_one_component(catalog):
    items = catalog["preparation_items"]
    assert (items["ingredient_id"].notna() != items["sub_preparation_id"].notna()).all()


def test_every_recipe_has_components(catalog):
    assert set(catalog["recipes"]["id"]) == set(catalog["recipe_items"]["recipe_id"])


def test_values_are_valid(catalog):
    ingredients = catalog["ingredients"]
    assert (ingredients["pack_price"] > 0).all()
    assert (ingredients["pack_size"] > 0).all()
    assert (catalog["preparations"]["yield_qty"] > 0).all()
    assert (catalog["preparation_items"]["qty"] > 0).all()
    assert (catalog["recipe_items"]["qty"] > 0).all()
    assert (catalog["recipes"]["menu_price"] > 0).all()

    # waste_pct must be < 1: the unit cost divides by (1 - waste_pct)
    for table in ["ingredients", "preparations"]:
        waste = catalog[table]["waste_pct"]
        assert ((waste >= 0) & (waste < 1)).all(), f"invalid waste_pct in {table}"


# --- Sales ---------------------------------------------------------------------------


@pytest.fixture(scope="module")
def sales():
    return build_sales()


def daily_totals(sales):
    """Total pizzas per day, with weekday and month columns."""
    totals = sales.groupby("date")["qty_sold"].sum().to_frame("pizzas")
    dates = pd.to_datetime(totals.index)
    totals["weekday"] = dates.day_of_week
    totals["month"] = dates.month
    return totals


def test_sales_are_reproducible(sales):
    pd.testing.assert_frame_equal(sales, build_sales())
    assert not sales.equals(build_sales(seed=SEED + 1))


def test_sales_values_are_valid(sales, catalog):
    assert set(sales["recipe_id"]) == set(catalog["recipes"]["id"])
    assert (sales["qty_sold"] >= 0).all()
    assert pd.api.types.is_integer_dtype(sales["qty_sold"])
    assert not sales.duplicated(["date", "recipe_id"]).any()


def test_popularity_shares_sum_to_one():
    assert sum(POPULARITY.values()) == pytest.approx(1.0)


def test_weekday_volumes_match_the_owner(sales):
    totals = daily_totals(sales)
    normal_months = totals[~totals["month"].isin(MONTH_FACTOR)]
    mean_by_weekday = normal_months.groupby("weekday")["pizzas"].mean()
    assert 80 <= mean_by_weekday[5] <= 100  # Saturday
    assert 20 <= mean_by_weekday[1] <= 40  # Tuesday


def test_seasonality(sales):
    mean_by_month = daily_totals(sales).groupby("month")["pizzas"].mean()
    summer = mean_by_month[[6, 7]].mean()
    normal = mean_by_month[[1, 2, 3, 4, 5, 9, 10, 11]].mean()
    quiet = mean_by_month[[8, 12]].mean()
    assert summer > normal > quiet
