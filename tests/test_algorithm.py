"""Handwerte (DEMO-PLAYBOOK §1b): jede Einheit an einer Mini-Instanz, deren Ergebnis von Hand gerechnet ist.

Das Fahrrad: 0 Fahrrad, 1 Gabel, 2 Laufrad, 3 Halter, 4 Schraube. Fahrrad = 1 Gabel + 1 Laufrad + 2 Schrauben; Gabel = 2 Halter; Laufrad = 1 Schraube; Halter = 3 Schrauben.
Bedarf 10, Bestand Halter 4 und Schraube 35. Von Hand:
  Wege: Fahrrad 1, Gabel 1, Laufrad 1, Halter 1, Schraube 3 (direkt, über das Laufrad, über Gabel und Halter); Besuche 1 + 1 + 1 + 1 + 3 = 7; Einheiten 5 Teile + 6 Verknüpfungen = 11.
  Brutto: Gabel 10, Laufrad 10, Halter 2 * 10 = 20, Schraube 2 * 10 + 10 + 3 * 20 = 90. Netto: Halter 20 - 4 = 16, Schraube (20 + 10 + 3 * 16) - 35 = 78 - 35 = 43.
  Low-Level-Code: Schraube 3 (Fahrrad - Gabel - Halter - Schraube), kürzeste Tiefe 1."""

import itertools

import pytest

import sle_constants as C
from sle_brutto import auffalten, bedarf, besuche, einheiten, wege_je_teil
from sle_generator import gen_baukasten, gen_fest, gen_geschichtet, gen_raute
from sle_llc import llc, reihenfolge_nach_llc
from sle_messung import tiefenreihenfolge
from sle_netto import abweichung, netto_baumdenken, netto_exakt, netto_in_reihenfolge, unterdeckung
from sle_rng import SplitMix64
from sle_struktur import Bom, anteil_mehrere_vaeter, ist_kreisfrei, ist_topologisch, kuerzeste_tiefe, topo_order, vaeter, verknuepfungen

NAMEN5 = ("A", "B", "C", "D", "E")


def test_h1_besuche_und_einheiten(rad):
    b, _bestand, _D = rad
    assert besuche(b) == 7
    assert einheiten(b) == 11 and len(b.kids) == 5 and verknuepfungen(b) == 6
    assert wege_je_teil(b) == [1, 1, 1, 1, 3]
    assert sum(wege_je_teil(b)) == besuche(b)


def test_h1_auffalten_wirklich_ausgefuehrt(rad):
    b, _bestand, D = rad
    zahl, g = auffalten(b, D, 100)
    assert zahl == 7 and g == [10, 10, 10, 20, 90]
    assert auffalten(b, D, 6) is None  # Limit unterschritten: kein Ergebnis statt eines falschen


def test_h1_brutto_und_netto(rad):
    b, bestand, D = rad
    assert bedarf(b, D) == [10, 10, 10, 20, 90]
    assert netto_exakt(b, D, bestand, reihenfolge_nach_llc(b)) == [10, 10, 10, 16, 43]


def test_h1_low_level_code_und_tiefe(rad):
    b, _bestand, _D = rad
    assert llc(b) == [0, 1, 1, 2, 3]
    assert kuerzeste_tiefe(b) == [0, 1, 1, 2, 1]
    assert reihenfolge_nach_llc(b) == (0, 1, 2, 3, 4)


def test_h1_die_drei_falschen_ablaeufe_in_tiefenreihenfolge(rad):
    b, bestand, D = rad
    o = tiefenreihenfolge(b, "nummer", SplitMix64(0))
    assert o == (0, 1, 2, 4, 3) and not ist_topologisch(b, o)  # Schraube (Tiefe 1) vor dem Halter (Tiefe 2)
    assert netto_in_reihenfolge(b, D, bestand, o, "verwerfen")[4] == 0     # Schraube: 20 + 10 = 30 Brutto, minus Bestand 35: 0; der Bedarf über den Halter (48) geht verloren
    assert netto_in_reihenfolge(b, D, bestand, o, "addieren")[4] == 48     # der späte Bedarf wird ungenettet addiert
    assert netto_baumdenken(b, D, bestand, 100)[4] == 13                   # Wege: direkt max(0, 20 - 35) = 0, Laufrad max(0, 10 - 35) = 0, Halter 3 * 16 = 48 - 35 = 13


