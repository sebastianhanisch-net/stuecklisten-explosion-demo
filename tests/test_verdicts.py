"""Verdikte an von Hand gesetzten Werten (DEMO-PLAYBOOK §12): jede Schwelle, jeder Zweig und jede genannte Zahl steht hier.

Ein Verdikt ist eine reine Funktion `(Art, Text)` auf Zahlen und Zeilen, nicht auf Zufalls-Seeds."""

import sle_constants as C
import sle_evaluation as ev


# --- Schreibweisen -------------------------------------------------------------------------------------------------------------------------------

def test_zahlenformate():
    assert ev.komma(1.0) == "1,00" and ev.komma(0.5, 1) == "0,5"
    assert ev.ganz(1234567) == "1.234.567" and ev.ganz(7) == "7"
    assert ev.prozent(0.337) == "33,7 %" and ev.prozent(1.0, 0) == "100 %"
    assert ev.gross(999_999_999_999) == "999.999.999.999"
    assert ev.gross(2 ** 41 - 1) == "2,19 · 10^12"     # ab 13 Stellen: Mantisse und Zehnerpotenz
    assert ev.gross(10 ** 12) == "1,00 · 10^12"           # 10^12 hat 13 Stellen


# --- Experiment 1 --------------------------------------------------------------------------------------------------------------------------------

def test_explosion_unter_1_ist_keine_explosion():
    kind, text = ev.verdict_explosion(C.FAHRRAD, 5, 6, 7, 11, True, 3, "Schraube")
    assert kind == "info" and text.startswith("Keine Explosion.")
    assert "Besuche naiv 7 (aufgefaltet und gezählt) gegen Einheiten DAG 11 (5 Teile + 6 Verknüpfungen); Besuche ÷ Einheiten = 0,64." in text
    assert "Meistbesuchtes Teil: Schraube mit 3 Wegen." in text and "Satz" not in text


def test_explosion_baukasten_nennt_den_satz():
    kind, text = ev.verdict_explosion(C.BAUKASTEN, 5, 6, 7, 11, True, 3, "T4")
    assert kind == "info" and "Besuche = Verknüpfungen + 1" in text


def test_explosion_schwellen_bei_1_und_10():
    assert ev.verdict_explosion(C.FEST, 3, 3, 10, 10, True, 1, "T")[1].startswith("Der Baum ist 1,0-mal so groß")        # genau 1: schon keine Unterschreitung
    assert ev.verdict_explosion(C.FEST, 3, 3, 99, 10, True, 1, "T")[0] == "info"                                          # 9,9
    kind, text = ev.verdict_explosion(C.FEST, 3, 3, 100, 10, False, 1, "T")                                               # genau 10
    assert kind == "warning" and text.startswith("Explosion: Auffalten besucht 10-mal") and "von unten gerechnet (nicht aufgefaltet)" in text


def test_explosion_sehr_gross_wird_in_zehnerpotenzen_genannt():
    kind, text = ev.verdict_explosion(C.RAUTE, 61, 118, 2 ** 31 - 1, 179, False, 2 ** 30, "T60")
    q = int((2 ** 31 - 1) / 179)                                               # 11.997.1xx: über einer Million, also ganzzahlig und ohne Nachkommastellen genannt
    assert kind == "warning" and "2.147.483.647" in text and f"{ev.ganz(q)}-mal" in text


# --- Experiment 2 --------------------------------------------------------------------------------------------------------------------------------

def test_verdict_fest_zaehlt_gleiche_instanzen():
    zeilen = [{"n": 10, "gleich": 10}, {"n": 10, "gleich": 10}]
    kind, text = ev.verdict_fest(zeilen)
    assert kind == "success" and "in 20 von 20 Instanzen (2 Zellen" in text and "Satz" in text
    kind, text = ev.verdict_fest([{"n": 10, "gleich": 10}, {"n": 10, "gleich": 9}])
    assert kind == "error" and "nur 19 von 20" in text


def _rho_zelle(c, L, f):
    return {"c": c, "L": L, "faktor": f, "reihe": [{"n": 40}]}


def test_verdict_rho_zaehlt_zellen_und_nennt_den_gegenfall():
    zellen = [_rho_zelle(3, 14, 21.84), _rho_zelle(5, 6, 4.64), _rho_zelle(8, 10, 2.15), _rho_zelle(8, 14, 2.5), _rho_zelle(3, 10, 10.0)]
    kind, text = ev.verdict_rho(zellen)
    assert kind == "warning"
    assert "zwischen 2,1 und 21,8" in text                                    # 2,15 wird auf 2,1 gerundet (Gleitkomma-Darstellung)
    assert "höchstens 2,5 in 2 von 5 Zellen, über 10 in 1 (c = 3, L = 14: 21,8)" in text and "Median über 40 Instanzen" in text
    kind, text = ev.verdict_rho([_rho_zelle(8, 10, 2.15), _rho_zelle(8, 14, 2.21)])
    assert kind == "info" and "über 10 in 0" in text and "(c = 3, L = 14" not in text


