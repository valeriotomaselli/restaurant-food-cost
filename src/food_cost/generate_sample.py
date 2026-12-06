"""Generate a realistic, fully synthetic sample dataset for a pizzeria.

All names, suppliers and prices are invented (but plausible for an Italian pizzeria
in 2026). Nothing here comes from a real business.

Conventions:
- Purchase prices (``pack_price``) are VAT-excluded: the business deducts input VAT.
- Menu prices (``menu_price``) are VAT-included, as printed on an Italian menu.
- Quantities are in the unit of the ingredient (g, ml) or of the preparation's
  yield (e.g. 1 dough ball = 1 "pz").

Sales are random but reproducible: the same seed always gives the same data.

Run it with::

    uv run python -m food_cost.generate_sample
"""

from pathlib import Path

import numpy as np
import pandas as pd

SAMPLE_DIR = Path(__file__).resolve().parents[2] / "data" / "sample"

# --------------------------------------------------------------------------------------
# Ingredients
# (id, name, unit, supplier, pack_price €, pack_size, waste_pct)
# --------------------------------------------------------------------------------------
INGREDIENTS = [
    ("farina_00", "Farina tipo 00 (W 300)", "g", "mill", 24.00, 25_000, 0.01),
    ("acqua", "Acqua", "ml", "utility", 2.50, 1_000_000, 0.00),
    ("sale", "Sale fino", "g", "wholesaler", 0.40, 1_000, 0.00),
    ("lievito", "Lievito di birra fresco", "g", "wholesaler", 1.80, 500, 0.05),
    ("pelati", "Pomodori pelati", "g", "wholesaler", 3.20, 2_500, 0.02),
    ("pomodorini", "Pomodorini ciliegino", "g", "greengrocer", 4.00, 1_000, 0.05),
    ("fiordilatte", "Fior di latte", "g", "dairy", 25.50, 3_000, 0.05),
    ("bufala", "Mozzarella di bufala", "g", "dairy", 14.00, 1_000, 0.08),
    ("provola", "Provola affumicata", "g", "dairy", 9.00, 1_000, 0.03),
    ("gorgonzola", "Gorgonzola", "g", "dairy", 15.00, 1_500, 0.03),
    ("parmigiano", "Parmigiano grattugiato", "g", "dairy", 18.00, 1_000, 0.02),
    ("ricotta", "Ricotta", "g", "dairy", 7.50, 1_500, 0.03),
    ("olio_evo", "Olio extravergine d'oliva", "ml", "wholesaler", 45.00, 5_000, 0.02),
    ("basilico", "Basilico fresco", "g", "greengrocer", 1.50, 100, 0.20),
    ("origano", "Origano secco", "g", "wholesaler", 6.00, 500, 0.00),
    ("aglio", "Aglio", "g", "greengrocer", 5.00, 1_000, 0.15),
    ("prosciutto_cotto", "Prosciutto cotto", "g", "deli", 12.00, 1_000, 0.03),
    ("prosciutto_crudo", "Prosciutto crudo", "g", "deli", 22.00, 1_000, 0.05),
    ("salame_piccante", "Salame piccante", "g", "deli", 15.00, 1_000, 0.03),
    ("salsiccia", "Salsiccia", "g", "deli", 9.50, 1_000, 0.02),
    ("funghi", "Funghi champignon", "g", "greengrocer", 4.50, 1_000, 0.10),
    ("carciofi", "Carciofini sott'olio", "g", "wholesaler", 14.00, 2_000, 0.05),
    ("olive_nere", "Olive nere denocciolate", "g", "wholesaler", 7.00, 1_000, 0.02),
    ("acciughe", "Acciughe sott'olio", "g", "wholesaler", 14.00, 500, 0.03),
    ("capperi", "Capperi", "g", "wholesaler", 5.00, 500, 0.00),
    ("friarielli", "Friarielli", "g", "greengrocer", 7.00, 1_000, 0.05),
    ("rucola", "Rucola", "g", "greengrocer", 4.00, 500, 0.15),
]

# --------------------------------------------------------------------------------------
# Preparations (semi-finished products made in-house)
# (id, name, yield_qty, yield_unit, waste_pct)
# --------------------------------------------------------------------------------------
PREPARATIONS = [
    # ~16.8 kg of dough / 220 g per ball ≈ 76 balls; ~5% of balls unsold at closing time
    ("impasto", "Impasto (panetti da 220 g)", 76, "pz", 0.05),
    # Raw Neapolitan-style sauce: crushed tomatoes, salt, oil, basil
    ("salsa", "Salsa di pomodoro", 2_500, "g", 0.05),
]

