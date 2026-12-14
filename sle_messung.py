"""Messreihen der Experimente (reine Funktionen von Zellenparametern und Zufalls-Seed-Basis; die App rechnet kleine Fassungen live, `sle_tables` friert die großen ein).

Zähleinheiten: Besuche naiv (Vorkommen im aufgefalteten Baum, hier von unten gerechnet, nicht aufgefaltet), Einheiten DAG (Teile + Verknüpfungen), Instanzen
(Zähler und Nenner stehen in jeder Ausgabe). Die Instanz bekommt einen Zufalls-Seed, der Bestand einen eigenen (getrennt). Teilenummern steigen in den Generatoren mit
der Entwurfsebene; der gesonderte Fall „zufälliger Gleichstand“ misst, was ohne diese Ordnung der Nummern geschieht."""

import sle_constants as C
from sle_brutto import besuche, einheiten
from sle_bestand import zufalls_bestand
from sle_generator import gen_baukasten, gen_fest, gen_geschichtet
from sle_llc import llc, reihenfolge_nach_llc
from sle_netto import abweichung, netto_baumdenken, netto_exakt, netto_in_reihenfolge
from sle_rng import SplitMix64
from sle_stat import median
from sle_struktur import anteil_mehrere_vaeter, ist_topologisch, kuerzeste_tiefe, topo_order, verknuepfungen

BESTAND_VERSATZ = 77_000_000  # der Zufalls-Seed des Bestands liegt abseits der Zufalls-Seeds der Instanzen
OBEN_BIS_EBENE = 2            # „obere Ebenen“ der Zerlegung: Entwurfsebenen 0 bis 2


def faecher_tatsaechlich(b) -> float:
    """Mittlere Zahl Kinder je Teil mit Kindern (tatsächlicher Fächer)."""
    nichtblatt = sum(1 for k in b.kids if k)
    return verknuepfungen(b) / nichtblatt if nichtblatt else 0.0


def faecher_ebenen(b, bis=OBEN_BIS_EBENE) -> list:
    """Mittlere Zahl Kinder der Teile mit Kindern, je Entwurfsebene 0 bis `bis` (None, wenn die Ebene kein Teil mit Kindern hat): der Fächer der oberen Ebenen
    vervielfacht alles darunter."""
    res = []
    for l in range(bis + 1):
        ps = [p for p in range(len(b.kids)) if b.level[p] == l and b.kids[p]]
        res.append(sum(len(b.kids[p]) for p in ps) / len(ps) if ps else None)
    return res


def _mittel_je_ebene(listen) -> list:
    """Mittel über Instanzen, je Ebene; Instanzen ohne Wert in dieser Ebene zählen nicht mit."""
    res = []
    for l in range(len(listen[0])):
        xs = [x[l] for x in listen if x[l] is not None]
        res.append(sum(xs) / len(xs) if xs else None)
    return res


# --------------------------------------------------------------------------------------------------------------- Satz: fester Fächer
def messe_fest(cs, Ls, n, base):
    """Fester Fächer: je (c, L, s) n Instanzen; Besuche müssen (c^L - 1)/(c - 1) sein (Satz, folgt aus der Konstruktion: hier wird der Generator geprüft, nicht eine Stückliste).
    Zeilen: c, L, s, erwartet, Instanzen, davon gleich, Median Einheiten DAG."""
    zeilen = []
    for c in cs:
        for L in Ls:
            erwartet = (c ** L - 1) // (c - 1)
            for s in sorted({c, 10, 30, 60}):
                gleich, einh = 0, []
                for i in range(n):
                    b = gen_fest(SplitMix64(base + 1000 * c + 100 * L + 10 * s + i), c, L, s)
                    gleich += besuche(b) == erwartet
                    einh.append(einheiten(b))
                zeilen.append({"c": c, "L": L, "s": s, "erwartet": erwartet, "n": n, "gleich": gleich, "einheiten": median(einh)})
    return zeilen