def _zerl(name, f, ebenen=None):
    return {"variante": name, "c": 3, "L": 14, "n": 40, "faktor": f, "faecher_ebenen": ebenen or [[3.0, 3.0, 3.0]] * 4}


def test_verdict_zerlegung_mit_und_ohne_halbierung():
    breit = [[6.8, 6.7, 3.4]] + [[3.8, 4.0, 4.1]] * 2 + [[4.0, 3.3, 2.9]]
    z = [_zerl("Standard", 20.0, breit), _zerl("ohne Anhängen vaterloser Teile", 9.0), _zerl("ohne Anhängen, Zukauf, Ebenensprung und Streuung (Satz: Faktor 1)", 1.0)]
    kind, text = ev.verdict_zerlegung(z)
    assert kind == "info" and "Standard 20,0; ohne Anhängen vaterloser Teile 9,0; mit allem Abgeschalteten 1,00 (Satz)" in text
    assert "6,8 / 6,7 / 3,4 bei rho = 2 gegen 4,0 / 3,3 / 2,9 bei rho = 0,25" in text
    assert "weniger als die Hälfte" in text and "ist nicht bewiesen" in text
    z[1]["faktor"] = 10.0                                                      # genau die Hälfte: nicht darunter
    assert "Kein einzelnes Abschalten senkt den Faktor auf die Hälfte" in ev.verdict_zerlegung(z)[1]


def test_verdict_streuung():
    kind, text = ev.verdict_streuung([{"c": 3, "L": 10, "n": 40, "mengen": 5, "faktoren": [14.3, 18.3, 16.0]}, {"c": 3, "L": 14, "n": 40, "mengen": 5, "faktoren": [19.5, 41.9]}])
    assert kind == "info" and "c = 3, L = 10: 14,3 bis 18,3; c = 3, L = 14: 19,5 bis 41,9" in text and "5 getrennten Zufalls-Seed-Mengen zu je 40" in text


def test_verdict_baukasten():
    zeilen = [{"c": 3, "L": 4, "n": 40, "median": 0.58, "maximum": 0.667, "identitaet": 40}, {"c": 5, "L": 6, "n": 40, "median": 0.79, "maximum": 0.814, "identitaet": 40}]
    kind, text = ev.verdict_baukasten(zeilen)
    assert kind == "info" and "2 Zellen, 80 Instanzen" in text and "zwischen 0,58 und 0,79" in text and "größter Einzelwert 0,814" in text and "in 80 von 80 Instanzen" in text


# --- Experiment 3 --------------------------------------------------------------------------------------------------------------------------------

def test_verdict_baumdenken_gleich_und_ungleich():
    kind, text = ev.verdict_baumdenken("T3", 5, 5, 40, 40, 0.0)
    assert kind == "info" and "dasselbe Netto (Summe 40 Stück)" in text
    kind, text = ev.verdict_baumdenken("Schraube", 43, 13, 89, 59, 30 / 89)
    assert kind == "warning" and "Netto Schraube 13 statt 43 Stück" in text and "Summe 59 statt 89" in text and "fehlen 33,7 %" in text
    assert "nie mehr als das richtige Netto" in text


def test_verdict_baumdenken_zaehlung():
    z = {"n": 40, "gerechnet": 38, "zu_gross": 2, "abweichend": 30, "median_abweichung": 0.084, "ueber_wahr": 0}
    kind, text = ev.verdict_baumdenken_zaehlung(z, "Zufall, geschichtet")
    assert kind == "warning" and "30 von 38 gerechneten Instanzen" in text and "8,4 %" in text and "2 von 40 Instanzen zu groß" in text
    kind, text = ev.verdict_baumdenken_zaehlung({**z, "abweichend": 0, "median_abweichung": 0.0}, "Zufall, geschichtet")
    assert kind == "info" and "Keine Abweichung" in text
    kind, text = ev.verdict_baumdenken_zaehlung({**z, "gerechnet": 0, "zu_gross": 40}, "Fester Fächer")
    assert kind == "info" and "Alle 40 Instanzen" in text and "20.000" in text