# (preparation_id, kind, component_id, qty): kind is "ing" (ingredient) or "prep"
# (another preparation, e.g. a spicy sauce made from the tomato sauce). The sample
# data has no nested preparations yet, but the schema supports them (ADR 0012).
PREPARATION_ITEMS = [
    ("impasto", "ing", "farina_00", 10_000),
    ("impasto", "ing", "acqua", 6_500),
    ("impasto", "ing", "sale", 300),
    ("impasto", "ing", "lievito", 20),
    ("salsa", "ing", "pelati", 2_500),
    ("salsa", "ing", "sale", 15),
    ("salsa", "ing", "olio_evo", 20),
    ("salsa", "ing", "basilico", 5),
]

# --------------------------------------------------------------------------------------
# Recipes (the pizzas on the menu)
# (id, name, category, menu_price € VAT-included)
# --------------------------------------------------------------------------------------
RECIPES = [
    ("marinara", "Marinara", "classic", 6.50),
    ("margherita", "Margherita", "classic", 8.50),
    ("funghi", "Funghi", "classic", 9.00),
    ("napoli", "Napoli", "classic", 9.00),
    ("diavola", "Diavola", "classic", 9.50),
    ("prosciutto", "Prosciutto", "classic", 9.50),
    ("calzone", "Calzone ripieno", "classic", 10.00),
    ("bufalina", "Bufalina", "classic", 11.00),
    ("capricciosa", "Capricciosa", "classic", 11.00),
    ("quattro_formaggi", "Quattro formaggi", "white", 11.00),
    ("salsiccia_friarielli", "Salsiccia e friarielli", "white", 11.50),
    ("boscaiola", "Boscaiola", "white", 12.00),
    ("crudo_rucola", "Crudo, rucola e grana", "special", 13.00),
    ("bufala_crudo", "Bufala e crudo", "special", 14.50),
    ("della_casa", "Della casa", "special", 15.00),
]

# Components shared by almost every pizza
DOUGH = ("prep", "impasto", 1)
SAUCE = ("prep", "salsa", 80)
FDL = ("ing", "fiordilatte", 80)
OIL = ("ing", "olio_evo", 5)

# recipe_id -> list of (kind, component_id, qty); kind is "ing" or "prep"
RECIPE_COMPONENTS = {
    "marinara": [DOUGH, SAUCE, ("ing", "aglio", 3), ("ing", "origano", 1), OIL],
    "margherita": [DOUGH, SAUCE, FDL, ("ing", "basilico", 2), OIL],
    "funghi": [DOUGH, SAUCE, FDL, ("ing", "funghi", 60), OIL],
    "napoli": [
        DOUGH,
        SAUCE,
        FDL,
        ("ing", "acciughe", 15),
        ("ing", "capperi", 5),
        ("ing", "origano", 1),
        OIL,
    ],
    "diavola": [DOUGH, SAUCE, FDL, ("ing", "salame_piccante", 40), OIL],
    "prosciutto": [DOUGH, SAUCE, FDL, ("ing", "prosciutto_cotto", 60), OIL],
    "calzone": [
        DOUGH,
        ("prep", "salsa", 40),
        ("ing", "fiordilatte", 60),
        ("ing", "ricotta", 80),
        ("ing", "prosciutto_cotto", 50),
        OIL,
    ],
    "bufalina": [DOUGH, SAUCE, ("ing", "bufala", 100), ("ing", "basilico", 2), OIL],
    "capricciosa": [
        DOUGH,
        SAUCE,
        FDL,
        ("ing", "prosciutto_cotto", 40),
        ("ing", "funghi", 40),
        ("ing", "carciofi", 40),
        ("ing", "olive_nere", 15),
        OIL,
    ],
    "quattro_formaggi": [
        DOUGH,
        FDL,
        ("ing", "gorgonzola", 40),
        ("ing", "provola", 40),
        ("ing", "parmigiano", 15),
        OIL,
    ],
    "salsiccia_friarielli": [
        DOUGH,
        ("ing", "provola", 90),
        ("ing", "salsiccia", 60),
        ("ing", "friarielli", 60),
        OIL,
    ],
    "boscaiola": [
        DOUGH,
        FDL,
        ("ing", "salsiccia", 50),
        ("ing", "funghi", 50),
        ("ing", "parmigiano", 10),
        OIL,
    ],
    "crudo_rucola": [
        DOUGH,
        SAUCE,
        FDL,
        ("ing", "prosciutto_crudo", 50),
        ("ing", "rucola", 15),
        ("ing", "parmigiano", 10),
        OIL,
    ],
    "bufala_crudo": [
        DOUGH,
        ("ing", "pomodorini", 60),
        ("ing", "bufala", 100),
        ("ing", "prosciutto_crudo", 60),
        ("ing", "basilico", 2),
        OIL,
    ],
    "della_casa": [
        DOUGH,
        ("ing", "provola", 80),
        ("ing", "salsiccia", 50),
        ("ing", "funghi", 40),
        ("ing", "pomodorini", 40),
        ("ing", "parmigiano", 10),
        ("ing", "rucola", 10),
        OIL,
    ],
}


# --------------------------------------------------------------------------------------
# Sales
# --------------------------------------------------------------------------------------
SALES_START = "2025-12-01"
SALES_END = "2026-11-30"
SEED = 42

