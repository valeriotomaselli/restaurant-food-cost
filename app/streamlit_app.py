"""Streamlit dashboard: food cost, margins, menu engineering and what-if simulator (M6).

Run it with::

    uv run streamlit run app/streamlit_app.py

This file is only the user interface: every number comes from ``food_cost.dashboard``,
which reads the SQL views. Each visitor gets their own in-memory database (ADR 0016).
"""

import sys
from pathlib import Path

import duckdb
import pandas as pd
import plotly.express as px
import streamlit as st
from texts import action, class_label, eur, integer, pct, signed_eur, t

try:
    import food_cost  # noqa: F401  (installed by `uv sync`)
except ModuleNotFoundError:
    # Safety net for hosts that install only the dependencies, not this project
    # (e.g. Streamlit Community Cloud): import the package straight from src/.
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from food_cost import dashboard  # noqa: E402
from food_cost.db import connect  # noqa: E402

CLASS_COLORS = {
    "Star": "#E3A008",
    "Plowhorse": "#3F83F8",
    "Puzzle": "#9061F9",
    "Dog": "#9CA3AF",
}

st.set_page_config(page_title="Food cost & menu engineering", page_icon="🍕", layout="wide")

# One database per visitor: filters and simulations never affect other visitors.
if "con" not in st.session_state:
    st.session_state.con = connect()
con: duckdb.DuckDBPyConnection = st.session_state.con


# --- Sidebar: language, period and business parameters ---------------------------------

lang = st.sidebar.radio(
    "Lingua / Language",
    ["it", "en"],
    format_func={"it": "Italiano", "en": "English"}.get,
    horizontal=True,
)
st.sidebar.header(t(lang, "sidebar_filters"))

first_day, last_day = dashboard.sales_date_range(con)
period = st.sidebar.date_input(
    t(lang, "period"), value=(first_day, last_day), min_value=first_day, max_value=last_day
)
# While the user is picking a range, Streamlit returns only the first date
period_start, period_end = period if len(period) == 2 else (first_day, last_day)

vat = st.sidebar.number_input(t(lang, "vat"), min_value=0, max_value=30, value=10, step=1)
threshold = st.sidebar.slider(t(lang, "threshold"), 10, 40, 25)
target = st.sidebar.slider(t(lang, "target"), 10, 40, 25)
popularity_factor = st.sidebar.slider(t(lang, "popularity_factor"), 0.50, 1.00, 0.70, 0.05)

try:
    dashboard.update_settings(
        con,
        vat_rate=vat / 100,
        food_cost_threshold=threshold / 100,
        food_cost_target=target / 100,
        popularity_factor=popularity_factor,
        period_start=period_start,
        period_end=period_end,
    )
except duckdb.ConstraintException as error:
    st.sidebar.error(t(lang, "invalid_settings", error=error))


# --- Page --------------------------------------------------------------------------------

st.title(t(lang, "title"))
st.caption(t(lang, "subtitle"))

tab_overview, tab_pizzas, tab_matrix, tab_simulator = st.tabs(
    [
        t(lang, "tab_overview"),
        t(lang, "tab_pizzas"),
        t(lang, "tab_matrix"),
        t(lang, "tab_simulator"),
    ]
)
pizzas = dashboard.pizza_table(con)
kpis = dashboard.kpis(con)
money = "%.2f €" if lang == "it" else "€%.2f"


# --- 1. Overview -------------------------------------------------------------------------

with tab_overview:
    if kpis["pizzas_sold"] == 0:
        st.info(t(lang, "no_sales"))
    # Two rows of two: four columns cut the numbers on narrow screens
    col1, col2 = st.columns(2)
    col3, col4 = st.columns(2)
    col1.metric(t(lang, "kpi_sold"), integer(kpis["pizzas_sold"], lang))
    col2.metric(
        t(lang, "kpi_food_cost"),
        pct(kpis["avg_food_cost_pct"], lang),
        help=t(lang, "kpi_food_cost_help"),
    )
    col3.metric(
        t(lang, "kpi_contribution"),
        eur(kpis["total_contribution"], lang, decimals=0),
        help=t(lang, "kpi_contribution_help"),
    )
    col4.metric(t(lang, "kpi_alerts"), kpis["pizzas_above_threshold"])

    st.subheader(t(lang, "classes_title"))
    counts = pizzas["menu_class"].dropna().value_counts()
    class_cols = st.columns(4)
    for col, menu_class in zip(class_cols, CLASS_COLORS, strict=True):
        col.metric(class_label(menu_class), int(counts.get(menu_class, 0)))


