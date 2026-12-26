"""Stücklisten-Explosion: Baum gegen DAG - interaktive Konzept-Demo
Sebastian Hanisch - Operations Research und Machine Learning

Alle Stücklisten sind erfunden. Aufbau nach DEMO-PLAYBOOK §2: fester Kopf, Schnellstart in der Seitenleiste, Experimente mit Verdikt, Grenzen, Formeln.

Lauffähig mit: streamlit run app.py
"""
# ruff: noqa: E402  (die Hilfsimporte stehen absichtlich hinter dem ersten Aufruf von modul_frisch)

import modul_frisch

modul_frisch.aktualisieren(__file__)  # vor den Hilfsimporten: nach einem Update neu laden, bevor einzelne Namen importiert werden

import streamlit as st

import sle_constants as C
import sle_evaluation as EV
import sle_tables as TB
import sle_visualization as V
import sle_zeit as Z
from sle_generator import gen_raute
from sle_brutto import besuche as _besuche, einheiten as _einheiten
from sle_layout import dunkles_design, kopf_css
from sle_presets import (
    SETTING_SPECS,
    bounds,
    init_session_state_defaults,
    load_permalink_settings,
    randomize_seed,
    sidebar_presets,
    sync_query_params,
)

modul_frisch.aktualisieren(__file__)  # zweiter Aufruf: Stand der eben erst geladenen Hilfsmodule merken

st.set_page_config(page_title="Stücklisten-Explosion: Baum gegen DAG – Sebastian Hanisch", layout="wide")


@st.cache_data(show_spinner=False)
def _analysis(settings):
    return EV.analyse(settings)


@st.cache_data(show_spinner=False)
def _tabellen():
    return TB.lade()


@st.cache_data(show_spinner=False)
def _raute(k):
    b = gen_raute(k)
    return _besuche(b), _einheiten(b)


def _zeige(verdict):
    kind, text = verdict
    getattr(st, kind)(text)


# Fester Kopf: nur der Titel bleibt beim Scrollen oben (Stylesheet in sle_layout.py).
st.html(kopf_css(dunkles_design()))
with st.container(key="kopf"):
    st.title("🧩 Stücklisten-Explosion: Baum gegen DAG")
st.markdown(
    """
Eine **Stückliste** sagt, aus welchen Teilen ein Erzeugnis besteht. Teile dürfen **mehrfach verwendet** werden; dann ist die Stückliste kein Baum, sondern ein **DAG** (gerichteter Graph ohne Kreise).
Die Demo zählt in **zwei getrennten Einheiten**: die **Besuche** eines naiven Auffaltens (jedes Vorkommen im aufgefalteten Baum) und die **Einheiten des DAG-Durchlaufs** (Teile plus Verknüpfungen).
Sie prüft, **wann die Besuche explodieren** (feste Fächer, Rautenkette, Zufallsstücklisten), **wann nicht** (Baukasten) und **was „Baumdenken“ beim Bestand kaputt macht**: der Bestand gehört dem Teil, nicht
dem Vorkommen, und wer jedes Vorkommen einzeln gegen den vollen Bestand nettet, vergibt ihn mehrfach.

Alle Stücklisten sind **erfunden**; die Zahlen gelten für die Generatoren dieser Demo (Zählweise je Familie unten), nicht für echte Stücklisten, und sind keine Beratung. Weiter unten: die **🔬 Experimente**,
**🚧 Wo die Annahmen enden** und **📐 Mathematische Formulierung**.
"""
)

# erklaerseite:einfach:start (erzeugt von tools/set_demo_explainer.py (Website-Repo) aus tools/content/explainers/stuecklisten-erklaert.json, nicht von Hand ändern)
with st.expander("💬 In einfachen Worten"):
    st.markdown(
        """
Eine **Stückliste** sagt, aus welchen Teilen ein Erzeugnis besteht. Manche Teile kommen an mehreren Stellen vor, etwa dieselbe Schraube. Wer ausrechnet, was noch beschafft werden muss, zählt erst den Bedarf aus allen Stellen zusammen und zieht den Lagerbestand dann ein einziges Mal ab. Wer jede Stelle für sich rechnet, kann denselben Vorrat mehrfach vergeben und bekommt dann zu wenig heraus. Außerdem zählt die Reihenfolge: Ein Teil darf erst abgerechnet werden, wenn alle Teile, in denen es steckt, fertig sind. Und die Zahl der Stellen kann sehr viel größer werden als die Zahl der Teile. Die Demo zeigt das an erfundenen Stücklisten.

[Ausführlich und verständlich erklärt, mit Fachteil](https://sebastianhanisch.net/stuecklisten-erklaert.html)
        """
    )