# --------------------------------------------------------------------------------------------------------------- Faktor über rho
def messe_rho(c, L, rhos, n, base, skip=C.SKIP_MESS, **gen):
    """Geschichtet, n Instanzen je rho (gleiche Zufalls-Seeds über alle Varianten `gen`: faecher, pbuy, breite, waisen). Je rho: Median der Besuche, Median Einheiten DAG,
    mittlerer tatsächlicher Fächer, mittlerer Anteil Teile mit mehreren Vätern."""
    reihe = []
    for ri, rho in enumerate(rhos):
        vis, einh, fan, mv, oben = [], [], [], [], []
        for i in range(n):
            b = gen_geschichtet(SplitMix64(base + 100_000 * c + 10_000 * L + 1000 * ri + i), L, c, rho, skip, **gen)
            vis.append(besuche(b))
            einh.append(einheiten(b))
            fan.append(faecher_tatsaechlich(b))
            mv.append(anteil_mehrere_vaeter(b))
            oben.append(faecher_ebenen(b))
        reihe.append({"rho": rho, "n": n, "median_besuche": median(vis), "median_einheiten": median(einh), "faecher": sum(fan) / n, "faecher_ebenen": _mittel_je_ebene(oben),
                      "mehrvater": sum(mv) / n})
    return reihe


def faktor(reihe) -> float:
    """Größter durch kleinsten Median der Besuche über die Reihe."""
    meds = [r["median_besuche"] for r in reihe]
    return max(meds) / min(meds)


VARIANTEN = (
    ("Standard", {}),
    ("ohne Zukauf", {"pbuy": 0.0}),
    ("ohne Ebenensprung", {"skip": 0.0}),
    ("fester Fächer c statt 1 bis 2c-1", {"faecher": "fest"}),
    ("ohne Zukauf, fester Fächer", {"pbuy": 0.0, "faecher": "fest"}),
    ("ohne Zukauf, Ebenensprung, ohne Streuung des Fächers", {"pbuy": 0.0, "skip": 0.0, "faecher": "fest"}),
    ("ohne Anhängen vaterloser Teile", {"waisen": False}),
    ("ohne Anhängen, Zukauf, Ebenensprung und Streuung (Satz: Faktor 1)", {"waisen": False, "pbuy": 0.0, "skip": 0.0, "faecher": "fest"}),
    ("alle Ebenen 60 Teile breit (rho ohne Wirkung)", {"breite": C.CAP}),
)


def messe_zerlegung(c, L, n, base, rhos=C.RHO_REIHE):
    """Zerlegung des Faktors über rho durch Abschalten je einer Eigenschaft des Generators (gleiche Zufalls-Seeds je Variante). Zeilen: Name, Faktor, Medianreihe der Besuche."""
    zeilen = []
    for name, opt in VARIANTEN:
        opt = dict(opt)
        skip = opt.pop("skip", C.SKIP_MESS)
        reihe = messe_rho(c, L, rhos, n, base, skip=skip, **opt)
        zeilen.append({"variante": name, "c": c, "L": L, "n": n, "faktor": faktor(reihe), "median_besuche": [r["median_besuche"] for r in reihe],
                       "faecher": [r["faecher"] for r in reihe], "faecher_ebenen": [r["faecher_ebenen"] for r in reihe]})
    return zeilen


# --------------------------------------------------------------------------------------------------------------- Baukasten
def messe_baukasten(cs, Ls, n, base):
    """Baukasten (nur Normteile geteilt): Besuche ÷ Einheiten (Median, Maximum) je Zelle; dazu die Identität Besuche = Verknüpfungen + 1 je Instanz (Satz) und die
    Zahl der Instanzen, in denen sie gilt."""
    zeilen = []
    for c in cs:
        for L in Ls:
            quot, mv, ident = [], [], 0
            for i in range(n):
                b = gen_baukasten(SplitMix64(base + 10_000 * c + 100 * L + i), L, c)
                quot.append(besuche(b) / einheiten(b))
                mv.append(anteil_mehrere_vaeter(b))
                ident += besuche(b) == verknuepfungen(b) + 1
            zeilen.append({"c": c, "L": L, "n": n, "median": median(quot), "maximum": max(quot), "mehrvater": sum(mv) / n, "identitaet": ident})
    return zeilen


