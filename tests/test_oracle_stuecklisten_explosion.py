"""Orakel-Tests stuecklisten-explosion-demo: andere Rechenwege als die der Demo (ORACLE-PLAYBOOK §2), gegen die Definition.

* Besuche, Wege und Brutto: Aufzählung ALLER Wege vom Enderzeugnis (Rekursion mit Pfadliste), nicht der Merkzettel von unten und nicht der Stapel.
* Netto: Fixpunkt-Iteration der Gleichungen N(p) = max(0, G(p) - B(p)), G(p) = D [p = 0] + Summe Menge * N(Vater), von N = 0 aus, nicht die einmalige Reihenfolge-Rechnung.
* Low-Level-Code: networkx `topological_generations` (mit dem einzigen Enderzeugnis als Quelle ist die Generation der längste Weg).
* Jede topologische Reihenfolge gibt dasselbe Netto (zufällig gezogene Reihenfolgen).
* Baumdenken: eine zweite, rekursive Umsetzung; nie mehr Netto als das richtige.
* Fehlerfinder: Auf dem Fahrrad muss die Tiefenreihenfolge ein falsches Netto geben; ein Prüfer, der das nicht fände, wäre blind.
"""

import pytest

import sle_constants as C
from sle_bestand import zufalls_bestand
from sle_brutto import bedarf, besuche, wege_je_teil
from sle_generator import FAHRRAD_BESTAND, FAHRRAD_BOM, gen_baukasten, gen_fest, gen_geschichtet
from sle_llc import llc, reihenfolge_nach_llc
from sle_messung import tiefenreihenfolge
from sle_netto import netto_baumdenken, netto_exakt, netto_in_reihenfolge
from sle_rng import SplitMix64
from sle_struktur import topo_order, vaeter


def alle_wege(b):
    """Alle Wege vom Enderzeugnis als (Endteil, Produkt der Mengen); rekursiv, mit Pfadwerten statt Merkzettel."""
    out = []

    def gehe(p, produkt):
        out.append((p, produkt))
        for ch, q in b.kids[p]:
            gehe(ch, produkt * q)

    gehe(0, 1)
    return out


def instanzen(n=60, base=7_000_000):
    """Kleine erfundene Stücklisten aus allen drei Zufallsfamilien (Aufzählung aller Wege muss klein bleiben)."""
    for i in range(n):
        rng = SplitMix64(base + i)
        if i % 3 == 0:
            yield gen_geschichtet(rng, 4 + i % 2, 2 + i % 2, (0.5, 1.0, 2.0)[i % 3], (0.0, 0.2)[i % 2], cap=12)
        elif i % 3 == 1:
            yield gen_baukasten(rng, 4, 2)
        else:
            yield gen_fest(rng, 2, 4, 3 + i % 4)


def test_besuche_wege_und_brutto_gegen_aufzaehlung():
    gesehen = 0
    for b in instanzen():
        wege = alle_wege(b)
        assert besuche(b) == len(wege)
        w = [0] * len(b.kids)
        g = [0] * len(b.kids)
        for p, produkt in wege:
            w[p] += 1
            g[p] += 10 * produkt
        assert wege_je_teil(b) == w
        assert bedarf(b, 10) == g
        gesehen += 1
    assert gesehen == 60


def netto_fixpunkt(b, D, bestand):
    """Löst N(p) = max(0, G(p) - B(p)) durch Iteration von N = 0 aus, bis sich nichts mehr ändert (höchstens n + 1 Runden)."""
    n = len(b.kids)
    v = vaeter(b)
    netto = [0] * n
    for _ in range(n + 2):
        neu = []
        for p in range(n):
            g = (D if p == 0 else 0) + sum(q * netto[f] for f, q in v[p])
            neu.append(max(0, g - bestand[p]))
        if neu == netto:
            return netto
        netto = neu
    raise AssertionError("keine Konvergenz")


def netto_rekursion(b, D, bestand):
    """Netto über die Väter, rekursiv mit Merkzettel: N(p) = max(0, D [p = 0] + Summe Menge * N(Vater) - B(p))."""
    v = vaeter(b)
    memo = {}

    def n(p):
        if p not in memo:
            memo[p] = max(0, (D if p == 0 else 0) + sum(q * n(f) for f, q in v[p]) - bestand[p])
        return memo[p]

    return [n(p) for p in range(len(b.kids))]