# erklaerseite:einfach:end

with st.expander("So funktioniert die Auflösung", expanded=True):
    fb = EV.analyse(EV.Settings(familie=C.FAHRRAD))
    st.markdown(
        f"""
1. **Verknüpfungen und Mengen:** jedes Teil nennt seine Kinder mit einer Menge je Vater (1 bis 3). Teil 0 ist das **Enderzeugnis** mit dem Bedarf {C.BEDARF} Stück; Blätter sind Zukauf- oder Normteile.
2. **Bruttobedarf** eines Teils = Summe über seine Väter von Menge mal Bedarf des Vaters; ein Durchlauf in **topologischer Reihenfolge** (kein Teil vor einem seiner Väter) reicht.
3. **Netto** = Brutto minus **Bestand**, nie unter 0; der Bestand gehört dem **Teil**, nicht dem Vorkommen. Wegen des Maximums muss ein Teil abgerechnet werden, nachdem **alle** seine Väter es sind.
4. **Naives Auffalten** besucht jedes Vorkommen einzeln: so viele Besuche, wie es Wege vom Enderzeugnis gibt. Im Fahrrad-Handbeispiel sind das {fb.besuche} Besuche gegen {fb.einheiten} Einheiten
   ({fb.teile} Teile + {fb.links} Verknüpfungen): die Schraube sitzt an drei Stellen und wird dreimal besucht.
5. **Low-Level-Code** (LLC) = längster Weg vom Enderzeugnis (Enderzeugnis 0). Er ist nicht die kürzeste Tiefe, sobald ein Teil auf mehreren Stufen verwendet wird (die Schraube hat LLC {fb.code[4]}, kürzeste Tiefe 1).
        """
    )

st.caption("🔗 Die Adresszeile oben spiegelt Ihre aktuelle Konfiguration wider – einfach kopieren, um ein Szenario zu teilen.")

load_permalink_settings()
init_session_state_defaults()

with st.sidebar:
    sidebar_presets()  # Schnellstart oben, das aktive Preset ist hervorgehoben
    st.header("⚙️ Einstellungen")
    st.markdown("**Stückliste**")
    familie = st.selectbox("Familie", SETTING_SPECS["familie_select"].options, key="familie_select", format_func=C.FAMILIE_NAME.get,
                           help="Fahrrad: das feste Handbeispiel. Fester Fächer: jedes Teil hat genau c Kinder. Zufall, geschichtet: Ebenen mit Wiederverwendung. Baukasten: nur Normteile geteilt. Rautenkette: Ebenen mit je zwei Teilen, jedes verweist auf beide darunter.")
    fahrrad = familie == C.FAHRRAD
    c = st.slider("Fächer c", *bounds("c_slider"), key="c_slider",
                  help="Kinder je Baugruppe (fester Fächer, Baukasten) bzw. Mittel von 1 bis 2c-1 Kindern (geschichtet). Ohne Wirkung beim Fahrrad und bei der Rautenkette.")
    L = st.slider("Ebenen L", *bounds("L_slider"), key="L_slider",
                  help="Zahl der Entwurfsebenen; bei der Rautenkette die Zahl k der Ebenen unter dem Enderzeugnis. Ohne Wirkung beim Fahrrad.")
    s = st.slider("Teile je Ebene s", *bounds("s_slider"), key="s_slider",
                  help="Nur beim festen Fächer wirksam: wie viele Teile jede Ebene hat. Die Besuche hängen davon nicht ab (Satz), die Einheiten schon.")
    rho = st.select_slider("Ebenenbreite ρ", SETTING_SPECS["rho_select"].options, key="rho_select", disabled=familie != C.GESCHICHTET,
                           help="Ebenengröße = ρ mal Größe der Vorebene mal c, mindestens c, höchstens 60. Großes ρ heißt breitere Ebenen. Der Anteil mehrfach verwendeter Teile folgt ρ nicht gleichmäßig; in den neun Messzellen ist er bei ρ = 0,25 am größten.")
    skip = st.select_slider("Ebenensprung", SETTING_SPECS["skip_select"].options, key="skip_select", disabled=familie != C.GESCHICHTET,
                            help="Wahrscheinlichkeit, dass ein Kind aus der übernächsten Ebene kommt: macht Low-Level-Code und kürzeste Tiefe verschieden.")
    st.markdown("**Bestand und Reihenfolge**")
    density = st.select_slider("Bestandsdichte", SETTING_SPECS["density_select"].options, key="density_select", disabled=fahrrad,
                               help="Anteil der Teile mit Bestand (5 oder 20 Stück). Das Enderzeugnis hat nie Bestand.")
    gleichstand = st.radio("Gleichstand der Tiefenreihenfolge", SETTING_SPECS["gleichstand_radio"].options, key="gleichstand_radio", format_func=C.GLEICHSTAND_NAME.get,
                           help="Bei gleicher kürzester Tiefe: nach Teilenummer oder zufällig. Teilenummern steigen mit der Entwurfsebene.")
    seed = st.number_input("Zufalls-Seed", *bounds("seed_input"), key="seed_input", step=1)
    st.button("🎲 Neue Stückliste ziehen", width="stretch", on_click=randomize_seed)

