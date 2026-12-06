# 0016 — One in-memory database per dashboard visitor, locked after loading

- **Status:** Accepted
- **Date:** 2026-12-06

## Context

The dashboard will be online (M7). Filters change `settings` with `UPDATE`, so the
database holds state. Streamlit can keep an object shared by every visitor
(`st.cache_resource`) or one per visitor (`st.session_state`).

## Decision

- Each visitor gets **their own** in-memory database (`st.session_state`), built by
  `food_cost.db.connect()`.
- After loading, `connect()` **locks** the connection: no file or URL access
  (`enable_external_access = false`), no extension download or autoload, and
  `lock_configuration = true` so no query can undo it.
- `settings` is changed only through `food_cost.dashboard.update_settings()`: values as
  query parameters, column names from a fixed list.

## Alternatives considered

- **One shared connection**: a single load, but one visitor's filters and simulations
  would change what every other visitor sees.

## Consequences

- Visitors cannot affect each other.
- Each visitor loads the CSV files once (milliseconds and a few MB with this data); to
  be reviewed with large real data (M8).
- Defence in depth: even a query built by mistake from user input could not read files
  on the server.