# --------------------------------------------------------------------------------------------------------------- Baumdenken
def messe_baumdenken(cs, Ls, skips, dichten, n, base, rho=1.0, limit=C.BAUMDENKEN_LIMIT):
    """Baumdenken gegen das Netto im DAG, je Zelle (c, L, Sprung, Dichte): Instanzen mit Abweichung, gerechnete Instanzen (aufgefalteter Baum höchstens `limit` Besuche),
    zu große Instanzen, Median der relativen Abweichung über die abweichenden, Zahl der Instanzen mit mehr Netto als die Wahrheit (muss 0 sein)."""
    zeilen = []
    for c in cs:
        for L in Ls:
            for si, sk in enumerate(skips):
                for di, d in enumerate(dichten):
                    abw, gerechnet, zugross, ueber, devs = 0, 0, 0, 0, []
                    for i in range(n):
                        zs = base + 1_000_000 * c + 10_000 * L + 1000 * si + i
                        b = gen_geschichtet(SplitMix64(zs), L, c, rho, sk)
                        if besuche(b) > limit:
                            zugross += 1
                            continue
                        bestand = zufalls_bestand(SplitMix64(zs + BESTAND_VERSATZ + di), len(b.kids), d)
                        wahr = netto_exakt(b, C.BEDARF, bestand, reihenfolge_nach_llc(b))
                        nb = netto_baumdenken(b, C.BEDARF, bestand, limit)
                        gerechnet += 1
                        if nb != wahr:
                            abw += 1
                            devs.append(abweichung(nb, wahr))
                        ueber += any(x > y for x, y in zip(nb, wahr))
                    zeilen.append({"c": c, "L": L, "skip": sk, "dichte": d, "n": n, "gerechnet": gerechnet, "zu_gross": zugross, "abweichend": abw,
                                   "median_abweichung": median(devs) if devs else 0.0, "ueber_wahr": ueber})
    return zeilen


# --------------------------------------------------------------------------------------------------------------- Reihenfolge
def tiefenreihenfolge(b, gleichstand, rng):
    """Teile nach kürzester Tiefe; Gleichstand nach Teilenummer ("nummer") oder zufällig ("zufall"; Schlüssel aus `rng`)."""
    tiefe = kuerzeste_tiefe(b)
    schluessel = list(range(len(b.kids))) if gleichstand == "nummer" else [rng.next_u64() for _ in range(len(b.kids))]
    return tuple(sorted(range(len(b.kids)), key=lambda p: (tiefe[p], schluessel[p])))


def messe_reihenfolge(cs, Ls, skips, gleichstaende, n, base, dichte=0.5, rho=1.0):
    """Netten in der Tiefenreihenfolge (kürzeste Tiefe) statt in topologischer Reihenfolge, je Zelle: Instanzen mit Low-Level-Code ≠ kürzeste Tiefe, mit nicht topologischer
    Tiefenreihenfolge, mit abweichendem Netto bei „verwerfen“ und bei „ungenettet addieren“ (Median der relativen Abweichung über die abweichenden). Dazu die Probe: eine zufällige
    topologische Reihenfolge gibt in allen Instanzen dasselbe Netto (Zahl der geprüften und der abweichenden Instanzen). Das Enderzeugnis hat keinen Bestand."""
    zeilen = []
    for c in cs:
        for L in Ls:
            for si, sk in enumerate(skips):
                for gs in gleichstaende:
                    llc_ne, nicht_topo, verw, add, dv, da, topo_geprueft, topo_abw = 0, 0, 0, 0, [], [], 0, 0
                    for i in range(n):
                        zs = base + 1_000_000 * c + 10_000 * L + 1000 * si + i
                        b = gen_geschichtet(SplitMix64(zs), L, c, rho, sk)
                        code = llc(b)
                        tiefe = kuerzeste_tiefe(b)
                        llc_ne += any(x != y for x, y in zip(code, tiefe))
                        o_llc = reihenfolge_nach_llc(b, code)
                        o_tiefe = tiefenreihenfolge(b, gs, SplitMix64(zs + 555))
                        bestand = zufalls_bestand(SplitMix64(zs + BESTAND_VERSATZ), len(b.kids), dichte)
                        wahr = netto_exakt(b, C.BEDARF, bestand, o_llc)
                        nicht_topo += not ist_topologisch(b, o_tiefe)
                        nv = netto_in_reihenfolge(b, C.BEDARF, bestand, o_tiefe, "verwerfen")
                        na = netto_in_reihenfolge(b, C.BEDARF, bestand, o_tiefe, "addieren")
                        if nv != wahr:
                            verw += 1
                            dv.append(abweichung(nv, wahr))
                        if na != wahr:
                            add += 1
                            da.append(abweichung(na, wahr))
                        o_zufall = topo_order(b, SplitMix64(zs + 999))
                        topo_geprueft += 1
                        topo_abw += netto_exakt(b, C.BEDARF, bestand, o_zufall) != wahr
                    zeilen.append({"c": c, "L": L, "skip": sk, "gleichstand": gs, "dichte": dichte, "n": n, "llc_ne_tiefe": llc_ne, "nicht_topologisch": nicht_topo,
                                   "verwerfen": verw, "addieren": add, "median_verwerfen": median(dv) if dv else 0.0, "median_addieren": median(da) if da else 0.0,
                                   "topo_geprueft": topo_geprueft, "topo_abweichend": topo_abw})
    return zeilen