sync_query_params({"familie_select": familie, "c_slider": int(c), "L_slider": int(L), "s_slider": int(s), "rho_select": float(rho), "skip_select": float(skip),
                   "density_select": float(density), "gleichstand_radio": gleichstand, "seed_input": int(seed)})

settings = EV.Settings(familie, int(c), int(L), int(s), float(rho), float(skip), float(density), gleichstand, int(seed))
a = _analysis(settings)
tab = _tabellen()
D = EV.bedarf_von(settings)
wahr = EV.wahres_netto(a)
bom = a.bom
meist = max(range(a.teile), key=lambda p: (a.wege[p], -p))

# --- Ergebnis ------------------------------------------------------------------------------------------------------------------------------

st.markdown("## 🎯 Ergebnis")
m1, m2, m3, m4 = st.columns(4)
m1.metric("Teile", f"{a.teile}", delta=f"{a.links} Verknüpfungen", delta_color="off")
m2.metric("Einheiten DAG", EV.ganz(a.einheiten), delta="Teile + Verknüpfungen", delta_color="off")
m3.metric("Besuche naiv", EV.gross(a.besuche), delta="Vorkommen im aufgefalteten Baum", delta_color="off")
m4.metric("Besuche ÷ Einheiten", EV.komma(a.besuche / a.einheiten), delta=f"{EV.prozent(a.anteil_mv, 0)} der Teile haben mehrere Väter", delta_color="off")

if a.teile <= C.DAG_ZEICHNUNG_MAX:
    st.plotly_chart(V.build_dag(bom, a.code, a.wege), width="stretch", key="dag_chart")
    st.caption("Tiefe senkrecht nach Low-Level-Code (Enderzeugnis oben); orange: Teile mit mehreren Vätern; Zahlen an den Kanten: Menge größer 1.")
else:
    st.caption(f"Mehr als {C.DAG_ZEICHNUNG_MAX} Teile: kein Graph, nur die Verteilung nach Low-Level-Code.")
st.plotly_chart(V.build_levels(bom, a.code, a.wege), width="stretch", key="level_chart")
st.caption("Je Low-Level-Code: Teile (Einheiten) gegen Besuche naiv (Summe der Wege der Teile der Stufe), logarithmische Achse; es sind zwei verschiedene Zähleinheiten.")

# --- Kernfrage -----------------------------------------------------------------------------------------------------------------------------

st.markdown("## ❓ Kernfrage: Baum oder DAG, und was kostet das Baumdenken?")
_zeige(EV.verdict_explosion(familie, a.teile, a.links, a.besuche, a.einheiten, a.ausgefuehrt, a.wege[meist], bom.names[meist]))
bd = EV.baumdenken_netto(a)
if bd is None:
    st.info(f"Baumdenken wird nur bis {EV.ganz(C.BAUMDENKEN_LIMIT)} Besuche gerechnet; diese Stückliste hat {EV.gross(a.besuche)}. Das richtige Netto steht in Experiment 1.")
