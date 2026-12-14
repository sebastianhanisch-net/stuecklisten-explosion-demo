"""Presets: Vollständigkeit, gültige Werte, Standard-Preset = Standardeinstellungen, und jede Zahl der Hilfetexte (Zahlen in PRESET_HELP stehen hier)."""

import sle_constants as C
import sle_evaluation as ev
import sle_presets as P
from sle_brutto import besuche, einheiten
from sle_netto import netto_baumdenken, netto_exakt
from sle_llc import reihenfolge_nach_llc


def _settings(name):
    return ev.Settings(**{**{"familie": C.DEFAULT_FAMILIE}, **C.PRESETS[name]})


def test_every_preset_has_help_and_only_known_keys():
    assert set(C.PRESETS) == set(C.PRESET_HELP)
    for name, preset in C.PRESETS.items():
        assert set(preset) <= set(P.PRESET_KEYS), name
        assert "familie" in preset, name
        assert C.PRESET_HELP[name]


def test_preset_values_are_inside_the_control_bounds():
    for name, preset in C.PRESETS.items():
        for key, value in preset.items():
            spec = P.SETTING_SPECS[P.PRESET_KEYS[key]]
            if spec.options is not None:
                assert value in spec.options, (name, key)
            else:
                assert spec.lo <= value <= spec.hi, (name, key)


def test_default_preset_equals_the_default_settings():
    assert _settings(next(iter(C.PRESETS))) == ev.Settings()


def test_setting_specs_cover_every_preset_key():
    assert set(P.PRESET_KEYS.values()) == set(P.SETTING_SPECS)


def test_begrenzen_klemmt_zahlen_und_weist_unbekannte_auswahlwerte_ab():
    c_spec = P.SETTING_SPECS["c_slider"]
    assert P.begrenzen(c_spec, 99) == C.C_MAX and P.begrenzen(c_spec, -4) == C.C_MIN and P.begrenzen(c_spec, 4) == 4
    assert P.begrenzen(P.SETTING_SPECS["rho_select"], 0.75) is None and P.begrenzen(P.SETTING_SPECS["rho_select"], 0.5) == 0.5
    assert P.begrenzen(P.SETTING_SPECS["familie_select"], "kreis") is None


def test_fahrrad_preset_zahlen_7_besuche_11_einheiten_bestand_4_und_35():
    b, bestand = ev.bauen(_settings("Fahrrad (Handbeispiel)"))
    assert (besuche(b), einheiten(b)) == (7, 11) and (bestand[3], bestand[4]) == (4, 35)
    text = C.PRESET_HELP["Fahrrad (Handbeispiel)"]
    assert "7 Besuche gegen 11 Einheiten" in text and "Bestand 4 (Halter) und 35 (Schraube)" in text


def test_fester_faecher_preset_zahl_3280():
    b, _ = ev.bauen(_settings("Fester Fächer (c = 3, L = 8)"))
    assert besuche(b) == (3 ** 8 - 1) // 2 == 3280
    assert "= 3280" in C.PRESET_HELP["Fester Fächer (c = 3, L = 8)"]


def test_raute_preset_zahlen_2047_und_59():
    b, _ = ev.bauen(_settings("Rautenkette (k = 10)"))
    assert (besuche(b), einheiten(b)) == (2047, 59)
    assert "2047 Besuche gegen 59 Einheiten" in C.PRESET_HELP["Rautenkette (k = 10)"]


def test_baukasten_preset_hat_besuche_unter_einheiten():
    b, _ = ev.bauen(_settings("Baukasten (nur Normteile geteilt)"))
    assert besuche(b) < einheiten(b)


def test_zufallsstueckliste_baumdenken_weicht_ab_und_ohne_bestand_nicht():
    """Die beiden Hilfetexte behaupten das: mit Bestand weicht Baumdenken ab, ohne Bestand nicht (Fall ohne Effekt)."""
    st = _settings("Zufallsstückliste")
    b, bestand = ev.bauen(st)
    assert besuche(b) <= C.BAUMDENKEN_LIMIT
    wahr = netto_exakt(b, C.BEDARF, bestand, reihenfolge_nach_llc(b))
    assert netto_baumdenken(b, C.BEDARF, bestand, C.BAUMDENKEN_LIMIT) != wahr
    st0 = _settings("Ohne Bestand")
    b0, bestand0 = ev.bauen(st0)
    assert set(bestand0) == {0} and b0 == b                     # dieselbe Stückliste, nur ohne Bestand
    wahr0 = netto_exakt(b0, C.BEDARF, bestand0, reihenfolge_nach_llc(b0))
    assert netto_baumdenken(b0, C.BEDARF, bestand0, C.BAUMDENKEN_LIMIT) == wahr0


def test_zwei_presets_unterscheiden_sich_in_mindestens_einem_regler():
    namen = list(C.PRESETS)
    werte = [tuple(C.PRESETS[n].get(k, P.SETTING_SPECS[s].default) for k, s in P.PRESET_KEYS.items()) for n in namen]
    assert len(set(werte)) == len(namen)


def test_gleichstand_namen_decken_beide_optionen_ab():
    assert set(C.GLEICHSTAND_NAME) == set(C.GLEICHSTAND) and set(C.FAMILIE_NAME) == set(C.FAMILIEN)
