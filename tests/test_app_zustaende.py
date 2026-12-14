"""Zustände der App (AppTest): jedes Preset, jede Familie, jede Auswahl der Auswahlregler, ungültige Adresszeilen und die Live-Knöpfe. Alles ohne Browser."""

import os
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

import sle_constants as C
import sle_presets as P

APP = str(Path(__file__).resolve().parent.parent / "app.py")
TIMEOUT = int(os.environ.get("APPTEST_TIMEOUT", "300"))


def _app(query=None) -> AppTest:
    at = AppTest.from_file(APP, default_timeout=TIMEOUT)
    for k, v in (query or {}).items():
        at.query_params[k] = v
    at.run()
    assert not at.exception, [str(e) for e in at.exception]
    return at


def _texte(at):
    return " ".join(x.value for kind in ("success", "info", "warning", "error", "markdown", "caption") for x in getattr(at, kind))


@pytest.mark.parametrize("name", list(C.PRESETS))
def test_jedes_preset_laeuft_ohne_ausnahme_und_setzt_jeden_regler(name):
    at = _app()
    at.sidebar.button(key=f"preset_{name}").click().run()
    assert not at.exception, [str(e) for e in at.exception]
    for key, state_key in P.PRESET_KEYS.items():
        erwartet = C.PRESETS[name].get(key, P.SETTING_SPECS[state_key].default)
        assert at.session_state[state_key] == erwartet, (name, key)
    assert [m.label for m in at.metric] == ["Teile", "Einheiten DAG", "Besuche naiv", "Besuche ÷ Einheiten"]


@pytest.mark.parametrize("familie", C.FAMILIEN)
def test_jede_familie_zeigt_ergebnis_und_kernfrage(familie):
    at = _app({"fam": familie})
    assert at.selectbox(key="familie_select").value == familie
    assert any("Besuche naiv" in x.value for x in list(at.info) + list(at.warning))


def test_fahrrad_zeigt_die_handzahlen_im_ergebnis_und_in_der_kernfrage():
    at = _app()
    assert [m.value for m in at.metric][:3] == ["5", "11", "7"]
    assert "Netto Schraube 13 statt 43 Stück" in _texte(at)


@pytest.mark.parametrize("key", ["rho_select", "skip_select", "density_select"])
def test_jede_option_der_select_slider_laeuft(key):
    for option in P.SETTING_SPECS[key].options:
        at = _app({"fam": C.GESCHICHTET})
        at.sidebar.select_slider(key=key).set_value(option).run()
        assert not at.exception, (key, option, [str(e) for e in at.exception])


def test_beide_gleichstandsoptionen_laufen_und_stehen_im_verdikt_der_reihenfolge():
    for option in C.GLEICHSTAND:
        at = _app()
        at.sidebar.radio(key="gleichstand_radio").set_value(option).run()
        assert not at.exception
        namen = [r for df in at.dataframe if "Reihenfolge" in df.value for r in df.value["Reihenfolge"]]
        assert any(f"Tiefenreihenfolge (Gleichstand {C.GLEICHSTAND_NAME[option]})" == n for n in namen)


def test_ungueltige_adresszeile_wird_begrenzt_oder_ignoriert():
    at = _app({"c": "99", "L": "abc", "rho": "0.75", "fam": "kreis", "seed": "-5", "tie": "nie"})
    assert at.session_state["c_slider"] == C.C_MAX                 # begrenzt
    assert at.session_state["L_slider"] == C.DEFAULT_L             # keine Zahl: ignoriert
    assert at.session_state["rho_select"] == C.DEFAULT_RHO         # nicht erlaubt: ignoriert
    assert at.session_state["familie_select"] == C.DEFAULT_FAMILIE
    assert at.session_state["seed_input"] == 0                     # auf die untere Grenze begrenzt
    assert at.session_state["gleichstand_radio"] == C.DEFAULT_GLEICHSTAND


def test_adresszeile_spiegelt_die_konfiguration():
    at = _app({"fam": "fest", "c": "4", "L": "7", "s": "15", "seed": "12"})
    assert (at.session_state["c_slider"], at.session_state["L_slider"], at.session_state["s_slider"], at.session_state["seed_input"]) == (4, 7, 15, 12)
    assert at.query_params["fam"] == ["fest"] or at.query_params["fam"] == "fest"


def test_neue_stueckliste_ziehen_wechselt_vom_fahrrad_auf_geschichtet():
    at = _app()
    assert at.session_state["familie_select"] == C.FAHRRAD
    knopf = next(b for b in at.sidebar.button if "Neue Stückliste" in b.label)
    knopf.click().run()
    assert at.session_state["familie_select"] == C.GESCHICHTET and not at.exception


def test_live_knoepfe_rho_baumdenken_und_wanduhr():
    at = _app({"fam": "geschichtet", "c": "3", "L": "5"})
    for key in ("knopf_rho", "knopf_bd", "knopf_zeit"):
        next(b for b in at.main.button if b.key == key).click().run(timeout=TIMEOUT)
        assert not at.exception, (key, [str(e) for e in at.exception])
    text = _texte(at)
    assert "Faktor größter ÷ kleinster Median der Besuche" in text
    assert "Baumdenken weicht in" in text
    assert "Median von 5 Wiederholungen" in text


def test_riesige_rautenkette_wird_von_unten_gerechnet():
    at = _app({"fam": "raute", "L": "20"})
    texte = " ".join(x.value for x in list(at.info) + list(at.warning))
    assert "von unten gerechnet (nicht aufgefaltet)" in texte and "2.097.151" in texte           # 2^21 - 1
    assert "Baumdenken wird nur bis 20.000 Besuche gerechnet" in texte


@pytest.mark.parametrize("familie", C.FAMILIEN)
def test_jeder_slider_an_min_und_max_in_jeder_familie(familie):
    """Die Rauchprobe der Vorlage läuft mit der Standardfamilie (Fahrrad); hier jede Familie, weil c, L und s je Familie etwas anderes steuern."""
    labels = [s.label for s in _app({"fam": familie}).slider]
    assert labels == ["Fächer c", "Ebenen L", "Teile je Ebene s"]
    for index in range(len(labels)):
        for edge in ("min", "max"):
            at = _app({"fam": familie})
            slider = at.slider[index]
            slider.set_value(int(slider.min if edge == "min" else slider.max)).run(timeout=TIMEOUT)
            assert not at.exception, (familie, labels[index], edge, [str(e) for e in at.exception])


def test_exakt_ein_footer():
    at = _app()
    assert sum("Diese Demo ist Teil des Portfolios" in c.value for c in at.caption) == 1


def test_keine_ausnahme_bei_groesstem_geschichtetem_fall():
    at = _app({"fam": "geschichtet", "c": "8", "L": "20", "rho": "2.0", "skip": "0.4", "dens": "1.0"})
    assert not at.exception