else:
    _zeige(EV.verdict_baumdenken(bom.names[meist], wahr[meist], bd[meist], sum(wahr), sum(bd), EV.unterdeckung(bd, wahr)))

st.markdown("---")

# --- Experiment 1 --------------------------------------------------------------------------------------------------------------------------

st.subheader("🔬 Experiment 1: Auflösen, Teil für Teil")
st.caption(
    f"Aufgefaltet und gezählt wird bis {EV.ganz(C.UNFOLD_LIMIT)} Besuche, darüber rechnet die App von unten (ein Merkzettel je Teil). Bedarf {D} Stück. Brutto ohne Bestand, Netto mit Bestand; "
    "Wege = Besuche des Teils im aufgefalteten Baum."
)
zeilen = []
reihenfolge = sorted(range(a.teile), key=lambda p: (-a.wege[p], p))[:15 if a.teile > 40 else a.teile]
for p in reihenfolge if a.teile > 40 else range(a.teile):
    zeilen.append({"Teil": bom.names[p], "LLC": a.code[p], "Wege": EV.gross(a.wege[p]), "Brutto": EV.gross(a.brutto[p]), "Bestand": a.bestand[p], "Netto (DAG)": EV.gross(wahr[p])})
st.dataframe(zeilen, hide_index=True, width="stretch")
if a.teile > 40:
    st.caption("Gezeigt: die 15 Teile mit den meisten Wegen.")
st.plotly_chart(V.build_besuche_gegen_einheiten(a.besuche, a.einheiten), width="stretch", key="vs_chart")

st.markdown("---")

# --- Experiment 2 --------------------------------------------------------------------------------------------------------------------------

st.subheader("🔬 Experiment 2: Macht die Wiederverwendung die Explosion?")
st.markdown(
    "**Satz (folgt aus dem Bau):** hat jedes Teil genau c Kinder und L Ebenen, sind die Besuche $(c^L - 1)/(c - 1)$, egal wie viele Teile jede Ebene hat. In der Tabelle wird der Generator an diesem Satz geprüft."
)
_zeige(EV.verdict_fest(tab["fest"]))
st.markdown("**Zufallsstücklisten, geschichtet:** Faktor größter durch kleinster Median der Besuche über ρ = 2; 1; 0,5; 0,25 (Ebenensprung 0,2, Bestand spielt hier keine Rolle).")
st.plotly_chart(V.build_faktoren(tab["rho"]), width="stretch", key="faktor_chart")
rho_zeilen = []
for z in tab["rho"]:
    rho_zeilen.append({"c": z["c"], "L": z["L"], "Faktor": EV.komma(z["faktor"], 1), **{f"Median Besuche, ρ = {EV.komma(r['rho'], 2)}": EV.gross(int(r["median_besuche"])) for r in z["reihe"]},
                       "mittlerer Fächer (ρ = 2 bis 0,25)": " / ".join(EV.komma(r["faecher"], 2) for r in z["reihe"])})
st.dataframe(rho_zeilen, hide_index=True, width="stretch")
_zeige(EV.verdict_rho(tab["rho"]))
st.markdown("**Woher kommt der Faktor? Eine Zerlegung, keine Herleitung.** Je eine Eigenschaft des Generators abgeschaltet, gleiche Zufalls-Seeds wie die Tabelle:")
zl = st.radio("Zerlegung für", [(3, 10), (3, 14)], horizontal=True, format_func=lambda x: f"c = {x[0]}, L = {x[1]}", key="zerlegung_zelle")
zz = [r for r in tab["zerlegung"] if (r["c"], r["L"]) == zl]
st.plotly_chart(V.build_zerlegung(zz), width="stretch", key="zerlegung_chart")
_zeige(EV.verdict_zerlegung(tab["zerlegung"], zl[0], zl[1]))
_zeige(EV.verdict_streuung(tab["streuung"]))

st.markdown("**Nachmessen für die Seitenleiste:** dieselbe Reihe über ρ mit den Werten c und L der Seitenleiste, 40 neue Instanzen je ρ.")
if st.button("Faktor über ρ nachmessen", key="knopf_rho"):
    with st.spinner("Rechne 4 × 40 Instanzen …"):
        reihe, f = EV.messe_rho_live(int(c), int(L), int(seed))
    st.session_state["live_rho"] = ((int(c), int(L), int(seed)), reihe, f)
