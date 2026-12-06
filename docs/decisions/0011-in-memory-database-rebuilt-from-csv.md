# 0011 — In-memory DuckDB database, rebuilt from the CSV files at every start

- **Status:** Accepted
- **Date:** 2026-12-06

## Context

The data is small (about 5,500 sales rows and a few dozen catalog rows) and lives in CSV
files. A database file built from them could fall out of date when a CSV changes.

## Decision

`food_cost.db.connect()` creates an **in-memory** DuckDB database, loads the CSV files
and creates the views every time it is called. The CSV files are the only source of
truth; no `.duckdb` file is produced.

## Alternatives considered

- **Database file** (`food_cost.duckdb`) built by a command: instant start-up with large
  data and usable from other tools (e.g. DBeaver), but it shows stale numbers if someone
  edits a CSV and forgets to rebuild.

## Consequences

- The numbers always match the CSV files.
- Loading takes milliseconds now; with real, larger data (M8) this decision should be
  reviewed.
- The dashboard should keep one connection per session (Streamlit cache) instead of
  reloading on every interaction.
