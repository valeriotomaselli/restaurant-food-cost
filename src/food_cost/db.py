"""Build an in-memory DuckDB database from the CSV files (ADR 0010, ADR 0011).

This module contains no cost formulas: they live in ``sql/views.sql``. It only

1. creates the tables (``sql/schema.sql``),
2. loads the CSV files, in an order that respects the foreign keys,
3. creates the views (``sql/views.sql``),
4. checks the rules a single table constraint cannot express (cycles, empty recipes).

Usage::

    from food_cost.db import connect

    con = connect()
    con.sql("SELECT * FROM recipe_cost ORDER BY ingredient_cost").show()
"""

from pathlib import Path

import duckdb

PROJECT_ROOT = Path(__file__).resolve().parents[2]
SQL_DIR = PROJECT_ROOT / "sql"
SAMPLE_DIR = PROJECT_ROOT / "data" / "sample"

# Load order matters: a table is loaded after the tables its foreign keys point to.
TABLES = [
    "ingredients",
    "preparations",
    "preparation_items",
    "recipes",
    "recipe_items",
    "sales",
]


class InvalidDataError(ValueError):
    """The input data breaks a rule: the message says which file and which rule."""


def connect(data_dir: Path = SAMPLE_DIR) -> duckdb.DuckDBPyConnection:
    """Return an in-memory database with every table loaded and every view created.

    Raises ``InvalidDataError`` if a CSV file is missing or breaks a rule.
    """
    data_dir = Path(data_dir)
    con = duckdb.connect()  # no path = in memory: rebuilt from the CSV files every time
    con.execute((SQL_DIR / "schema.sql").read_text(encoding="utf-8"))
    for table in TABLES:
        _load_csv(con, table, data_dir / f"{table}.csv")
    con.execute((SQL_DIR / "views.sql").read_text(encoding="utf-8"))
    _check_consistency(con)
    return con


def _load_csv(con: duckdb.DuckDBPyConnection, table: str, path: Path) -> None:
    if not path.is_file():
        raise InvalidDataError(f"missing file: {path}")
    # Columns are matched by name ("BY NAME"), so their order in the CSV does not matter.
    # The path is passed as a parameter, never pasted into the SQL text.
    try:
        con.execute(
            f"INSERT INTO {table} BY NAME SELECT * FROM read_csv(?, header = true)",
            [str(path)],
        )
    except duckdb.Error as exc:
        raise InvalidDataError(f"{path.name}: {exc}") from exc


def _check_consistency(con: duckdb.DuckDBPyConnection) -> None:
    """Rules that involve several rows or tables, checked after loading."""
    errors = con.execute(
        "SELECT DISTINCT problem, path FROM preparation_tree_errors ORDER BY path"
    ).fetchall()
    if errors:
        details = "; ".join(f"{problem}: {path}" for problem, path in errors)
        raise InvalidDataError(f"preparation_items.csv: {details}")

    empty = con.execute(
        """
        SELECT id FROM preparations
        WHERE id NOT IN (SELECT preparation_id FROM preparation_unit_cost)
        UNION ALL
        SELECT id FROM recipes
        WHERE id NOT IN (SELECT recipe_id FROM recipe_items)
        ORDER BY id
        """
    ).fetchall()
    if empty:
        ids = ", ".join(row[0] for row in empty)
        raise InvalidDataError(f"preparations or recipes without any ingredient: {ids}")
