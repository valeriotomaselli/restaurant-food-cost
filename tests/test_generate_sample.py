"""Data-quality tests for the synthetic sample catalog."""

import pytest

from food_cost.generate_sample import build_catalog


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
    assert set(prep_items["ingredient_id"]) <= ingredient_ids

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
