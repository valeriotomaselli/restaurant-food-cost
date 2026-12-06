"""Helpers shared by the tests: build small datasets as CSV files in a temp folder."""

from pathlib import Path

import pandas as pd

ONE_SALE = pd.DataFrame([{"date": "2026-01-01", "recipe_id": "margherita", "qty_sold": 1}])


def write_dataset(
    folder: Path, tables: dict[str, pd.DataFrame], sales: pd.DataFrame = ONE_SALE
) -> Path:
    """Write a catalog and its sales (default: one sale) as CSV files in ``folder``."""
    for name, df in {**tables, "sales": sales}.items():
        df.to_csv(folder / f"{name}.csv", index=False)
    return folder


def add_rows(df: pd.DataFrame, rows: list[dict]) -> pd.DataFrame:
    return pd.concat([df, pd.DataFrame(rows)], ignore_index=True)