# Average pizzas sold per day, by weekday (Monday = 0). Open 7 days a week.
WEEKDAY_MEAN = {0: 30, 1: 30, 2: 35, 3: 45, 4: 75, 5: 90, 6: 70}

# Seasonality: busy summer, quiet August (holidays) and December. Other months = 1.0
MONTH_FACTOR = {6: 1.25, 7: 1.25, 8: 0.75, 12: 0.75}

# Share of total pizzas sold (sums to 1.0)
POPULARITY = {
    "margherita": 0.22,
    "diavola": 0.10,
    "capricciosa": 0.08,
    "bufalina": 0.08,
    "prosciutto": 0.07,
    "salsiccia_friarielli": 0.07,
    "crudo_rucola": 0.06,
    "funghi": 0.05,
    "quattro_formaggi": 0.05,
    "bufala_crudo": 0.05,
    "calzone": 0.04,
    "della_casa": 0.04,
    "marinara": 0.03,
    "napoli": 0.03,
    "boscaiola": 0.03,
}

# How much the daily mix can drift from POPULARITY: higher = more stable
MIX_STABILITY = 300


def expected_daily_pizzas(day: pd.Timestamp) -> float:
    """Average number of pizzas expected on a given day (weekday x month)."""
    return WEEKDAY_MEAN[day.weekday()] * MONTH_FACTOR.get(day.month, 1.0)


def build_sales(seed: int = SEED) -> pd.DataFrame:
    """Daily sales per pizza: one row per (date, recipe_id), zeros included.

    Each day:
    1. total pizzas ~ Poisson(expected_daily_pizzas): realistic random counts;
    2. the day's mix drifts a little around POPULARITY (Dirichlet);
    3. the total is split among pizzas according to that mix (multinomial).
    """
    rng = np.random.default_rng(seed)
    recipe_ids = list(POPULARITY)
    shares = np.array(list(POPULARITY.values()))

    rows = []
    for day in pd.date_range(SALES_START, SALES_END, freq="D"):
        total = rng.poisson(expected_daily_pizzas(day))
        mix = rng.dirichlet(shares * MIX_STABILITY)
        sold = rng.multinomial(total, mix)
        for recipe_id, qty in zip(recipe_ids, sold, strict=True):
            rows.append({"date": day.date(), "recipe_id": recipe_id, "qty_sold": int(qty)})
    return pd.DataFrame(rows)


def build_preparation_items() -> pd.DataFrame:
    """One row per preparation component.

    Exactly one of ``ingredient_id`` / ``sub_preparation_id`` is filled in each row.
    """
    rows = [
        {
            "preparation_id": preparation_id,
            "ingredient_id": component_id if kind == "ing" else None,
            "sub_preparation_id": component_id if kind == "prep" else None,
            "qty": qty,
        }
        for preparation_id, kind, component_id, qty in PREPARATION_ITEMS
    ]
    return pd.DataFrame(
        rows, columns=["preparation_id", "ingredient_id", "sub_preparation_id", "qty"]
    )


def build_recipe_items() -> pd.DataFrame:
    """Flatten RECIPE_COMPONENTS into one row per component.

    Exactly one of ``ingredient_id`` / ``preparation_id`` is filled in each row.
    """
    rows = []
    for recipe_id, components in RECIPE_COMPONENTS.items():
        for kind, component_id, qty in components:
            rows.append(
                {
                    "recipe_id": recipe_id,
                    "ingredient_id": component_id if kind == "ing" else None,
                    "preparation_id": component_id if kind == "prep" else None,
                    "qty": qty,
                }
            )
    return pd.DataFrame(rows)


def build_catalog() -> dict[str, pd.DataFrame]:
    """Return every catalog table as a DataFrame, keyed by table name."""
    return {
        "ingredients": pd.DataFrame(
            INGREDIENTS,
            columns=["id", "name", "unit", "supplier", "pack_price", "pack_size", "waste_pct"],
        ),
        "preparations": pd.DataFrame(
            PREPARATIONS, columns=["id", "name", "yield_qty", "yield_unit", "waste_pct"]
        ),
        "preparation_items": build_preparation_items(),
        "recipes": pd.DataFrame(RECIPES, columns=["id", "name", "category", "menu_price"]),
        "recipe_items": build_recipe_items(),
    }


def write_sample(out_dir: Path = SAMPLE_DIR) -> list[Path]:
    """Write catalog and sales to ``<out_dir>/<table>.csv`` and return the paths."""
    out_dir.mkdir(parents=True, exist_ok=True)
    tables = {**build_catalog(), "sales": build_sales()}
    paths = []
    for name, df in tables.items():
        path = out_dir / f"{name}.csv"
        df.to_csv(path, index=False)
        paths.append(path)
    return paths


def main() -> None:
    for path in write_sample():
        print(f"wrote {path}")


if __name__ == "__main__":
    main()