def test_keine_abweichung_wird_nicht_mit_der_deckung_jedes_einzelnen_vorkommens_begruendet():
    """Fahrrad mit 50 Schrauben: der Bestand deckt jedes Vorkommen einzeln (20, 10, 48), aber nicht die Summe 78; Baumdenken liefert 0 statt 28."""
    from sle_brutto import bedarf
    from sle_generator import FAHRRAD_BEDARF, fahrrad
    from sle_llc import reihenfolge_nach_llc
    from sle_netto import netto_baumdenken, netto_exakt

    bom, bestand = fahrrad()
    viel = (*bestand[:4], 50)
    assert bedarf(bom, FAHRRAD_BEDARF)[4] == 90 and viel[4] > max(20, 10, 48)
    assert netto_baumdenken(bom, FAHRRAD_BEDARF, viel, 20_000)[4] == 0
    assert netto_exakt(bom, FAHRRAD_BEDARF, viel, reihenfolge_nach_llc(bom))[4] == 28
    z = {"n": 40, "gerechnet": 40, "zu_gross": 0, "abweichend": 0, "median_abweichung": 0.0, "ueber_wahr": 0}
    for text in (ev.verdict_baumdenken_zaehlung(z, "Zufall, geschichtet")[1], ev.verdict_baumdenken("T3", 5, 5, 40, 40, 0.0)[1]):
        assert "jedem Vorkommen" not in text and "alle Vorkommen zusammen" in text


def test_verdict_baumdenken_raster():
    def r(d, abw, ueber=0, c=5, L=6, skip=0.0):
        return {"c": c, "L": L, "skip": skip, "dichte": d, "n": 60, "gerechnet": 60, "zu_gross": 0, "abweichend": abw, "median_abweichung": 0.1, "ueber_wahr": ueber}

    zeilen = [r(0.0, 0), r(0.25, 60), r(0.5, 58), r(1.0, 60), r(0.5, 10, c=3)]
    kind, text = ev.verdict_baumdenken_raster(zeilen)
    assert kind == "info" and "Dichte 0,00: 0 von 60; Dichte 0,25: 60 von 60; Dichte 0,50: 58 von 60; Dichte 1,00: 60 von 60" in text
    assert "Ohne Bestand (Dichte 0) weicht Baumdenken in 0 von 60 Instanzen ab" in text and "(5 Zellen, 300 gerechnete Instanzen) lieferte Baumdenken in 0 Instanzen mehr" in text
    assert "in 2 Instanzen mehr" in ev.verdict_baumdenken_raster(zeilen[:2] + [r(0.5, 1, ueber=2)] + zeilen[3:])[1]


# --- Absatz Reihenfolge ----------------------------------------------------------------------------------------------------------------------------

def _rf(dichte, verw, nicht_topo=59):
    return {"c": 5, "L": 6, "skip": 0.2, "gleichstand": "nummer", "dichte": dichte, "n": 60, "llc_ne_tiefe": 60, "nicht_topologisch": nicht_topo, "verwerfen": verw, "addieren": 4,
            "median_verwerfen": 0.0476, "median_addieren": 0.00007}


def test_verdict_reihenfolge_und_ohne_bestand():
    zeilen = [_rf(0.5, 59), {**_rf(0.0, 57), "addieren": 0}]
    kind, text = ev.verdict_reihenfolge(zeilen)
    assert kind == "info" and "Gleichstand nach Teilenummer, Bestandsdichte 0,50, 60 Instanzen" in text and "nicht topologisch in 59 von 60" in text
    assert "„verwerfen“ weicht ab in 59 (Median 4,8 %" in text and "„ungenettet addieren“ in 4 (Median 0,0 %)" in text and "in 60 von 60" in text
    assert ev.reihenfolge_ohne_bestand(zeilen) == ((57, 59), (0, 4), 60)
    assert "Bestandsdichte 0,00" in ev.verdict_reihenfolge(zeilen, dichte=0.0)[1]


# --- Experiment 5 --------------------------------------------------------------------------------------------------------------------------------

def test_verdict_wanduhr_mit_medianen():
    kind, text = ev.verdict_wanduhr(797_161, 70, [0.2, 0.1, 0.4], [0.0002, 0.0001, 0.0003])
    assert kind == "info"
    assert "0,200 s für 797.161 Besuche (Median von 3 Wiederholungen, 4,0 Mio. Besuche je Sekunde)" in text
    assert "DAG-Durchlauf: 0,200 ms für 70 Einheiten" in text
    assert "verschiedene Zähleinheiten" in text and "nur für diese Python-Implementierung" in text