def test_h1_alle_120_reihenfolgen(rad):
    """Genau 3 der 120 Reihenfolgen sind topologisch (die Schraube kommt zuletzt, davor Gabel vor Halter und das Laufrad irgendwo); verwerfen ist genau dort richtig."""
    b, bestand, D = rad
    wahr = netto_exakt(b, D, bestand, reihenfolge_nach_llc(b))
    topo = verwerfen_ok = addieren_ok = 0
    for o in itertools.permutations(range(5)):
        t = ist_topologisch(b, o)
        topo += t
        nv = netto_in_reihenfolge(b, D, bestand, o, "verwerfen")
        na = netto_in_reihenfolge(b, D, bestand, o, "addieren")
        verwerfen_ok += nv == wahr
        addieren_ok += na == wahr
        if t:
            assert nv == wahr and na == wahr
            assert netto_exakt(b, D, bestand, o) == wahr
        else:
            with pytest.raises(ValueError):
                netto_exakt(b, D, bestand, o)
    assert topo == 3
    assert verwerfen_ok == 3          # verwerfen ist nur in den topologischen Reihenfolgen richtig (am Fahrrad)
    assert addieren_ok == 10          # addieren stimmt zufällig auch in 7 nicht topologischen Reihenfolgen (Zählung, steht im README)


def test_kette_mit_menge_2_hat_wenige_besuche_aber_viel_bedarf():
    """A - B - C - D - E, jede Verknüpfung mit Menge 2, Bedarf 1: 5 Besuche, aber 2^4 = 16 Stück am Ende (die Menge vervielfacht den Bedarf, nicht die Besuche)."""
    b = Bom(kids=(((1, 2),), ((2, 2),), ((3, 2),), ((4, 2),), ()), level=(0, 1, 2, 3, 4), names=NAMEN5)
    assert besuche(b) == 5 and wege_je_teil(b) == [1, 1, 1, 1, 1]
    assert bedarf(b, 1) == [1, 2, 4, 8, 16]
    assert auffalten(b, 1, 100) == (5, [1, 2, 4, 8, 16])


@pytest.mark.parametrize("s", [4, 7, 20])
def test_fester_faecher_c3_l5_hat_121_besuche_fuer_jedes_s(s):
    """(3^5 - 1)/(3 - 1) = 121, egal wie viele Teile jede Ebene hat; die Einheiten wachsen mit s (Satz, folgt aus dem Bau)."""
    einh = []
    for seed in range(40):
        b = gen_fest(SplitMix64(seed), 3, 5, s)
        assert besuche(b) == 121
        einh.append(einheiten(b))
    assert max(einh) <= 1 + 4 * s + 3 * (1 + 3 * s)   # Teile höchstens 1 + 4s, Verknüpfungen 3 je Teil in Ebene 0 bis 3


def test_fester_faecher_einheiten_wachsen_mit_s():
    mittel = {s: sum(einheiten(gen_fest(SplitMix64(i), 3, 5, s)) for i in range(40)) / 40 for s in (4, 7, 20)}
    assert mittel[4] < mittel[7] < mittel[20]


def test_geschichtet_fester_faecher_bei_schmaler_ebene_hat_c_kinder():
    """Regression: bei Ebenenbreite c brach die Ziehung nach 10 c Versuchen ab und ließ ein Teil mit weniger als c Kindern zurück (Zufalls-Seed 105514, c = 3, rho = 0,25:
    26245 statt 29524 Besuche). Mit faecher="fest" und ohne Zukauf, Sprung und Waisen gilt der Satz (c^L - 1)/(c - 1)."""
    b = gen_geschichtet(SplitMix64(105514), 10, 3, 0.25, 0.0, pbuy=0.0, faecher="fest", waisen=False)
    assert besuche(b) == (3**10 - 1) // 2 == 29524
    assert all(len(k) in (0, 3) for k in b.kids)
    for seed in range(300):
        b = gen_geschichtet(SplitMix64(seed), 6, 3, 0.25, 0.0, pbuy=0.0, faecher="fest", waisen=False)
        assert besuche(b) == (3**6 - 1) // 2


