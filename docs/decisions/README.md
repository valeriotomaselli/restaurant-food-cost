# Architecture Decision Records

Short records of the important decisions taken in this project: context, decision,
alternatives considered and consequences. One file per decision, never rewritten:
if a decision changes, a new ADR supersedes the old one.

| ADR | Decision | Status |
|-----|----------|--------|
| [0001](0001-record-architecture-decisions.md) | Record architecture decisions | Accepted |
| [0002](0002-recipe-items-ingredient-or-preparation.md) | `recipe_items` references an ingredient *or* a preparation | Accepted |
| [0003](0003-human-readable-ids.md) | Human-readable text ids | Accepted |
| [0004](0004-waste-on-preparations.md) | Waste percentage on preparations too | Accepted |
| [0005](0005-vat-conventions.md) | Purchase prices VAT-excluded, menu prices VAT-included | Accepted |
| [0006](0006-food-cost-alert-threshold.md) | Default food cost alert threshold: 25% | Accepted |
| [0007](0007-twelve-months-of-synthetic-sales.md) | Twelve months of reproducible synthetic sales | Accepted |
| [0008](0008-protected-main-branch.md) | Protected `main`: changes only via PR with green CI | Accepted |
| [0009](0009-pin-actions-by-sha-with-dependabot.md) | Pin third-party actions by commit SHA, updated by Dependabot | Accepted |
| [0010](0010-cost-logic-in-sql-views.md) | Cost logic in SQL views; Python only wires it together | Accepted |
| [0011](0011-in-memory-database-rebuilt-from-csv.md) | In-memory DuckDB rebuilt from the CSV files at every start | Accepted |
| [0012](0012-nested-preparations.md) | Preparations can contain other preparations | Accepted |
| [0013](0013-settings-table.md) | Business parameters in a one-row `settings` table | Accepted |
| [0014](0014-menu-engineering-period-and-rules.md) | Menu engineering: analysis period in `settings`, only pizzas sold are classified | Accepted |
| [0015](0015-what-if-simulator-tables.md) | What-if simulator: change tables inside a rolled-back transaction | Accepted |
| [0016](0016-one-database-per-visitor.md) | One in-memory database per visitor, locked after loading | Accepted |