# --- 2. Pizzas ---------------------------------------------------------------------------

with tab_pizzas:
    table = pd.DataFrame(
        {
            t(lang, "col_alert"): pizzas["above_threshold"].map({True: "⚠️", False: ""}),
            t(lang, "col_name"): pizzas["name"],
            t(lang, "col_menu_price"): pizzas["menu_price"],
            t(lang, "col_cost"): pizzas["ingredient_cost"],
            t(lang, "col_food_cost"): pizzas["food_cost_pct"] * 100,
            t(lang, "col_margin"): pizzas["contribution_margin"],
            t(lang, "col_suggested"): pizzas["suggested_menu_price"],
            t(lang, "col_sold"): pizzas["qty_sold"],
            t(lang, "col_share"): pizzas["popularity_share"] * 100,
            t(lang, "col_class"): pizzas["menu_class"].map(class_label),
        }
    )
    st.dataframe(
        table,
        hide_index=True,
        width="stretch",
        column_config={
            t(lang, "col_menu_price"): st.column_config.NumberColumn(format=money),
            t(lang, "col_cost"): st.column_config.NumberColumn(format=money),
            t(lang, "col_food_cost"): st.column_config.NumberColumn(format="%.1f%%"),
            t(lang, "col_margin"): st.column_config.NumberColumn(format=money),
            t(lang, "col_suggested"): st.column_config.NumberColumn(format=money),
            t(lang, "col_share"): st.column_config.NumberColumn(format="%.2f%%"),
        },
    )

    st.subheader(t(lang, "pizza_detail"))
    names = dict(zip(pizzas["name"], pizzas["recipe_id"], strict=True))
    chosen = st.selectbox(t(lang, "choose_pizza"), sorted(names))
    lines = dashboard.cost_lines(con, names[chosen])
    st.dataframe(
        lines.rename(
            columns={
                "component_name": t(lang, "col_component"),
                "qty": t(lang, "col_qty"),
                "unit": t(lang, "col_unit"),
                "unit_cost": t(lang, "col_unit_cost"),
                "line_cost": t(lang, "col_line_cost"),
            }
        ).drop(columns="component_type"),
        hide_index=True,
        width="stretch",
        column_config={
            t(lang, "col_unit_cost"): st.column_config.NumberColumn(format="%.5f"),
            t(lang, "col_line_cost"): st.column_config.NumberColumn(format=money),
        },
    )


# --- 3. Menu engineering matrix ----------------------------------------------------------

with tab_matrix:
    classified = pizzas.dropna(subset=["menu_class"])
    if classified.empty:
        st.info(t(lang, "no_sales"))
    else:
        popularity_threshold, avg_cm = dashboard.menu_engineering_thresholds(con)
        fig = px.scatter(
            classified.assign(share_pct=classified["popularity_share"] * 100),
            x="share_pct",
            y="contribution_margin",
            color="menu_class",
            text="name",
            color_discrete_map=CLASS_COLORS,
            labels={
                "share_pct": t(lang, "matrix_x"),
                "contribution_margin": t(lang, "matrix_y"),
                "menu_class": t(lang, "col_class"),
            },
        )
        fig.update_traces(textposition="top center", marker={"size": 12})
        fig.add_vline(x=popularity_threshold * 100, line_dash="dash", line_color="gray")
        fig.add_hline(y=avg_cm, line_dash="dash", line_color="gray")
        fig.update_layout(height=550)
        st.plotly_chart(fig, width="stretch")
        st.caption(
            t(
                lang,
                "matrix_caption",
                threshold=pct(popularity_threshold, lang, decimals=2),
                avg_cm=eur(avg_cm, lang),
            )
        )

    st.dataframe(
        pd.DataFrame(
            {
                t(lang, "col_name"): pizzas["name"],
                t(lang, "col_class"): pizzas["menu_class"].map(class_label),
                t(lang, "col_action"): pizzas["recommended_action"].map(
                    lambda text: action(lang, text)
                ),
            }
        ),
        hide_index=True,
        width="stretch",
    )


# --- 4. What-if simulator ---------------------------------------------------------------

