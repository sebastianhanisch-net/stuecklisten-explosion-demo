"""Jede Zahl des README, nachgerechnet über dieselben Funktionen wie in der App und die eingefrorenen Tabellen (DEMO-PLAYBOOK §4).

Aufbau: aus Handrechnung, Generatoren und Tabellen werden die Textstücke gebildet (mit derselben Schreibweise wie die App: `sle_evaluation.komma`), und jedes Textstück muss im README
stehen. Steht eine Zahl im README, die hier nicht vorkommt, fällt sie in `tools/readme_app_numbers.py` auf (Bericht, kein Befund) und gehört in diese Datei.

Zahl im README -> Test:
  7 / 11 / 59 / 89 / 13 / 43 / 48 / 0 (Fahrrad)                      test_fahrrad_*
  3 / 10 (120 Reihenfolgen)                                          test_fahrrad_120_reihenfolgen
  480 von 480 / 79 / 779 (fester Fächer)                             test_fester_faecher
  9,8 .. 2,2 (Faktor über rho), 14,3 .. 41,9 (Streuung)               test_faktor_und_streuung
  21,8 .. 1,1 und 6,9 / 6,7 / 3,4 (Zerlegung)                         test_zerlegung
  2047 / 59 (Raute)                                                  test_raute
  320 von 320 / 0,58 / 0,81 / 0,814 (Baukasten)                      test_baukasten
  0 von 480 / 1350 von 1440 / 1920 / 6,6 % / 12,9 % / 31,2 %         test_baumdenken
  1440 von 1440 / 59 / 4 / 60 / 39 / 42 / 35 / 0                      test_reihenfolge
  NNN Tests                                                          tools/readme_test_counts.py (siehe test_readme_nennt_die_testzahl_in_einem_satz)
"""

import itertools
import re
from pathlib import Path

import pytest

import sle_constants as C
import sle_evaluation as ev
import sle_tables as T
from sle_brutto import besuche, einheiten, wege_je_teil
from sle_generator import FAHRRAD_BESTAND, FAHRRAD_BOM, gen_raute
from sle_llc import llc, reihenfolge_nach_llc
from sle_messung import tiefenreihenfolge
from sle_netto import netto_baumdenken, netto_exakt, netto_in_reihenfolge
from sle_rng import SplitMix64
from sle_struktur import ist_topologisch, kuerzeste_tiefe

ROOT = Path(__file__).resolve().parent.parent
K = ev.komma


@pytest.fixture(scope="module")
def readme():
    return (ROOT / "README.md").read_text(encoding="utf-8")


@pytest.fixture(scope="module")
def tab():
    return T.lade()


def _drin(readme, *stuecke):
    fehlt = [s for s in stuecke if s not in readme]
    assert not fehlt, fehlt


def test_fahrrad_zahlen(readme):
    b, bestand = FAHRRAD_BOM, FAHRRAD_BESTAND
    assert (besuche(b), einheiten(b), len(b.kids)) == (7, 11, 5)
    wahr = netto_exakt(b, 10, bestand, reihenfolge_nach_llc(b))
    assert wahr == [10, 10, 10, 16, 43] and sum(wahr) == 89
    assert wege_je_teil(b)[4] == 3 and llc(b)[4] == 3 and kuerzeste_tiefe(b)[4] == 1
    o = tiefenreihenfolge(b, "nummer", SplitMix64(0))
    assert o == (0, 1, 2, 4, 3)
    bd = netto_baumdenken(b, 10, bestand, 100)
    assert (netto_in_reihenfolge(b, 10, bestand, o, "verwerfen")[4], netto_in_reihenfolge(b, 10, bestand, o, "addieren")[4], bd[4], sum(bd)) == (0, 48, 13, 59)
    fehlt = (sum(wahr) - sum(bd)) / sum(wahr)
    _drin(readme, "7 Besuche gegen 11 Einheiten (5 Teile + 6 Verknüpfungen)", "Netto 10, 10, 10, 16, 43", "„verwerfen“ 0, „addieren“ 48, Baumdenken 13, richtig 43",
          f"59 statt 89 Stück Netto ({ev.prozent(fehlt)} fehlen)", "Low-Level-Code der Schraube 3, kürzeste Tiefe 1")


def test_fahrrad_120_reihenfolgen(readme):
    b, bestand = FAHRRAD_BOM, FAHRRAD_BESTAND
    wahr = netto_exakt(b, 10, bestand, reihenfolge_nach_llc(b))
    topo = verw = add = 0
    for o in itertools.permutations(range(5)):
        topo += ist_topologisch(b, o)
        verw += netto_in_reihenfolge(b, 10, bestand, o, "verwerfen") == wahr
        add += netto_in_reihenfolge(b, 10, bestand, o, "addieren") == wahr
    assert (topo, verw, add) == (3, 3, 10)
    _drin(readme, "3 sind topologisch; „verwerfen“ ist genau in diesen 3 richtig, „addieren“ in 10")