def test_geschichtet_fester_faecher_endet_auch_wenn_die_ebene_schmaler_als_c_ist():
    """breite = 2 bei c = 3: es gibt nur 2 mögliche Kinder, die Ziehung darf nicht endlos laufen (Ebene mit Ebenensprung: 2 + 2 Kandidaten)."""
    b = gen_geschichtet(SplitMix64(3), 5, 3, 1.0, 0.0, faecher="fest", breite=2, waisen=False)
    assert max(len(k) for k in b.kids) == 2
    b = gen_geschichtet(SplitMix64(3), 5, 3, 1.0, 0.5, faecher="fest", breite=2, waisen=False)
    assert max(len(k) for k in b.kids) <= 3


@pytest.mark.parametrize("k", range(1, 13))
def test_raute_formeln(k):
    b = gen_raute(k)
    assert besuche(b) == 2 ** (k + 1) - 1
    assert einheiten(b) == 6 * k - 1 and len(b.kids) == 2 * k + 1 and verknuepfungen(b) == 4 * k - 2
    assert bedarf(b, 1)[-1] == 2 ** (2 * k - 1)  # jedes Teil der letzten Ebene: Brutto 2^(2k-1) bei Bedarf 1


def test_raute_k30_von_unten_gerechnet():
    """2^31 - 1 Besuche wären nie aufzufalten; der Merkzettel rechnet sie in 179 Einheiten (6 * 30 - 1)."""
    b = gen_raute(30)
    assert besuche(b) == 2 ** 31 - 1
    assert einheiten(b) == 179
    assert auffalten(b, 1, C.UNFOLD_LIMIT) is None


@pytest.mark.parametrize("seed", range(40))
def test_baukasten_besuche_sind_verknuepfungen_plus_eins(seed):
    """Nur Blätter geteilt: jede Verknüpfung auf ein Blatt gibt genau einen Weg, jede auf eine Baugruppe einen Baumzweig; deshalb Besuche = Verknüpfungen + 1 < Einheiten (Satz)."""
    b = gen_baukasten(SplitMix64(seed), 6, 3)
    assert besuche(b) == verknuepfungen(b) + 1
    assert besuche(b) < einheiten(b)
    assert anteil_mehrere_vaeter(b) >= 0


def test_baukasten_handinstanz():
    """Zwei Baugruppen A, B (Kinder der Wurzel), beide verwenden die Normteile N und M: 1 + 2 + 4 Besuche = 7, 5 Teile + 6 Verknüpfungen = 11 Einheiten."""
    b = Bom(kids=(((1, 1), (2, 1)), ((3, 1), (4, 1)), ((3, 2), (4, 1)), (), ()), level=(0, 1, 1, 2, 2), names=NAMEN5)
    assert besuche(b) == 7 == verknuepfungen(b) + 1 and einheiten(b) == 11
    assert [len(v) for v in vaeter(b)] == [0, 1, 1, 2, 2]


def test_kreis_wird_erkannt(rad):
    kreis = Bom(kids=(((1, 1),), ((2, 1),), ((0, 1),)), level=(0, 1, 2), names=("A", "B", "C"))
    assert topo_order(kreis) is None and not ist_kreisfrei(kreis)
    with pytest.raises(ValueError):
        llc(kreis)
    with pytest.raises(ValueError):
        besuche(kreis)
    assert ist_kreisfrei(rad[0])
    nx = pytest.importorskip("networkx")
    g = nx.DiGraph([(0, 1), (1, 2), (2, 0)])
    assert not nx.is_directed_acyclic_graph(g)


def test_abweichung_und_unterdeckung():
    assert abweichung([1, 2, 3], [1, 2, 3]) == 0
    assert abweichung([0, 4], [2, 2]) == pytest.approx(1.0)          # |0 - 2| + |4 - 2| = 4 von 4
    assert unterdeckung([0, 4], [2, 2]) == pytest.approx(0.5)        # nur die Unterdeckung zählt: 2 von 4
    assert abweichung([1], [0]) == 0.0                               # Summe 0: definiert, keine Division durch 0