with tab_simulator:
    st.write(t(lang, "sim_intro"))
    ingredients = dashboard.ingredients(con)
    ingredient_ids = dict(zip(ingredients["name"], ingredients["id"], strict=True))
    chosen_ingredients = st.multiselect(
        t(lang, "sim_ingredients"), list(ingredient_ids), default=["Fior di latte"]
    )
    change = st.slider(t(lang, "sim_pct"), -30, 50, 15, 5)

    st.write(t(lang, "sim_menu_prices"))
    prices = pizzas[["recipe_id", "name", "menu_price"]].sort_values("name")
    new_price_col = t(lang, "sim_new_price")
    edited = st.data_editor(
        prices.assign(**{new_price_col: prices["menu_price"]}),
        hide_index=True,
        disabled=["recipe_id", "name", "menu_price"],
        column_config={
            "recipe_id": None,  # hidden
            "name": t(lang, "col_name"),
            "menu_price": st.column_config.NumberColumn(t(lang, "col_menu_price"), format=money),
            new_price_col: st.column_config.NumberColumn(min_value=0.5, step=0.5, format=money),
        },
        key=f"menu_prices_{lang}",
    )
    changed = edited[(edited[new_price_col] - edited["menu_price"]).abs() > 1e-9]
    ingredient_changes = {
        ingredient_ids[name]: change / 100 for name in chosen_ingredients if change != 0
    }
    menu_prices = dict(zip(changed["recipe_id"], changed[new_price_col], strict=True))

    if not ingredient_changes and not menu_prices:
        st.info(t(lang, "sim_no_changes"))
    else:
        sim = dashboard.simulate(con, ingredient_changes, menu_prices)
        before, after = sim.kpis_before, sim.kpis_after
        col1, col2, col3 = st.columns(3)
        if after["avg_food_cost_pct"] is not None:
            col1.metric(
                t(lang, "kpi_food_cost"),
                pct(after["avg_food_cost_pct"], lang),
                delta=f"{(after['avg_food_cost_pct'] - before['avg_food_cost_pct']) * 100:+.1f} pt",
                delta_color="inverse",
            )
        col2.metric(
            t(lang, "kpi_contribution"),
            eur(after["total_contribution"], lang, decimals=0),
            delta=signed_eur(after["total_contribution"] - before["total_contribution"], lang, 0),
        )
        col3.metric(
            t(lang, "kpi_alerts"),
            after["pizzas_above_threshold"],
            delta=after["pizzas_above_threshold"] - before["pizzas_above_threshold"],
            delta_color="inverse",
        )

        newly = sim.pizzas.loc[sim.pizzas["newly_above_threshold"], "name"].tolist()
        if newly:
            st.warning(t(lang, "sim_newly_above", names=", ".join(newly)))
        else:
            st.success(t(lang, "sim_none_newly_above"))

        b, a = t(lang, "before"), t(lang, "after")
        p = sim.pizzas
        st.dataframe(
            pd.DataFrame(
                {
                    t(lang, "col_alert"): p["above_threshold_after"].map({True: "⚠️", False: ""}),
                    t(lang, "col_name"): p["name"],
                    f"{t(lang, 'col_cost')} ({b})": p["ingredient_cost_before"],
                    f"{t(lang, 'col_cost')} ({a})": p["ingredient_cost_after"],
                    f"{t(lang, 'col_food_cost')} ({b})": p["food_cost_pct_before"] * 100,
                    f"{t(lang, 'col_food_cost')} ({a})": p["food_cost_pct_after"] * 100,
                    f"{t(lang, 'col_class')} ({b})": p["menu_class_before"].map(class_label),
                    f"{t(lang, 'col_class')} ({a})": p["menu_class_after"].map(class_label),
                    t(lang, "col_suggested"): p["suggested_menu_price_after"],
                }
            ),
            hide_index=True,
            width="stretch",
            column_config={
                f"{t(lang, 'col_cost')} ({b})": st.column_config.NumberColumn(format=money),
                f"{t(lang, 'col_cost')} ({a})": st.column_config.NumberColumn(format=money),
                f"{t(lang, 'col_food_cost')} ({b})": st.column_config.NumberColumn(format="%.1f%%"),
                f"{t(lang, 'col_food_cost')} ({a})": st.column_config.NumberColumn(format="%.1f%%"),
                t(lang, "col_suggested"): st.column_config.NumberColumn(format=money),
            },
        )
        st.caption(t(lang, "sim_assumption"))
