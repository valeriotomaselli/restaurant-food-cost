"""User-interface texts in Italian and English, and number formatting.

Every key must exist in both languages (a test checks it). Data values that come from
the database in English (menu engineering actions) are translated here too.
"""

TEXTS = {
    "it": {
        "title": "🍕 Food cost e menu engineering",
        "subtitle": "Quanto costa e quanto rende ogni pizza del menu. Dati di esempio sintetici.",
        "sidebar_filters": "Filtri e parametri",
        "language": "Lingua",
        "period": "Periodo di analisi",
        "vat": "IVA sui prezzi del menu (%)",
        "threshold": "Soglia di allarme food cost (%)",
        "target": "Obiettivo food cost per il prezzo suggerito (%)",
        "popularity_factor": "Fattore di popolarità (Kasavana & Smith)",
        "invalid_settings": "Parametri non validi: {error}",
        "tab_overview": "Panoramica",
        "tab_pizzas": "Pizze",
        "tab_matrix": "Menu engineering",
        "tab_simulator": "Simulatore",
        "kpi_sold": "Pizze vendute",
        "kpi_food_cost": "Food cost medio",
        "kpi_food_cost_help": "Costo ingredienti delle pizze vendute / incasso netto (senza IVA)",
        "kpi_contribution": "Margine totale",
        "kpi_contribution_help": "Prezzo netto meno costo ingredienti, per tutte le pizze vendute",
        "kpi_alerts": "Pizze sopra soglia",
        "no_sales": "Nessuna vendita nel periodo scelto.",
        "classes_title": "Pizze per classe",
        "col_alert": "⚠️",
        "col_name": "Pizza",
        "col_menu_price": "Prezzo menu",
        "col_cost": "Costo ingredienti",
        "col_food_cost": "Food cost",
        "col_margin": "Margine",
        "col_suggested": "Prezzo suggerito",
        "col_sold": "Vendute",
        "col_share": "Quota vendite",
        "col_class": "Classe",
        "col_action": "Azione consigliata",
        "col_component": "Componente",
        "col_qty": "Quantità",
        "col_unit": "Unità",
        "col_unit_cost": "Costo unitario",
        "col_line_cost": "Costo",
        "pizza_detail": "Dettaglio ingredienti",
        "choose_pizza": "Scegli una pizza",
        "matrix_x": "Quota sulle vendite (%)",
        "matrix_y": "Margine per pizza (€)",
        "matrix_caption": (
            "Linea verticale: soglia di popolarità ({threshold}). "
            "Linea orizzontale: margine medio ponderato ({avg_cm})."
        ),
        "sim_intro": (
            "Prova un rincaro dei fornitori o un nuovo prezzo di menu. "
            "Le modifiche valgono solo qui e non cambiano i dati."
        ),
        "sim_ingredients": "Ingredienti che cambiano prezzo",
        "sim_pct": "Variazione del prezzo d'acquisto (%)",
        "sim_menu_prices": "Nuovi prezzi di menu (modifica la colonna «Nuovo prezzo»)",
        "sim_new_price": "Nuovo prezzo",
        "sim_assumption": "Ipotesi: le quantità vendute restano le stesse.",
        "sim_no_changes": "Scegli almeno un ingrediente o cambia un prezzo per vedere l'effetto.",
        "sim_newly_above": "Pizze che entrano in allarme: {names}",
        "sim_none_newly_above": "Nessuna pizza nuova sopra la soglia.",
        "before": "prima",
        "after": "dopo",
    },
    "en": {
        "title": "🍕 Food cost and menu engineering",
        "subtitle": "What each pizza on the menu costs and earns. Synthetic sample data.",
        "sidebar_filters": "Filters and parameters",
        "language": "Language",
        "period": "Analysis period",
        "vat": "VAT included in menu prices (%)",
        "threshold": "Food cost alert threshold (%)",
        "target": "Food cost target for the suggested price (%)",
        "popularity_factor": "Popularity factor (Kasavana & Smith)",
        "invalid_settings": "Invalid parameters: {error}",
        "tab_overview": "Overview",
        "tab_pizzas": "Pizzas",
        "tab_matrix": "Menu engineering",
        "tab_simulator": "What-if",
        "kpi_sold": "Pizzas sold",
        "kpi_food_cost": "Average food cost",
        "kpi_food_cost_help": "Ingredient cost of the pizzas sold / net revenue (VAT excluded)",
        "kpi_contribution": "Total contribution margin",
        "kpi_contribution_help": "Net price minus ingredient cost, over all pizzas sold",
        "kpi_alerts": "Pizzas above threshold",
        "no_sales": "No sales in the selected period.",
        "classes_title": "Pizzas by class",
        "col_alert": "⚠️",
        "col_name": "Pizza",
        "col_menu_price": "Menu price",
        "col_cost": "Ingredient cost",
        "col_food_cost": "Food cost",
        "col_margin": "Margin",
        "col_suggested": "Suggested price",
        "col_sold": "Sold",
        "col_share": "Sales share",
        "col_class": "Class",
        "col_action": "Recommended action",
        "col_component": "Component",
        "col_qty": "Quantity",
        "col_unit": "Unit",
        "col_unit_cost": "Unit cost",
        "col_line_cost": "Cost",
        "pizza_detail": "Ingredient breakdown",
        "choose_pizza": "Choose a pizza",
        "matrix_x": "Share of sales (%)",
        "matrix_y": "Margin per pizza (€)",
        "matrix_caption": (
            "Vertical line: popularity threshold ({threshold}). "
            "Horizontal line: sales-weighted average margin ({avg_cm})."
        ),
        "sim_intro": (
            "Try a supplier price increase or a new menu price. "
            "Changes only apply here and do not modify the data."
        ),
        "sim_ingredients": "Ingredients whose price changes",
        "sim_pct": "Change in purchase price (%)",
        "sim_menu_prices": "New menu prices (edit the “New price” column)",
        "sim_new_price": "New price",
        "sim_assumption": "Assumption: quantities sold stay the same.",
        "sim_no_changes": "Choose at least one ingredient or change a price to see the effect.",
        "sim_newly_above": "Pizzas going above the threshold: {names}",
        "sim_none_newly_above": "No new pizza above the threshold.",
        "before": "before",
        "after": "after",
    },
}