@pytest.mark.parametrize("dichte", [0.0, 0.5, 1.0])
def test_netto_gegen_fixpunkt_und_rekursion(dichte):
    for i, b in enumerate(instanzen(base=7_100_000)):
        bestand = zufalls_bestand(SplitMix64(900 + i), len(b.kids), dichte)
        erwartet = netto_fixpunkt(b, 10, bestand)
        assert netto_exakt(b, 10, bestand, reihenfolge_nach_llc(b)) == erwartet
        assert netto_rekursion(b, 10, bestand) == erwartet


def test_netto_am_fahrrad_gegen_fixpunkt():
    assert netto_fixpunkt(FAHRRAD_BOM, 10, FAHRRAD_BESTAND) == [10, 10, 10, 16, 43]


def test_low_level_code_gegen_networkx():
    nx = pytest.importorskip("networkx")
    for b in list(instanzen(base=7_200_000)) + [FAHRRAD_BOM]:
        g = nx.DiGraph()
        g.add_nodes_from(range(len(b.kids)))
        g.add_edges_from((p, ch) for p, kids in enumerate(b.kids) for ch, _q in kids)
        assert nx.is_directed_acyclic_graph(g)
        erwartet = [0] * len(b.kids)
        for generation, knoten in enumerate(nx.topological_generations(g)):
            for p in knoten:
                erwartet[p] = generation
        assert llc(b) == erwartet
        assert max(llc(b)) == nx.dag_longest_path_length(g)


def test_jede_topologische_reihenfolge_gibt_dasselbe_netto():
    """Satz (folgt aus dem Bau), hier als Identität an 60 Instanzen mit je 5 zufälligen topologischen Reihenfolgen und allen drei Dichten geprüft."""
    for i, b in enumerate(instanzen(base=7_300_000)):
        for dichte in (0.0, 0.5, 1.0):
            bestand = zufalls_bestand(SplitMix64(500 + i), len(b.kids), dichte)
            wahr = netto_fixpunkt(b, 10, bestand)
            for k in range(5):
                o = topo_order(b, SplitMix64(1000 * i + k))
                assert netto_exakt(b, 10, bestand, o) == wahr
                assert netto_in_reihenfolge(b, 10, bestand, o, "verwerfen") == wahr
                assert netto_in_reihenfolge(b, 10, bestand, o, "addieren") == wahr


def baumdenken_rekursiv(b, D, bestand):
    netto = [0] * len(b.kids)

    def gehe(p, m):
        n = max(0, m - bestand[p])
        netto[p] += n
        if n:
            for ch, q in b.kids[p]:
                gehe(ch, q * n)

    gehe(0, D)
    return netto


def test_baumdenken_gegen_zweite_umsetzung_und_nie_mehr_als_wahr():
    abweichend = 0
    for i, b in enumerate(instanzen(base=7_400_000)):
        for dichte in (0.0, 0.5, 1.0):
            bestand = zufalls_bestand(SplitMix64(300 + i), len(b.kids), dichte)
            bd = netto_baumdenken(b, 10, bestand, 10 ** 6)
            assert bd == baumdenken_rekursiv(b, 10, bestand)
            wahr = netto_fixpunkt(b, 10, bestand)
            assert all(x <= y for x, y in zip(bd, wahr))                 # nie mehr als das richtige Netto
            if dichte == 0.0:
                assert bd == wahr                                        # ohne Bestand ist Baumdenken richtig
            abweichend += bd != wahr
    assert abweichend > 0                                                # der Test sieht Abweichungen überhaupt (kein blinder Prüfer)


def test_fehlerfinder_tiefenreihenfolge_wird_am_fahrrad_gefunden():
    b = FAHRRAD_BOM
    o = tiefenreihenfolge(b, "nummer", SplitMix64(0))
    wahr = netto_fixpunkt(b, 10, FAHRRAD_BESTAND)
    assert netto_in_reihenfolge(b, 10, FAHRRAD_BESTAND, o, "verwerfen") != wahr
    assert netto_in_reihenfolge(b, 10, FAHRRAD_BESTAND, o, "addieren") != wahr
    assert netto_baumdenken(b, 10, FAHRRAD_BESTAND, 100) != wahr


def test_zufallsinstanzen_400_ohne_ausnahme():
    """400 Zufallsinstanzen der Experiment-Familien: die Rechnung von unten stimmt mit der Aufzählung überein, wo diese klein bleibt."""
    geprueft = 0
    for i in range(400):
        rng = SplitMix64(8_000_000 + i)
        b = gen_geschichtet(rng, 3 + i % 3, 2 + i % 3, (0.25, 0.5, 1.0, 2.0)[i % 4], (0.0, 0.2, 0.4)[i % 3], cap=14)
        if besuche(b) <= 4000:
            assert len(alle_wege(b)) == besuche(b)
            geprueft += 1
    assert geprueft > 300