def test_fester_faecher(readme, tab):
    z = tab["fest"]
    assert (sum(x["gleich"] for x in z), sum(x["n"] for x in z), len(z)) == (480, 480, 48)
    med = {x["s"]: x["einheiten"] for x in z if (x["c"], x["L"]) == (3, 8)}
    assert (med[3], med[60]) == (79, 779)
    _drin(readme, "in 480 von 480 Instanzen (48 Zellen", "Median 79 bei s = 3, 779 bei s = 60")


def test_faktor_und_streuung(readme, tab):
    f = {(z["c"], z["L"]): ev.komma(z["faktor"], 1) for z in tab["rho"]}
    erwartet = {(3, 6): "9,8", (3, 10): "15,6", (3, 14): "21,8", (5, 6): "4,6", (5, 10): "4,1", (5, 14): "4,1", (8, 6): "2,6", (8, 10): "2,1", (8, 14): "2,2"}
    assert f == erwartet
    _drin(readme, "c = 3: 9,8 (L = 6), 15,6 (L = 10), 21,8 (L = 14); c = 5: 4,6; 4,1; 4,1; c = 8: 2,6; 2,1; 2,2")
    s = {(z["c"], z["L"]): (K(min(z["faktoren"]), 1), K(max(z["faktoren"]), 1)) for z in tab["streuung"]}
    assert s == {(3, 10): ("14,3", "18,3"), (3, 14): ("19,5", "41,9")}
    _drin(readme, "c = 3, L = 10: 14,3 bis 18,3; c = 3, L = 14: 19,5 bis 41,9", "fünf getrennte Mengen zu je 40 Instanzen")
    z314 = next(z for z in tab["rho"] if (z["c"], z["L"]) == (3, 14))
    assert (K(z314["reihe"][0]["faecher"]), K(z314["reihe"][-1]["faecher"])) == ("3,11", "3,05")
    _drin(readme, "3,11 gegen 3,05")


def test_zerlegung(readme, tab):
    zl = {r["variante"]: r for r in tab["zerlegung"] if (r["c"], r["L"]) == (3, 14)}
    f = {name: K(r["faktor"], 1) for name, r in zl.items()}
    assert f["Standard"] == "21,8" and f["ohne Zukauf"] == "14,1" and f["fester Fächer c statt 1 bis 2c-1"] == "14,5"
    assert f["ohne Zukauf, fester Fächer"] == "8,8" and f["ohne Zukauf, Ebenensprung, ohne Streuung des Fächers"] == "5,6"
    assert f["ohne Anhängen vaterloser Teile"] == "3,9" and f["ohne Ebenensprung"] == "125,2" and f["alle Ebenen 60 Teile breit (rho ohne Wirkung)"] == "1,1"
    assert zl["ohne Anhängen, Zukauf, Ebenensprung und Streuung (Satz: Faktor 1)"]["faktor"] == 1.0
    _drin(readme, "Standard 21,8; ohne Zukauf 14,1; fester Fächer 14,5; ohne Zukauf und fester Fächer 8,8; ohne Zukauf, Sprung und Streuung 5,6; **ohne Anhängen vaterloser Teile 3,9**",
          "alles Genannte abgeschaltet 1,00", "ohne Ebenensprung 125,2; alle Ebenen 60 Teile breit 1,1", "(ohne: 3,9)")
    e = zl["Standard"]["faecher_ebenen"]
    breit = " / ".join(K(x, 1) for x in e[0])
    schmal = " / ".join(K(x, 1) for x in e[-1])
    assert (breit, schmal) == ("6,8 / 6,7 / 3,4", "4,0 / 3,3 / 2,9")
    _drin(readme, f"bei ρ = 2 {breit}, bei ρ = 0,25 {schmal}")
    assert zl["Standard"]["faktor"] == next(z for z in tab["rho"] if (z["c"], z["L"]) == (3, 14))["faktor"]    # gleiche Zufalls-Seeds wie die Tabelle über rho


def test_zukaufteile_bekommen_durch_das_anhaengen_kinder(monkeypatch):
    """README: c = 3, L = 6, rho = 1, ohne Sprung, Zufalls-Seeds 0 bis 199: 850 von 2961 Zukaufteilen haben Kinder."""
    import sle_generator as G
    from sle_rng import SplitMix64
    from sle_struktur import ohne_unerreichbare

    groessen = [1]
    for _ in range(1, 6):
        groessen.append(min(C.CAP, max(3, 3 * groessen[-1])))
    gesehen = {}

    def merken(kids, level):
        gesehen["kids"] = kids
        return ohne_unerreichbare(kids, level)

    monkeypatch.setattr(G, "ohne_unerreichbare", merken)
    mit_kindern = gesamt = 0
    for seed in range(200):
        rng = SplitMix64(seed)  # die ersten Züge des Generators entscheiden je Teil der Ebenen 1 bis L-2 über den Zukauf
        erste = sum(groessen[:1])
        zukauf = []
        for l in range(1, 5):
            zukauf += [p for p in range(erste, erste + groessen[l]) if rng.random() < C.P_ZUKAUF]
            erste += groessen[l]
        G.gen_geschichtet(SplitMix64(seed), 6, 3, 1.0, 0.0)
        gesamt += len(zukauf)
        mit_kindern += sum(1 for p in zukauf if gesehen["kids"][p])
    assert (mit_kindern, gesamt) == (850, 2961)


