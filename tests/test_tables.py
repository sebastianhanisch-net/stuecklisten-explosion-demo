"""Eingefrorene Messreihen (sle_tables.json): Aufbau, Entscheidungskriterien K1 bis K6 aus tools/sle_make_tables.py, und Neu-Rechnen (Teilmengen; der volle Lauf ist
`python tools/sle_make_tables.py --check`)."""

import pytest

import sle_constants as C
import sle_messung as M
import sle_tables as T


@pytest.fixture(scope="module")
def tab():
    return T.lade()


def test_alle_bloecke_stehen_in_der_datei(tab):
    assert set(tab) == set(T.BLOECKE)


def test_k1_fester_faecher_in_jeder_instanz_die_formel(tab):
    assert len(tab["fest"]) == 48
    for z in tab["fest"]:
        assert z["erwartet"] == (z["c"] ** z["L"] - 1) // (z["c"] - 1)
        assert z["gleich"] == z["n"] == 10


def test_k2_rho_zellen_neun_und_gegenfall(tab):
    f = {(z["c"], z["L"]): z["faktor"] for z in tab["rho"]}
    assert len(f) == 9 and sum(1 for x in f.values() if x <= 2.5) == 2 and sum(1 for x in f.values() if x > 10) == 2
    assert max(f, key=f.get) == (3, 14)
    for z in tab["rho"]:
        assert [r["rho"] for r in z["reihe"]] == list(C.RHO_REIHE)
        assert all(r["n"] == T.N_ZELLE for r in z["reihe"])
        assert z["faktor"] == M.faktor(z["reihe"])


def test_k3_zerlegung_standard_ist_die_rho_zelle_und_alles_abgeschaltet_gibt_faktor_1(tab):
    f = {(z["c"], z["L"]): z["faktor"] for z in tab["rho"]}
    for zelle in ((3, 10), (3, 14)):
        zl = [r for r in tab["zerlegung"] if (r["c"], r["L"]) == zelle]
        assert len(zl) == len(M.VARIANTEN)
        standard = next(r for r in zl if r["variante"] == "Standard")
        assert standard["faktor"] == f[zelle]                               # gleiche Zufalls-Seeds wie der Block rho
        satz = next(r for r in zl if r["variante"].endswith("(Satz: Faktor 1)"))
        assert satz["faktor"] == 1.0 and len(set(satz["median_besuche"])) == 1
        assert next(r for r in zl if r["variante"].startswith("ohne Anhängen vaterloser"))["faktor"] < 0.5 * standard["faktor"]
        breit = next(r for r in zl if r["variante"].startswith("alle Ebenen 60"))
        assert breit["faktor"] < 1.2                                         # rho ohne Wirkung: Faktor nahe 1, aber nicht genau 1 (Zufall)


def test_streuung_hat_fuenf_mengen_und_die_zelle_streut(tab):
    for z in tab["streuung"]:
        assert z["mengen"] == len(z["faktoren"]) == 5 and z["n"] == T.N_ZELLE
    z14 = next(z for z in tab["streuung"] if z["L"] == 14)
    assert max(z14["faktoren"]) > 1.5 * min(z14["faktoren"])


def test_k4_baukasten_identitaet_und_quotient_unter_1(tab):
    assert len(tab["baukasten"]) == 8
    for z in tab["baukasten"]:
        assert z["identitaet"] == z["n"] == 40
        assert z["maximum"] < 1 and z["median"] <= z["maximum"]
    assert max(z["maximum"] for z in tab["baukasten"]) == pytest.approx(0.8140472078295913)


def test_k5_baumdenken_nie_mehr_als_wahr_und_ohne_bestand_nie_abweichend(tab):
    assert len(tab["baumdenken"]) == 32
    for z in tab["baumdenken"]:
        assert z["ueber_wahr"] == 0
        assert z["gerechnet"] + z["zu_gross"] == z["n"] == 60
        if z["dichte"] == 0.0:
            assert z["abweichend"] == 0
    assert sum(z["abweichend"] for z in tab["baumdenken"]) > 1000          # mit Bestand weicht Baumdenken in den meisten Instanzen ab


def test_k6_zufaellige_topologische_reihenfolge_weicht_nie_ab_und_l4_ohne_sprung_ist_sauber(tab):
    zl = tab["reihenfolge"]
    assert len(zl) == 18 + 6
    for z in zl:
        assert z["topo_abweichend"] == 0 and z["topo_geprueft"] == z["n"] == 60
    l4 = [z for z in zl if z["L"] == 4 and z["skip"] == 0.0]
    assert all(z["nicht_topologisch"] == 0 and z["verwerfen"] == 0 and z["addieren"] == 0 for z in l4)
    # Ohne Bestand ist das Netto linear: „addieren“ stimmt in jeder Reihenfolge, „verwerfen“ nicht
    ohne = [z for z in zl if z["dichte"] == 0.0]
    assert len(ohne) == 6 and all(z["addieren"] == 0 for z in ohne)
    assert sum(z["verwerfen"] for z in ohne) > 200
    # Ohne Ebenensprung ist LLC = kürzeste Tiefe: die Tiefenreihenfolge ist topologisch, in jeder Zelle
    assert all(z["nicht_topologisch"] == 0 and z["llc_ne_tiefe"] == 0 for z in zl if z["skip"] == 0.0)


def test_neu_rechnen_fest_baukasten_baumdenken_exakt(tab):
    for name in ("fest", "baukasten", "baumdenken"):
        assert T.gleich(tab[name], T.BLOECKE[name]()), name


def test_neu_rechnen_eine_zelle_von_rho_zerlegung_streuung_reihenfolge(tab):
    z = M.messe_rho(3, 6, C.RHO_REIHE, T.N_ZELLE, 3_200_000)
    assert T.gleich(next(x for x in tab["rho"] if (x["c"], x["L"]) == (3, 6))["reihe"], z)
    zl = M.messe_zerlegung(3, 10, 8, 3_200_000)                             # n = 8: kleinere Instanzmenge, nur der Aufbau wird verglichen
    assert [r["variante"] for r in zl] == [r["variante"] for r in tab["zerlegung"] if r["L"] == 10]
    s = M.faktor(M.messe_rho(3, 10, C.RHO_REIHE, T.N_ZELLE, 5_000_000))
    assert s == pytest.approx(tab["streuung"][0]["faktoren"][0])
    r = M.messe_reihenfolge((5,), (6,), (0.0, 0.05, 0.2), ("nummer",), 60, 3_500_000)
    assert T.gleich([x for x in tab["reihenfolge"] if x["L"] == 6 and x["dichte"] == 0.5 and x["gleichstand"] == "nummer"], r)


def test_gleich_vergleicht_ganzzahlen_exakt_und_gleitkommazahlen_mit_toleranz():
    assert T.gleich({"a": [1, 2.0]}, {"a": [1, 2.0 + 1e-12]})
    assert not T.gleich({"a": 1}, {"a": 2}) and not T.gleich([1], [1, 2]) and not T.gleich({"a": 1}, {"b": 1})
    assert not T.gleich(1.0, 1.001)
