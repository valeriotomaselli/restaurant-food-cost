# Restaurant Food Cost

[![CI](https://github.com/valeriotomaselli/restaurant-food-cost/actions/workflows/ci.yml/badge.svg)](https://github.com/valeriotomaselli/restaurant-food-cost/actions/workflows/ci.yml)

> 🚧 **Work in progress**

**The problem.** Many pizzerias and restaurants don't know what each dish really costs.
Supplier prices change (mozzarella, flour, oil), portions grow "by eye", and menu prices
stay the same for years. Margins erode quietly, and some best-sellers may earn very little.

**The solution (in progress).** A tool that starts from recipes, purchase prices and sales to:

1. calculate the **food cost** of each dish and the **food cost %** on the net (VAT-excluded) price;
2. calculate the **contribution margin** of each dish;
3. classify the menu with **menu engineering** (Kasavana & Smith): Star / Plowhorse / Puzzle / Dog;
4. run **what-if** simulations ("if mozzarella goes up 15%, which pizzas fall below the minimum margin?");
5. show everything in an online **Streamlit dashboard**.

## Tech stack

Python 3.12 (uv) · DuckDB (SQL) · pandas · Streamlit · Plotly · pytest · ruff

## Run locally

```bash
uv sync          # create the virtual environment and install dependencies
uv run pytest    # run the tests
```

## License

[MIT](LICENSE)