CLASS_LABELS = {
    "Star": "⭐ Star",
    "Plowhorse": "🐴 Plowhorse",
    "Puzzle": "🧩 Puzzle",
    "Dog": "🐶 Dog",
}

# Recommended actions come from the database in English (sql/views.sql)
ACTIONS_IT = {
    "Keep recipe and price; feature it on the menu": (
        "Mantieni ricetta e prezzo; mettila in evidenza nel menu"
    ),
    "Raise the price slightly or reduce the portion cost": (
        "Alza leggermente il prezzo o riduci il costo della porzione"
    ),
    "Promote it: better menu position, staff suggestion, new name": (
        "Promuovila: posizione migliore nel menu, consiglio del personale, nuovo nome"
    ),
    "Rework the recipe or remove it from the menu": "Rivedi la ricetta o toglila dal menu",
    "No sales in the period: too early to classify": (
        "Nessuna vendita nel periodo: troppo presto per classificarla"
    ),
}


def t(lang: str, key: str, **values) -> str:
    return TEXTS[lang][key].format(**values)


def action(lang: str, text: str | None) -> str:
    if text is None:
        return ""
    return ACTIONS_IT.get(text, text) if lang == "it" else text


def class_label(menu_class: str | None) -> str:
    return CLASS_LABELS.get(menu_class, "—") if menu_class else "—"


def _number(value: float, decimals: int, lang: str) -> str:
    text = f"{value:,.{decimals}f}"  # 1,234.5
    if lang == "it":  # 1.234,5
        text = text.replace(",", "_").replace(".", ",").replace("_", ".")
    return text


def eur(value: float | None, lang: str, decimals: int = 2) -> str:
    if value is None:
        return "—"
    return (
        f"{_number(value, decimals, lang)} €"
        if lang == "it"
        else f"€{_number(value, decimals, lang)}"
    )


def signed_eur(value: float, lang: str, decimals: int = 2) -> str:
    """A change in euros that always STARTS with its sign: "-€1,490", "+1.490 €".

    st.metric reads the direction (arrow and colour) of a text delta from its first
    character, so "€-1,490" would be shown as an increase.
    """
    sign = "-" if value < 0 else "+"
    return sign + eur(abs(value), lang, decimals)


def pct(fraction: float | None, lang: str, decimals: int = 1) -> str:
    if fraction is None:
        return "—"
    return f"{_number(fraction * 100, decimals, lang)}%"


def integer(value: int, lang: str) -> str:
    return _number(value, 0, lang)
