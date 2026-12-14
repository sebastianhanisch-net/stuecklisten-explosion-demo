"""Randfälle, an denen Kernroutinen erfahrungsgemäß brechen (DEMO-PLAYBOOK §12)."""

import pytest

import sle_constants as C
import sle_evaluation as ev
from sle_bestand import zufalls_bestand
from sle_brutto import auffalten, bedarf, besuche, einheiten, wege_je_teil
from sle_generator import gen_baukasten, gen_fest, gen_geschichtet, gen_raute
from sle_llc import llc
from sle_messung import tiefenreihenfolge
from sle_netto import netto_baumdenken, netto_exakt, netto_in_reihenfolge
from sle_rng import SplitMix64
from sle_stat import median
from sle_struktur import Bom, kuerzeste_tiefe, ohne_unerreichbare, topo_order, verknuepfungen

NAMEN = ("A", "B", "C")


def test_ein_teil_nur_das_enderzeugnis():
    b = Bom(kids=((),), level=(0,), names=("A",))
    assert besuche(b) == 1 and einheiten(b) == 1 and wege_je_teil(b) == [1] and llc(b) == [0]
    assert bedarf(b, 7) == [7]
    assert netto_exakt(b, 7, (0,), (0,)) == [7]


def test_genau_zwei_teile():
    b = Bom(kids=(((1, 3),), ()), level=(0, 1), names=("A", "B"))
    assert besuche(b) == 2 and einheiten(b) == 3
    assert bedarf(b, 2) == [2, 6]
    assert netto_exakt(b, 2, (0, 4), (0, 1)) == [2, 2]            # Brutto 6, Bestand 4


def test_bestand_groesser_als_bedarf_gibt_netto_null_und_nichts_nach_unten():
    b = Bom(kids=(((1, 2),), ((2, 1),), ()), level=(0, 1, 2), names=NAMEN)
    assert netto_exakt(b, 10, (0, 100, 0), (0, 1, 2)) == [10, 0, 0]
    assert netto_baumdenken(b, 10, (0, 100, 0), 100) == [10, 0, 0]


def test_bestand_genau_gleich_dem_brutto():
    b = Bom(kids=(((1, 2),), ()), level=(0, 1), names=("A", "B"))
    assert netto_exakt(b, 10, (0, 20), (0, 1)) == [10, 0]         # max(0, 20 - 20) = 0, nicht negativ


def test_enderzeugnis_hat_nie_bestand():
    for dichte in C.DENSITY_OPTIONS:
        for seed in range(20):
            assert zufalls_bestand(SplitMix64(seed), 30, dichte)[0] == 0


@pytest.mark.parametrize("dichte,erwartet", [(0.0, 0), (1.0, 29)])
def test_bestandsdichte_an_den_raendern(dichte, erwartet):
    bestand = zufalls_bestand(SplitMix64(5), 30, dichte)
    assert sum(1 for x in bestand if x > 0) == erwartet
    assert set(bestand) <= {0, *C.BESTAND_GROESSEN}


def test_limit_genau_bei_der_grenze():
    b = gen_raute(3)                                               # 15 Besuche
    assert auffalten(b, 1, 15) is not None and auffalten(b, 1, 14) is None
    assert netto_baumdenken(b, 1, (0,) * len(b.kids), 15) is not None
    assert netto_baumdenken(b, 1, (0,) * len(b.kids), 14) is None


def test_ungueltige_ablaeufe_und_reihenfolgen_werden_abgelehnt(rad):
    b, bestand, D = rad
    with pytest.raises(ValueError):
        netto_in_reihenfolge(b, D, bestand, (0, 1, 2, 3, 4), "baumdenken")
    with pytest.raises(ValueError):
        netto_exakt(b, D, bestand, (0, 4, 3, 2, 1))


def test_fester_faecher_verlangt_s_mindestens_c():
    with pytest.raises(ValueError):
        gen_fest(SplitMix64(1), 5, 4, 4)
    with pytest.raises(ValueError):
        gen_fest(SplitMix64(1), 3, 1, 8)


def test_kleinste_und_groesste_reglerwerte_erzeugen_gueltige_stuecklisten():
    for fam in C.FAMILIEN:
        for c in (C.C_MIN, C.C_MAX):
            for L in (C.L_MIN, C.L_MAX):
                for skip in (C.SKIP_OPTIONS[0], C.SKIP_OPTIONS[-1]):
                    for rho in (C.RHO_OPTIONS[0], C.RHO_OPTIONS[-1]):
                        st = ev.Settings(fam, c, L, C.S_MIN, rho, skip, 0.5, "zufall", 3)
                        b, bestand = ev.bauen(st)
                        assert topo_order(b) is not None and len(bestand) == len(b.kids)
                        assert llc(b)[0] == 0 and min(kuerzeste_tiefe(b)) == 0
                        assert besuche(b) >= len(b.kids) >= 1


def test_unerreichbare_teile_werden_entfernt_und_neu_nummeriert():
    b = ohne_unerreichbare((((2, 1),), ((2, 1),), ()), (0, 1, 2))   # Teil 1 hat keinen Vater
    assert len(b.kids) == 2 and b.kids == (((1, 1),), ())


def test_gleichstand_der_tiefenreihenfolge_nach_nummer_ist_deterministisch_und_zufall_nicht_immer(rad):
    b = rad[0]
    assert tiefenreihenfolge(b, "nummer", SplitMix64(1)) == tiefenreihenfolge(b, "nummer", SplitMix64(2))
    zufall = {tiefenreihenfolge(b, "zufall", SplitMix64(s)) for s in range(30)}
    assert len(zufall) > 1


def test_baukasten_und_geschichtet_haengen_nur_vom_zufalls_seed_ab():
    assert gen_baukasten(SplitMix64(4), 6, 3) == gen_baukasten(SplitMix64(4), 6, 3)
    assert gen_geschichtet(SplitMix64(4), 6, 3, 1.0, 0.2) == gen_geschichtet(SplitMix64(4), 6, 3, 1.0, 0.2)
    assert gen_geschichtet(SplitMix64(4), 6, 3, 1.0, 0.2) != gen_geschichtet(SplitMix64(5), 6, 3, 1.0, 0.2)


def test_median_gerade_und_ungerade_anzahl():
    assert median([3, 1, 2]) == 2 and median([4, 1, 2, 3]) == 2.5


def test_zufallsstueckliste_ohne_waisen_hat_weniger_teile_als_mit_waisen():
    mit = [len(gen_geschichtet(SplitMix64(s), 8, 3, 2.0, 0.0).kids) for s in range(20)]
    ohne = [len(gen_geschichtet(SplitMix64(s), 8, 3, 2.0, 0.0, waisen=False).kids) for s in range(20)]
    assert sum(ohne) < sum(mit)


def test_zeitfunktionen_liefern_positive_dauern_aber_nie_testwerte():
    import sle_zeit as Z

    b = gen_fest(SplitMix64(1), 3, 6, 10)
    assert all(t > 0 for t in Z.zeit_auffalten(b, 10, 2))
    assert all(t > 0 for t in Z.zeit_dag(b, 10, 2, innen=2))
    assert Z.referenz_ebenen(3) == 13 and (3 ** 13 - 1) // 2 <= C.ZEIT_LIMIT < (3 ** 14 - 1) // 2
    assert Z.dauer(0.5) == "500 ms" and Z.dauer(90) == "1,5 min" and Z.dauer(7200) == "2,0 h"
    assert verknuepfungen(b) > 0
