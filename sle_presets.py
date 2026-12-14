"""Permalink (Begrenzen), Presets und Zufalls-Seed-Button (Standardmuster aus dem Demo-Portfolio).

Alle Regler der Seitenleiste stehen in SETTING_SPECS: `aktives_preset` vergleicht jeden dieser Regler mit dem Preset."""

import random
from dataclasses import dataclass

import streamlit as st

import sle_constants as C


@dataclass(frozen=True)
class SettingSpec:
    url_param: str
    caster: type
    default: object
    lo: float | None = None
    hi: float | None = None
    options: tuple | None = None  # bei Auswahlreglern die erlaubten Werte


SETTING_SPECS = {
    "familie_select": SettingSpec("fam", str, C.DEFAULT_FAMILIE, options=C.FAMILIEN),
    "c_slider": SettingSpec("c", int, C.DEFAULT_C, C.C_MIN, C.C_MAX),
    "L_slider": SettingSpec("L", int, C.DEFAULT_L, C.L_MIN, C.L_MAX),
    "s_slider": SettingSpec("s", int, C.DEFAULT_S, C.S_MIN, C.S_MAX),
    "rho_select": SettingSpec("rho", float, C.DEFAULT_RHO, options=C.RHO_OPTIONS),
    "skip_select": SettingSpec("skip", float, C.DEFAULT_SKIP, options=C.SKIP_OPTIONS),
    "density_select": SettingSpec("dens", float, C.DEFAULT_DENSITY, options=C.DENSITY_OPTIONS),
    "gleichstand_radio": SettingSpec("tie", str, C.DEFAULT_GLEICHSTAND, options=C.GLEICHSTAND),
    "seed_input": SettingSpec("seed", int, C.DEFAULT_SEED, 0, C.SEED_MAX),
}
PRESET_KEYS = {
    "familie": "familie_select", "c": "c_slider", "L": "L_slider", "s": "s_slider", "rho": "rho_select", "skip": "skip_select",
    "density": "density_select", "gleichstand": "gleichstand_radio", "seed": "seed_input",
}


def init_session_state_defaults():
    for state_key, spec in SETTING_SPECS.items():
        if state_key not in st.session_state:
            st.session_state[state_key] = spec.default


def bounds(state_key):
    spec = SETTING_SPECS[state_key]
    return spec.lo, spec.hi


def begrenzen(spec: SettingSpec, value):
    """Wert einer Adresszeile auf die Reglergrenzen bzw. erlaubten Auswahlwerte begrenzen; None, wenn er nicht passt."""
    if spec.options is not None:
        return value if value in spec.options else None
    if spec.lo is not None:
        value = max(spec.lo, value)
    if spec.hi is not None:
        value = min(spec.hi, value)
    return value


def load_permalink_settings():
    """Einmal je Sitzung: Werte aus der Adresszeile übernehmen, auf die Reglergrenzen begrenzt."""
    if "permalink_loaded" in st.session_state:
        return
    qp = st.query_params
    for state_key, spec in SETTING_SPECS.items():
        if spec.url_param in qp:
            try:
                value = begrenzen(spec, spec.caster(qp[spec.url_param]))
            except (ValueError, TypeError):
                continue
            if value is not None:
                st.session_state[state_key] = value
    st.session_state["permalink_loaded"] = True


def sync_query_params(values):
    """`values`: {state_key: aktueller Wert}; die Adresszeile spiegelt die Konfiguration."""
    try:
        for state_key, value in values.items():
            st.query_params[SETTING_SPECS[state_key].url_param] = str(value)
    except Exception:
        pass


def apply_preset(name):
    """Setzt jeden Regler, auch den, zu dem das Preset nichts sagt (dann auf seinen Standardwert)."""
    for key, state_key in PRESET_KEYS.items():
        st.session_state[state_key] = C.PRESETS[name].get(key, SETTING_SPECS[state_key].default)


def aktives_preset():
    """Name des Presets, dessen Werte GENAU den aktuellen Einstellungen entsprechen, sonst None.

    Zustandslos: verglichen wird jeder Regler aus SETTING_SPECS (ein Preset ohne Eintrag für einen Regler meint dessen
    Standardwert) mit dem Session State. Ein später ergänzter Regler braucht nur seinen Eintrag in SETTING_SPECS,
    dann hebt auch seine Änderung die Markierung auf (tests/test_layout.py prüft das für jeden Regler)."""
    preset_key_of = {state_key: key for key, state_key in PRESET_KEYS.items()}
    for name, preset in C.PRESETS.items():
        if all(
            st.session_state.get(state_key, spec.default) == preset.get(preset_key_of.get(state_key), spec.default)
            for state_key, spec in SETTING_SPECS.items()
        ):
            return name
    return None


def sidebar_presets():
    """Schnellstart oben in der Seitenleiste; das aktive Preset ist hervorgehoben (`type="primary"`)."""
    if not C.PRESETS:
        return
    st.header("🎯 Schnellstart")
    st.caption("Ein Beispielszenario laden:")
    aktiv = aktives_preset()
    for name in C.PRESETS:
        st.button(
            name, width="stretch", on_click=apply_preset, args=(name,), help=C.PRESET_HELP.get(name, ""), key=f"preset_{name}",
            type="primary" if aktiv == name else "secondary",
        )


def randomize_seed():
    """Neuer Zufalls-Seed; beim festen Fahrrad wechselt die Familie auf „Zufall, geschichtet“ (sonst gäbe der Knopf keine Wirkung)."""
    st.session_state["seed_input"] = random.randint(0, C.SEED_MAX)
    if st.session_state.get("familie_select") == C.FAHRRAD:
        st.session_state["familie_select"] = C.GESCHICHTET
