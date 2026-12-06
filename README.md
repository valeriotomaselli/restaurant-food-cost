# 🍕 Restaurant Food Cost

[![CI](https://github.com/valeriotomaselli/restaurant-food-cost/actions/workflows/ci.yml/badge.svg)](https://github.com/valeriotomaselli/restaurant-food-cost/actions/workflows/ci.yml)
[![Live demo](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://restaurant-food-cost.streamlit.app/)

**Know what every pizza really costs, which ones actually make money, and what a supplier
price increase will do to your margins — before it happens.**

👉 **Try the live demo: [restaurant-food-cost.streamlit.app](https://restaurant-food-cost.streamlit.app/)**
(Italian and English, synthetic data, nothing to install)

![Dashboard overview](docs/images/overview.png)

---

## The problem

Many pizzerias and restaurants don't know what each dish really costs.

- Supplier prices change (mozzarella, flour, oil), but menu prices stay the same for years.
- Portions grow "by eye", and waste (unsold dough balls, cheese that goes off) is never counted.
- The best-selling pizza is not always the one that earns the most.

Margins erode quietly, and nobody notices until the end of the year.

## What the tool does

Starting from **recipes**, **purchase prices** and **daily sales**, it:

1. calculates the **ingredient cost of every pizza**, including in-house preparations
   (dough, sauce — even preparations made from other preparations) and waste;
2. calculates the **food cost %** and the **contribution margin** on the net price
   (menu prices in Italy include 10% VAT);
3. **flags pizzas above a food cost threshold** (default 25%) and **suggests a new menu
   price** to bring them back on target;
4. classifies the menu with **menu engineering** (Kasavana & Smith) for any period:

   | | High margin | Low margin |
   |---|---|---|
   | **Sells a lot** | ⭐ **Star** — keep it, feature it | 🐴 **Plowhorse** — raise the price slightly or cut cost |
   | **Sells little** | 🧩 **Puzzle** — promote it | 🐶 **Dog** — rework it or remove it |

5. runs **what-if simulations**: "mozzarella +15%", "margherita at 9 €" — before → after,
   for every pizza and for the whole year.

| Menu engineering matrix | What-if simulator |
|---|---|
| ![Menu engineering matrix](docs/images/matrix.png) | ![What-if simulator](docs/images/simulator.gif) |

## Results on the sample pizzeria

The demo uses a **synthetic** pizzeria (15 pizzas, 27 ingredients, 12 months and 19,385
pizzas sold, with weekly and seasonal patterns). No real business data is included.

- Average food cost **18.3%** (weighted by sales); contribution margin **149,309 €** a year.
- The **margherita** sells most (22% of all pizzas) but is a **Plowhorse**: its margin
  (6.67 €) is below the average pizza sold (7.70 €).
  **+0.50 € on its menu price is worth about +1,900 € a year** at the same volumes.
- Only **bufala e crudo** is above the 25% threshold (25.7%): suggested price **15.00 €**
  instead of 14.50 €.
- **Fior di latte +15%** costs about **1,500 € a year** in margin; **all mozzarellas +15%**
  about **2,400 €**, and pushes bufala e crudo to 27.4%.
- **Funghi** is a Plowhorse over the year but becomes a **Dog in summer**: the analysis
  period matters.

## How it works

```mermaid
flowchart LR
    A[CSV files<br/>ingredients, recipes, sales] --> B[(DuckDB<br/>in memory)]
    B --> C[SQL views<br/>cost → margins → menu engineering]
    C --> D[Streamlit dashboard]
    S[settings<br/>VAT, threshold, period] --> C
    W[what-if changes<br/>rolled back after use] --> C
```

- **All calculations are SQL views** ([`sql/views.sql`](sql/views.sql)), built in steps:
  ingredient cost → preparation cost (recursive, for nested preparations) → pizza cost →
  margins → menu engineering. Python only loads the data and draws the dashboard.
- **Wrong data is rejected** when loading (keys, value checks, cycles between
  preparations) instead of producing wrong costs silently.
- **Every visitor gets their own database**, locked after loading: filters and simulations
  never affect other visitors, and queries cannot read files on the server.

Each design decision is recorded in [`docs/decisions/`](docs/decisions/) (16 short ADRs).

## Quality

- **79 automated tests**, most of them written from **hand calculations by a pizza chef**
  (e.g. margherita ≈ 1.06 €, marinara ≈ 0.33 €), run on every change by GitHub Actions.
- `main` is protected: every change goes through a pull request with green CI.
- Third-party GitHub Actions are pinned by commit SHA; Dependabot proposes updates with a
  7-day cooldown and security alerts are on.

## Run it locally

Requires [uv](https://docs.astral.sh/uv/).

```bash
uv sync                                     # install Python 3.12 and the dependencies
uv run streamlit run app/streamlit_app.py   # open the dashboard
uv run pytest                               # run the tests
uv run python -m food_cost.generate_sample  # regenerate the sample data
```

## Tech stack

Python 3.12 (uv) · DuckDB (SQL) · pandas · Streamlit · Plotly · pytest · ruff · GitHub Actions

## What I learned

I have worked in pizzerias for over ten years; this is my first full data project.

- **Domain knowledge drives the tests.** The bugs were caught by tests with numbers I
  calculated by hand, not by tests that only checked totals add up.
- **VAT is where intuition fails.** A suggested price must be computed on the net price
  and *then* include VAT — otherwise the "fix" makes the food cost worse.
- **SQL details matter**: a filter in `WHERE` instead of `ON` silently turns a
  `LEFT JOIN` into an inner join and makes rows disappear.
- **Security from day one**: pinned dependencies, locked database connections and
  parameterized queries cost little when they are planned early.

## Roadmap

- Import a real restaurant's recipes and prices from Excel/CSV.
- Keep pizzas removed from the menu in the sales history.

## License

[MIT](LICENSE)