if (live := st.session_state.get("live_rho")) is not None:
    if live[0] == (int(c), int(L), int(seed)):
        st.dataframe([{"ρ": EV.komma(r["rho"], 2), "Median Besuche": EV.gross(int(r["median_besuche"])), "Median Einheiten DAG": EV.gross(int(r["median_einheiten"])),
                       "mittlerer Fächer": EV.komma(r["faecher"], 2), "Instanzen": r["n"]} for r in live[1]], hide_index=True, width="stretch")
        st.info(f"Faktor größter ÷ kleinster Median der Besuche: {EV.komma(live[2], 1)} (c = {live[0][0]}, L = {live[0][1]}, geschichtet, Ebenensprung {EV.komma(C.SKIP_MESS, 1)}).")
    else:
        st.caption("Die letzte Messung gehört zu anderen Einstellungen; zum Aktualisieren den Knopf erneut drücken.")

st.markdown("**Gegenfall Rautenkette:** ein Enderzeugnis und darunter k Ebenen mit je zwei Teilen; jedes Teil verweist auf beide Teile der nächsten Ebene (Menge 2).")
st.dataframe([{"k": k, "Besuche naiv": EV.ganz(_raute(k)[0]), "Einheiten DAG": EV.ganz(_raute(k)[1])} for k in (2, 4, 6, 8, 10, 12)], hide_index=True, width="stretch")
st.caption("Besuche 2^(k+1) − 1, Einheiten 6k − 1 (Satz, folgt aus dem Bau; in den Tests für k = 1 bis 12 nachgerechnet).")
_zeige(EV.verdict_baukasten(tab["baukasten"]))

st.markdown("---")

# --- Experiment 3 --------------------------------------------------------------------------------------------------------------------------

st.subheader("🔬 Experiment 3: Ein Bestand, viele Vorkommen: Baumdenken")
st.markdown(
    "**Baumdenken** nettet jedes Vorkommen im aufgefalteten Baum einzeln gegen den **vollen** Bestand des Teils, vergibt ihn also so oft, wie das Teil vorkommt. Es ist eine **eigene Modellierung** "
    "eines Fehlers, keine Aussage über ein bestimmtes System. Es liefert nie mehr als das richtige Netto (eigene Herleitung unten, in den Tests an allen Zufallsinstanzen geprüft), und es weicht nur ab, wo ein Teil "
    "mit Bestand an mehreren Wegen sitzt."
)
if bd is None:
    st.info(f"Zu groß für die Live-Rechnung ({EV.gross(a.besuche)} Besuche): kein Vergleich Teil für Teil.")
else:
    st.dataframe([{"Teil": bom.names[p], "Wege": EV.gross(a.wege[p]), "Bestand": a.bestand[p], "Netto (DAG, richtig)": EV.gross(wahr[p]), "Netto Baumdenken": EV.gross(bd[p]),
                   "Differenz": EV.gross(wahr[p] - bd[p])} for p in range(a.teile) if a.teile <= 40 or wahr[p] != bd[p] or a.wege[p] > 1][:40], hide_index=True, width="stretch")
    if a.teile > 40:
        st.caption("Gezeigt: bis zu 40 Teile mit mehreren Wegen oder abweichendem Netto.")
st.markdown("**Nachzählen:** 40 Instanzen derselben Familie (Zufalls-Seeds ab dem der Seitenleiste; beim Fahrrad die Familie „Zufall, geschichtet“), Baumdenken gegen das richtige Netto.")
if st.button("Baumdenken nachzählen", key="knopf_bd"):
    with st.spinner("Rechne 40 Instanzen …"):
        z = EV.messe_baumdenken_live(settings)
    st.session_state["live_bd"] = (settings, z)
if (live := st.session_state.get("live_bd")) is not None:
    if live[0] == settings:
        fam = live[0].familie if live[0].familie != C.FAHRRAD else C.GESCHICHTET
        _zeige(EV.verdict_baumdenken_zaehlung(live[1], C.FAMILIE_NAME[fam]))
    else:
        st.caption("Die letzte Zählung gehört zu anderen Einstellungen; zum Aktualisieren den Knopf erneut drücken.")
