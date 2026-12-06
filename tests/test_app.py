"""Smoke tests for the Streamlit app: it runs without errors in both languages."""

import sys
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

APP_DIR = Path(__file__).resolve().parents[1] / "app"
APP = APP_DIR / "streamlit_app.py"

sys.path.insert(0, str(APP_DIR))  # so that "import texts" works here too
from texts import ACTIONS_IT, TEXTS, eur, pct, signed_eur  # noqa: E402


def overview_metrics(app: AppTest) -> dict[str, str]:
    # Only the first tab: the simulator tab has metrics with the same labels
    return {m.label: m.value for m in app.tabs[0].metric}


def run_app(lang: str = "it") -> AppTest:
    app = AppTest.from_file(str(APP), default_timeout=30).run()
    if lang != "it":
        app.sidebar.radio[0].set_value(lang).run()
    return app


@pytest.mark.parametrize("lang", ["it", "en"])
def test_app_runs_without_errors(lang):
    app = run_app(lang)
    assert not app.exception
    assert len(app.tabs) == 4
    assert app.title[0].value == TEXTS[lang]["title"]


def test_overview_shows_the_kpis():
    app = run_app()
    values = overview_metrics(app)
    assert values["Pizze vendute"] == "19.385"
    assert values["Food cost medio"] == "18,3%"
    assert values["Pizze sopra soglia"] == "1"


def test_lower_threshold_in_the_sidebar():
    app = run_app()
    app.sidebar.slider[0].set_value(20).run()  # food cost alert threshold
    values = overview_metrics(app)
    assert values["Pizze sopra soglia"] == "4"


def test_every_text_exists_in_both_languages():
    assert set(TEXTS["it"]) == set(TEXTS["en"])


def test_every_action_from_the_database_is_translated():
    views = (Path(__file__).resolve().parents[1] / "sql" / "views.sql").read_text("utf-8")
    for english in ACTIONS_IT:
        assert f"'{english}'" in views


def test_number_formats():
    assert eur(1234.5, "it") == "1.234,50 €"
    assert eur(1234.5, "en") == "€1,234.50"
    assert pct(0.1832, "it") == "18,3%"
    assert pct(0.1832, "en") == "18.3%"


def test_money_changes_start_with_their_sign():
    # st.metric reads up/down from the first character: "€-1,490" looked like an increase
    assert signed_eur(-1490, "en", 0) == "-€1,490"
    assert signed_eur(1490, "en", 0) == "+€1,490"
    assert signed_eur(-1490, "it", 0) == "-1.490 €"


def test_simulator_shows_a_lower_margin_as_a_decrease():
    app = run_app("en")  # English: the euro sign comes first
    deltas = {m.label: m.delta for m in app.tabs[3].metric}
    assert deltas["Total contribution margin"].startswith("-")