def test_anteil_mehrfach_verwendeter_teile_folgt_rho_nicht_gleichmaessig():
    """App, Hilfe zu ρ: in den neun Messzellen ist der Anteil bei ρ = 0,25 am größten, die Reihe ist aber nicht in jeder Zelle monoton."""
    zellen = [{r["rho"]: r["mehrvater"] for r in z["reihe"]} for z in T.lade()["rho"]]
    assert len(zellen) == 9
    assert all(max(z, key=z.get) == 0.25 for z in zellen)
    assert any([z[r] for r in (0.25, 0.5, 1.0, 2.0)] != sorted((z[r] for r in z), reverse=True) for z in zellen)


def test_raute(readme):
    b = gen_raute(10)
    assert (besuche(b), einheiten(b)) == (2047, 59)
    _drin(readme, "2047 Besuche gegen 59 Einheiten", "Einheiten 6k − 1 für k = 1 bis 12")


def test_baukasten(readme, tab):
    z = tab["baukasten"]
    assert sum(x["identitaet"] for x in z) == sum(x["n"] for x in z) == 320
    assert (K(min(x["median"] for x in z)), K(max(x["median"] for x in z)), K(max(x["maximum"] for x in z), 3)) == ("0,58", "0,81", "0,814")
    _drin(readme, "in 320 von 320 Instanzen", "im Median 0,58 bis 0,81, größter Einzelwert 0,814")


def test_baumdenken(readme, tab):
    z = tab["baumdenken"]
    ohne = [x for x in z if x["dichte"] == 0.0]
    mit = [x for x in z if x["dichte"] > 0.0]
    assert (sum(x["abweichend"] for x in ohne), sum(x["gerechnet"] for x in ohne)) == (0, 480)
    assert (sum(x["abweichend"] for x in mit), sum(x["gerechnet"] for x in mit)) == (1350, 1440)
    assert sum(x["gerechnet"] for x in z) == 1920 and sum(x["ueber_wahr"] for x in z) == 0
    c5 = {x["dichte"]: x for x in z if (x["c"], x["L"], x["skip"]) == (5, 6, 0.0)}
    assert all(c5[d]["abweichend"] == 60 for d in (0.25, 0.5, 1.0))
    assert [ev.prozent(c5[d]["median_abweichung"]) for d in (0.25, 0.5, 1.0)] == ["6,6 %", "12,9 %", "31,2 %"]
    _drin(readme, "in 0 von 480 gerechneten Instanzen ab", "in 1350 von 1440 gerechneten Instanzen ab", "in 60 von 60 bei jeder Dichte", "6,6 % bei Dichte 0,25, 12,9 % bei 0,5, 31,2 % bei 1,0",
          "0 von 1920 gerechneten Instanzen mit mehr")


def test_reihenfolge(readme, tab):
    zl = tab["reihenfolge"]

    def z(L, skip, gs, dichte=0.5):
        return next(x for x in zl if (x["L"], x["skip"], x["gleichstand"], x["dichte"]) == (L, skip, gs, dichte))

    assert sum(x["topo_geprueft"] for x in zl) == 1440 and sum(x["topo_abweichend"] for x in zl) == 0
    a = z(6, 0.2, "nummer")
    assert (a["nicht_topologisch"], a["verwerfen"], a["addieren"]) == (59, 59, 4)
    b = z(6, 0.2, "zufall")
    assert (b["nicht_topologisch"], b["addieren"]) == (60, 39)
    assert z(4, 0.0, "nummer")["nicht_topologisch"] == 0 and z(4, 0.05, "nummer")["nicht_topologisch"] == 0 and z(4, 0.05, "zufall")["nicht_topologisch"] == 42
    assert z(6, 0.05, "nummer")["nicht_topologisch"] == 35
    o = z(6, 0.2, "nummer", 0.0)
    assert (o["verwerfen"], o["addieren"]) == (59, 0)
    _drin(readme, "in 1440 von 1440 Instanzen dasselbe Netto", "nicht topologisch in 59 von 60 Instanzen, „verwerfen“ weicht in 59 ab, „addieren“ in 4; mit zufälligem Gleichstand 60 von 60 und 39",
          "L = 4 ohne Sprung: 0 von 60; L = 4, Sprung 0,05, Gleichstand nach Teilenummer: 0 von 60 (mit zufälligem Gleichstand 42 von 60); L = 6, Sprung 0,05, nach Teilenummer: 35 von 60",
          "„verwerfen“ weicht ohne Bestand in 59 von 60 ab (mit Bestand 59), „addieren“ in 0 (mit Bestand 4)")


def test_readme_nennt_die_testzahl_in_einem_satz(readme):
    """Die Zahl selbst prüft `tools/readme_test_counts.py` gegen `pytest --collect-only` (ein Unterprozess dafür kostet im Test ebenso viel wie die Sammlung)."""
    assert re.search(r"Die Suite hat \d+ Tests \(`pytest tests`\)\.", readme)