st.markdown("**Eingefroren (Raster, 60 Instanzen je Zelle):** Instanzen mit abweichendem Netto, nach Bestandsdichte.")
st.dataframe([{"c": r["c"], "L": r["L"], "Ebenensprung": EV.komma(r["skip"], 2), "Bestandsdichte": EV.komma(r["dichte"], 2), "abweichend": f"{r['abweichend']} von {r['gerechnet']}",
               "Median der Abweichung": EV.prozent(r["median_abweichung"])} for r in tab["baumdenken"]], hide_index=True, width="stretch")
_zeige(EV.verdict_baumdenken_raster(tab["baumdenken"]))

st.markdown("---")

# --- Absatz Reihenfolge --------------------------------------------------------------------------------------------------------------------

st.subheader("🔬 Absatz: Die Reihenfolge")
st.markdown(
    "Zwei Abläufe sind **reihenfolgeabhängig**: „verwerfen“ (später eintreffender Bedarf geht verloren) und „ungenettet addieren“ (er wird ungenettet addiert und weitergereicht). Beide sind in **jeder topologischen "
    "Reihenfolge** richtig (Satz, folgt aus dem Bau; in den Tests an allen 120 Reihenfolgen des Fahrrads und an Zufallsinstanzen als Identität geprüft) und können falsch sein, wenn die Reihenfolge nicht topologisch ist, "
    "etwa bei Sortierung nach kürzester Tiefe; wie oft, zeigt die Zählung unten und hängt vom Ebenensprung, von der Zahl der Ebenen und vom Gleichstand ab. Baumdenken dagegen **hängt nicht von der "
    "Reihenfolge ab**: wo es abweicht (möglich bei Bestand an mehrfach besuchten Teilen), weicht es in jeder Reihenfolge gleich ab. „Verwerfen“ braucht keinen Bestand, um abzuweichen; „ungenettet addieren“ und Baumdenken brauchen ihn (Zählung unten). Mit Wegen und Hülle in Graphen beschäftigt sich die Demo `wege-und-huelle-demo` "
    "(nur der Name, hier nicht verlinkt)."
)
rf = EV.reihenfolgen(a)
st.dataframe([{"Reihenfolge": r["name"], "topologisch": "ja" if r["topologisch"] else "nein", "Abweichung „verwerfen“": EV.prozent(r["verwerfen"]),
               "Abweichung „addieren“": EV.prozent(r["addieren"])} for r in rf], hide_index=True, width="stretch")
st.caption("Abweichung = Summe der Beträge der Differenzen je Teil geteilt durch die Summe des richtigen Netto. Teilenummern steigen mit der Entwurfsebene; im Fall „zufällig“ entscheidet der Gleichstand zufällig.")
zr = tab["reihenfolge"]
_zeige(EV.verdict_reihenfolge(zr))
st.dataframe([{"c": r["c"], "L": r["L"], "Ebenensprung": EV.komma(r["skip"], 2), "Gleichstand": C.GLEICHSTAND_NAME[r["gleichstand"]], "Bestandsdichte": EV.komma(r["dichte"], 1),
               "Tiefenreihenfolge nicht topologisch": f"{r['nicht_topologisch']} von {r['n']}", "„verwerfen“ weicht ab": f"{r['verwerfen']} von {r['n']}",
               "„addieren“ weicht ab": f"{r['addieren']} von {r['n']}"} for r in zr], hide_index=True, width="stretch")
(v0, v5), (a0, a5), vn = EV.reihenfolge_ohne_bestand(zr)
st.caption(
    f"Eingefroren, je Zelle {zr[0]['n']} Instanzen. Die Mediane im Verdikt laufen nur über die abweichenden Instanzen, der Bestand ist 5 oder 20 Stück gegen einen Bedarf von {C.BEDARF}. "
    f"Zelle c = 5, L = 6, Sprung 0,2, Gleichstand nach Teilenummer: ohne Bestand weicht „verwerfen“ in {v0} von {vn} Instanzen ab, mit Bestand (Dichte 0,5) in {v5}; "
    f"„ungenettet addieren“ ohne Bestand in {a0}, mit Bestand in {a5}."
)

st.markdown("---")

# --- Experiment 5: Wanduhr -----------------------------------------------------------------------------------------------------------------

st.subheader("🔬 Experiment 5: Die Wanduhr")
st.caption(
    f"Misst an einem **festen Fächer** mit höchstens {EV.ganz(C.ZEIT_LIMIT)} Besuchen (Besuchszahl bekannt: Satz), {C.ZEIT_WIEDERHOLUNGEN} Wiederholungen, wie viele Besuche je Sekunde das Auffalten in dieser "
    "Python-Implementierung schafft; die Zeit der aktuellen Stückliste ist dann eine **Umrechnung**, keine Messung."
)
if st.button("Wanduhr messen", key="knopf_zeit"):
    with st.spinner("Messe …"):
        st.session_state["live_zeit"] = Z.messe_referenz(int(c))
if (zt := st.session_state.get("live_zeit")) is not None:
    vr, er, sa, sd = zt
    _zeige(EV.verdict_wanduhr(vr, er, sa, sd))
    rate = vr / EV.median(sa)
    st.dataframe([{"Stückliste": "aktuelle", "Besuche naiv": EV.gross(a.besuche), "Umrechnung Auffalten": Z.dauer(a.besuche / rate), "Einheiten DAG": EV.ganz(a.einheiten)}], hide_index=True, width="stretch")
    st.caption("Umrechnung: Besuche geteilt durch die gemessene Rate, unter der Annahme gleicher Kosten je Besuch (gilt nicht für andere Rechner oder Sprachen).")

st.markdown("---")

# --- Grenzen -------------------------------------------------------------------------------------------------------------------------------

st.subheader("🚧 Wo die Annahmen enden")
st.markdown(
    """
| Annahme | Was passiert, wenn sie verletzt ist | Wer setzt an |
|---|---|---|
| **Die Stückliste ist kreisfrei** | Ein Kreis (Teil enthält sich selbst) hat keine Auflösung: kein Low-Level-Code, keine topologische Reihenfolge. Der Generator erzeugt keine Kreise; Erkennung nur im Test (Kahn). | Kreise erkennen (Stück zu Kreisen und Rückkopplung) |
| **Menge je Verknüpfung ist ganzzahlig, Bedarf in Stück** | Lose Mengen, Ausbeuten und Ausschuss machen aus dem Bedarf Gleitkommazahlen; hier ganze Zahlen (Python, kein Überlauf). | – |
| **Der Bestand ist ein fester Vorrat je Teil** | Reservierungen, Chargen und Termine kommen nicht vor; ein Bestand ist hier eine Zahl. | Losgrößen und Bestandsplanung |
| **Eine Variante je Teil** | Varianten und Alternativstücklisten (Wahl zwischen Unterbaugruppen) sind nicht modelliert. | – |
| **Die Generatoren** | Die Zahlen gelten für diese Familien: fester Fächer, Zufall, geschichtet (Ebenengröße, Zukauf 0,15, Sprung, Obergrenze 60; vaterlose Teile werden angehängt, auch an ein Zukaufteil), Baukasten, Rautenkette, ein Fahrrad. Echte Stücklisten sind nicht Teil der Messung. | – |
| **Zerlegung durch Abschalten** | Abschalten einer Eigenschaft ist keine Herleitung; die Wirkungen multiplizieren sich nicht einfach. Der Faktor über ρ streut mit den Zufalls-Seeds. | – |
| **Wanduhr** | Sekunden gelten nur für diese Python-Implementierung auf dem Rechner der Messung; die Umrechnung auf die aktuelle Stückliste nimmt gleiche Kosten je Besuch an. | – |
"""
)

st.markdown("---")

with st.expander("📐 Mathematische Formulierung"):
    # erklaerseite:lesehilfe:start (erzeugt von tools/set_demo_explainer.py (Website-Repo) aus tools/content/explainers/stuecklisten-erklaert.json, nicht von Hand ändern)
    st.markdown(
        r"""
**Lesehilfe.** Gegeben ist eine Stückliste mit Mengen, ein Bedarf am Enderzeugnis und ein Lagerbestand je Teil; gesucht ist, was von jedem Teil noch beschafft oder gefertigt werden muss. Daneben wird gezählt, wie viele Besuche ein naives Auffalten braucht.

| Symbol | Bedeutung |
|---|---|
| $n$, $m$ | Zahl der Teile und der Verknüpfungen (Teil 0 ist das Enderzeugnis) |
| $q_{fp}$ | Menge: so viele Stück von Teil $p$ stecken in einem Stück von Teil $f$ |
| $\mathrm{size}(p)$, $w(p)$ | Größe des aufgefalteten Baums unter $p$; Zahl der Wege vom Enderzeugnis zu $p$ |
| $c$, $L$ | Kinder je Teil (beim geschichteten Zufall im Mittel) und Zahl der Ebenen |
| $D$, $B(p)$ | Bedarf am Enderzeugnis; Lagerbestand des Teils $p$ |
| $G(p)$, $N(p)$ | Bedarf an Teil $p$ vor und nach Abzug des Bestands |
| $\pi$, $G_\pi$, $N_\pi$ | ein Weg vom Enderzeugnis zum Teil; Bedarf und Netto auf diesem Weg |
| $\mathrm{LLC}(p)$ | Low-Level-Code: längster Weg in Kanten vom Enderzeugnis |

[Schritt für Schritt erklärt, mit Herleitung und Literatur](https://sebastianhanisch.net/stuecklisten-erklaert.html#fachleute)
        """
    )
    # erklaerseite:lesehilfe:end
    st.markdown(
        r"""
**Stückliste.** Ein gerichteter kreisfreier Graph auf den Teilen $0, \dots, n-1$ (Teil 0 ist das Enderzeugnis); eine Verknüpfung $f \to p$ hat die Menge $q_{fp} \in \{1, 2, 3\}$.
Einheiten DAG: $n + m$ ($m$ = Zahl der Verknüpfungen).

**Besuche naiv.** Die Größe des aufgefalteten Baums, von unten gerechnet:
        """
    )
    st.markdown(r"$$ \mathrm{size}(p) = 1 + \sum_{p \to k} \mathrm{size}(k), \qquad \text{Besuche} = \mathrm{size}(0) = \sum_p w(p) $$")
    st.markdown(r"mit der Zahl der Wege $w(0) = 1$, $w(k) = \sum_{p \to k} w(p)$ (die Menge $q$ zählt nicht mit: sie vervielfacht den Bedarf, nicht die Besuche).")
    st.markdown(r"**Fester Fächer** (Satz): jedes Teil hat genau $c$ Kinder, $L$ Ebenen.")
    st.markdown(r"$$ \text{Besuche} = \sum_{l=0}^{L-1} c^l = \frac{c^L - 1}{c - 1} $$")
    st.markdown(r"**Brutto und Netto.** Mit Bedarf $D$, Bestand $B(p)$ ($B(0) = 0$):")
    st.markdown(r"$$ G(p) = D\,[p = 0] + \sum_{f \to p} q_{fp}\, N(f), \qquad N(p) = \max\bigl(0,\; G(p) - B(p)\bigr) $$")
    st.markdown(
        r"""
Jede topologische Reihenfolge gibt dasselbe $N$ (Satz: $G(p)$ hängt nur von den Vätern ab, und alle Väter von $p$ liegen in jeder topologischen Reihenfolge vor $p$).

**Baumdenken.** Jeder Weg $\pi$ vom Enderzeugnis zu $p$ nettet einzeln: $N_\pi = \max(0, G_\pi - B(p))$. Da $x \mapsto \max(0, x - B)$ mit $B = B(p) \ge 0$ konvex ist und in 0 den Wert 0 hat, ist sie
superadditiv: $\sum_\pi \max(0, x_\pi - B) \le \max(0, \sum_\pi x_\pi - B)$. Mit der Monotonie von $N$ in $G$ folgt per Induktion über die topologische Reihenfolge, dass Baumdenken nie mehr Netto liefert als die Rechnung im DAG (eigene Herleitung, nicht aus der Literatur;
in den Tests an allen Zufallsinstanzen und am Fahrrad geprüft).

**Low-Level-Code.** $\mathrm{LLC}(0) = 0$, $\mathrm{LLC}(p) = 1 + \max_{f \to p} \mathrm{LLC}(f)$ (längster Weg in Kanten); die kürzeste Tiefe ist die Länge des kürzesten Weges.
        """
    )

st.markdown("---")
st.caption(
    "Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – "
    "Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). "
    "Mehr zu den Demos: [Interaktive Demos](https://sebastianhanisch.net/demos.html)."
)
