"""Kennzahlen und Verdikte. Jedes Verdikt ist eine reine Funktion `verdict_*(...) -> (Art, Text)` auf Zahlen und Zeilen (nicht auf Zufalls-Seeds); die App ruft `getattr(st, Art)(Text)`.

Zähleinheiten, in jedem Text benannt: Besuche naiv (Vorkommen im aufgefalteten Baum), Einheiten DAG (Teile + Verknüpfungen), Instanzen (Zähler und Nenner), Stück
(Bruttobedarf, Netto). Alle Stücklisten sind erfunden."""

from dataclasses import dataclass

import sle_constants as C
from sle_bestand import zufalls_bestand
from sle_brutto import auffalten, bedarf, besuche, einheiten, wege_je_teil
from sle_generator import FAHRRAD_BEDARF, fahrrad, gen_baukasten, gen_fest, gen_geschichtet, gen_raute
from sle_llc import llc, reihenfolge_nach_llc
from sle_messung import BESTAND_VERSATZ, faktor, messe_rho, tiefenreihenfolge
from sle_netto import abweichung, netto_baumdenken, netto_exakt, netto_in_reihenfolge, unterdeckung
from sle_rng import SplitMix64
from sle_stat import median
from sle_struktur import anteil_mehrere_vaeter, ist_topologisch, topo_order, verknuepfungen


# --------------------------------------------------------------------------------------------------------------- Schreibweisen (deutsche Zahlen)
def komma(x: float, stellen: int = 2) -> str:
    return f"{x:.{stellen}f}".replace(".", ",")


def ganz(n: int) -> str:
    """Ganze Zahl mit Punkt als Tausendertrenner."""
    return f"{n:,}".replace(",", ".")


def gross(n: int) -> str:
    """Ganze Zahl; ab 10^12 als Mantisse mal Zehnerpotenz (der Wert bleibt eine Python-Ganzzahl, nur die Anzeige rundet)."""
    s = str(n)
    if len(s) <= 12:
        return ganz(n)
    return f"{s[0]},{s[1:3]} · 10^{len(s) - 1}"


def prozent(x: float, stellen: int = 1) -> str:
    return komma(100 * x, stellen) + " %"


# --------------------------------------------------------------------------------------------------------------- Instanz und Auswertung
@dataclass(frozen=True)
class Settings:
    familie: str = C.DEFAULT_FAMILIE
    c: int = C.DEFAULT_C
    L: int = C.DEFAULT_L
    s: int = C.DEFAULT_S
    rho: float = C.DEFAULT_RHO
    skip: float = C.DEFAULT_SKIP
    density: float = C.DEFAULT_DENSITY
    gleichstand: str = C.DEFAULT_GLEICHSTAND
    seed: int = C.DEFAULT_SEED


def bauen(st):
    """(Stückliste, Bestand) für die Einstellungen; das Fahrrad ist fest, die übrigen Familien ziehen aus dem Zufalls-Seed (Instanz und Bestand getrennt)."""
    if st.familie == C.FAHRRAD:
        return fahrrad()
    rng = SplitMix64(st.seed)
    if st.familie == C.FEST:
        b = gen_fest(rng, st.c, st.L, max(st.s, st.c))
    elif st.familie == C.GESCHICHTET:
        b = gen_geschichtet(rng, st.L, st.c, st.rho, st.skip)
    elif st.familie == C.BAUKASTEN:
        b = gen_baukasten(rng, st.L, st.c)
    elif st.familie == C.RAUTE:
        b = gen_raute(st.L)
    else:
        raise ValueError(st.familie)
    return b, zufalls_bestand(SplitMix64(st.seed + BESTAND_VERSATZ), len(b.kids), st.density)


@dataclass(frozen=True)
class Analyse:
    settings: Settings
    bom: object
    bestand: tuple
    order: tuple
    code: list
    wege: list
    brutto: list
    teile: int
    links: int
    einheiten: int
    besuche: int
    ausgefuehrt: bool
    anteil_mv: float


def analyse(st) -> Analyse:
    b, bestand = bauen(st)
    order = topo_order(b)
    code = llc(b, order)
    v = besuche(b, order)
    ausgefuehrt = False
    if v <= C.UNFOLD_LIMIT:
        ergebnis = auffalten(b, FAHRRAD_BEDARF if st.familie == C.FAHRRAD else C.BEDARF, C.UNFOLD_LIMIT)
        ausgefuehrt = ergebnis is not None and ergebnis[0] == v
        if not ausgefuehrt:
            raise AssertionError("Auffalten und Rechnung von unten geben verschiedene Besuche")
    return Analyse(st, b, bestand, order, code, wege_je_teil(b, order), bedarf(b, C.BEDARF, order), len(b.kids), verknuepfungen(b), einheiten(b), v, ausgefuehrt,
                   anteil_mehrere_vaeter(b))


def bedarf_von(st) -> int:
    return FAHRRAD_BEDARF if st.familie == C.FAHRRAD else C.BEDARF


def wahres_netto(a: Analyse) -> list:
    return netto_exakt(a.bom, bedarf_von(a.settings), a.bestand, reihenfolge_nach_llc(a.bom, a.code))


def baumdenken_netto(a: Analyse):
    """Baumdenken (ausgeführt) oder None, wenn der aufgefaltete Baum mehr als BAUMDENKEN_LIMIT Besuche hat."""
    if a.besuche > C.BAUMDENKEN_LIMIT:
        return None
    return netto_baumdenken(a.bom, bedarf_von(a.settings), a.bestand, C.BAUMDENKEN_LIMIT)


def reihenfolgen(a: Analyse) -> list:
    """Drei Reihenfolgen für Experiment 4: Zeilen (Name, Reihenfolge, topologisch?, Abweichung verwerfen, Abweichung addieren) gegen das richtige Netto."""
    b, D, bestand = a.bom, bedarf_von(a.settings), a.bestand
    wahr = wahres_netto(a)
    s = a.settings
    kandidaten = (
        ("Low-Level-Code", reihenfolge_nach_llc(b, a.code)),
        ("zufällig topologisch", topo_order(b, SplitMix64(s.seed + 999))),
        (f"Tiefenreihenfolge (Gleichstand {C.GLEICHSTAND_NAME[s.gleichstand]})", tiefenreihenfolge(b, s.gleichstand, SplitMix64(s.seed + 555))),
    )
    zeilen = []
    for name, o in kandidaten:
        nv = netto_in_reihenfolge(b, D, bestand, o, "verwerfen")
        na = netto_in_reihenfolge(b, D, bestand, o, "addieren")
        zeilen.append({"name": name, "reihenfolge": o, "topologisch": ist_topologisch(b, o), "verwerfen": abweichung(nv, wahr), "addieren": abweichung(na, wahr),
                       "netto_verwerfen": nv, "netto_addieren": na})
    return zeilen


def messe_baumdenken_live(st, n=C.N_LIVE):
    """Live-Nachmessung für die Familie der Einstellungen: n Instanzen (Zufalls-Seeds ab dem Seed der Einstellung), Baumdenken gegen DAG-Netto. Zeile wie in sle_messung."""
    gerechnet = zu_gross = abw = ueber = 0
    devs = []
    for i in range(n):
        s2 = Settings(st.familie if st.familie != C.FAHRRAD else C.GESCHICHTET, st.c, st.L, st.s, st.rho, st.skip, st.density, st.gleichstand, st.seed + 1 + i)
        b, bestand = bauen(s2)
        if besuche(b) > C.BAUMDENKEN_LIMIT:
            zu_gross += 1
            continue
        wahr = netto_exakt(b, C.BEDARF, bestand, reihenfolge_nach_llc(b))
        nb = netto_baumdenken(b, C.BEDARF, bestand, C.BAUMDENKEN_LIMIT)
        gerechnet += 1
        if nb != wahr:
            abw += 1
            devs.append(abweichung(nb, wahr))
        ueber += any(x > y for x, y in zip(nb, wahr))
    return {"n": n, "gerechnet": gerechnet, "zu_gross": zu_gross, "abweichend": abw, "median_abweichung": median(devs) if devs else 0.0, "ueber_wahr": ueber}


def messe_rho_live(c, L, seed, n=C.N_LIVE):
    """Faktor über rho für (c, L) mit n Instanzen je rho (geschichtet, Ebenensprung SKIP_MESS)."""
    reihe = messe_rho(c, L, C.RHO_REIHE, n, 1_000_000 + 1000 * seed)
    return reihe, faktor(reihe)


# --------------------------------------------------------------------------------------------------------------- Verdikte
def verdict_explosion(familie, teile, links, besuche_, einheiten_, ausgefuehrt, max_wege, teil_name):
    """Experiment 1: Baum oder DAG? Zähler Besuche naiv, Nenner Einheiten DAG."""
    q = besuche_ / einheiten_
    wie = "aufgefaltet und gezählt" if ausgefuehrt else "von unten gerechnet (nicht aufgefaltet)"
    kopf = f"Besuche naiv {ganz(besuche_)} ({wie}) gegen Einheiten DAG {ganz(einheiten_)} ({teile} Teile + {links} Verknüpfungen); Besuche ÷ Einheiten = {komma(q)}."
    mehr = f" Meistbesuchtes Teil: {teil_name} mit {ganz(max_wege)} Wegen."
    if q < 1:
        satz = ""
        if familie == C.BAUKASTEN:
            satz = " Beim Baukasten gilt das als Satz: sind nur Blätter geteilt, ist Besuche = Verknüpfungen + 1, also immer unter Teile + Verknüpfungen."
        return "info", "Keine Explosion. " + kopf + mehr + satz
    if q < 10:
        return "info", f"Der Baum ist {komma(q, 1)}-mal so groß wie der DAG-Durchlauf. " + kopf + mehr
    return "warning", f"Explosion: Auffalten besucht {komma(q, 0) if q < 1e6 else gross(int(q))}-mal so viele Einheiten, wie der DAG-Durchlauf braucht. " + kopf + mehr


def verdict_fest(zeilen):
    """Satz „fester Fächer“ (Experiment 2): Zeilen von sle_messung.messe_fest."""
    n = sum(z["n"] for z in zeilen)
    gleich = sum(z["gleich"] for z in zeilen)
    if gleich == n:
        return "success", (f"Fester Fächer: Besuche naiv = (c^L − 1)/(c − 1) in {gleich} von {n} Instanzen ({len(zeilen)} Zellen aus c, L und Teilen je Ebene s), gleich bei jedem s. "
                           "Das ist ein Satz (jedes Teil hat c Kinder, jede Ebene c-mal so viele Wege), hier als Prüfung des Generators: die Einheiten DAG wachsen mit s, die Besuche nicht.")
    return "error", f"Fester Fächer: nur {gleich} von {n} Instanzen haben die Besuche (c^L − 1)/(c − 1): Generator oder Zählung falsch."


def verdict_rho(zellen, gegenfall=(3, 14)):
    """Experiment 2: Faktor größter durch kleinster Median der Besuche über rho je Zelle (c, L), geschichteter Zufallsgenerator. Mit Vorbehalt zur Ursache."""
    fak = {(z["c"], z["L"]): z["faktor"] for z in zellen}
    klein = sorted(k for k, f in fak.items() if f <= 2.5)
    gross_ = sorted(k for k, f in fak.items() if f > 10)
    n_inst = zellen[0]["reihe"][0]["n"]
    lo, hi = min(fak.values()), max(fak.values())
    text = (f"Geschichtet (Median über {n_inst} Instanzen je rho): der Faktor größter ÷ kleinster Median der Besuche über rho = 2; 1; 0,5; 0,25 liegt je nach (c, L) zwischen "
            f"{komma(lo, 1)} und {komma(hi, 1)}; höchstens 2,5 in {len(klein)} von {len(fak)} Zellen, über 10 in {len(gross_)}")
    if gegenfall in fak:
        text += f" (c = {gegenfall[0]}, L = {gegenfall[1]}: {komma(fak[gegenfall], 1)})"
    text += (". Beim festen Fächer hängen die Besuche nicht an den Teilen je Ebene (Satz); bei diesen Zufallsstücklisten hängen sie je nach (c, L) mehr oder weniger an rho. "
             "Das ist eine Eigenschaft des Generators, kein Befund über echte Stücklisten.")
    return "warning" if gross_ else "info", text


def verdict_zerlegung(zeilen, c=3, L=14):
    """Experiment 2: Zerlegung des Faktors durch Abschalten je einer Eigenschaft des Generators; Zeilen von messe_zerlegung für (c, L)."""
    z = [r for r in zeilen if r["c"] == c and r["L"] == L]
    basis = next(r for r in z if r["variante"] == "Standard")
    satz = next(r for r in z if r["variante"].endswith("(Satz: Faktor 1)"))
    ohne = {r["variante"]: r for r in z}
    waisen = ohne["ohne Anhängen vaterloser Teile"]
    e_breit, e_schmal = basis["faecher_ebenen"][0], basis["faecher_ebenen"][-1]

    def fan(x):
        return "–" if x is None else komma(x, 1)

    text = (f"Zerlegung (c = {c}, L = {L}, {basis['n']} Instanzen je rho): Standard {komma(basis['faktor'], 1)}; ohne Anhängen vaterloser Teile {komma(waisen['faktor'], 1)}; "
            f"mit allem Abgeschalteten {komma(satz['faktor'], 2)} (Satz). Mittlerer Fächer in den Entwurfsebenen 0 / 1 / 2: {fan(e_breit[0])} / {fan(e_breit[1])} / {fan(e_breit[2])} bei rho = 2 "
            f"gegen {fan(e_schmal[0])} / {fan(e_schmal[1])} / {fan(e_schmal[2])} bei rho = 0,25. ")
    if waisen["faktor"] < 0.5 * basis["faktor"]:
        text += ("Abschalten des Anhängens allein senkt den Faktor auf weniger als die Hälfte: vermutlich bekommen Ebenen, die breiter sind als die Kinder der Vorebene füllen können, "
                 "ihre vaterlosen Teile über zusätzliche Verknüpfungen der oberen Teile, und deren größerer Fächer vervielfacht alles darunter. ")
    else:
        text += "Kein einzelnes Abschalten senkt den Faktor auf die Hälfte. "
    text += "Das ist eine Zerlegung durch Abschalten, keine Herleitung: die Wirkungen multiplizieren sich nicht einfach, ein Rest bleibt auch ohne Anhängen, die Ursache ist nicht bewiesen."
    return "info", text


def verdict_streuung(zeilen):
    """Wie weit der Faktor über rho allein durch die Zufalls-Seeds streut: fünf getrennte Mengen zu je n Instanzen je Zelle; Zeilen aus dem Block „streuung“."""
    teile = []
    for z in zeilen:
        f = z["faktoren"]
        teile.append(f"c = {z['c']}, L = {z['L']}: {komma(min(f), 1)} bis {komma(max(f), 1)}")
    n = zeilen[0]["n"]
    return "info", (f"Derselbe Faktor mit {zeilen[0]['mengen']} getrennten Zufalls-Seed-Mengen zu je {n} Instanzen je rho: " + "; ".join(teile)
                    + ". Der Faktor ist ein Verhältnis zweier Mediane und streut allein durch die Zufalls-Seeds; die Zahl in der Tabelle oben ist eine von mehreren möglichen Ziehungen, "
                    "keine Eigenschaft einer Stücklisten-Art.")


def verdict_baukasten(zeilen):
    """Gegenfall: Baukasten (nur Normteile geteilt), Zeilen von messe_baukasten."""
    n = sum(z["n"] for z in zeilen)
    ident = sum(z["identitaet"] for z in zeilen)
    hoechst = max(z["maximum"] for z in zeilen)
    tief = min(z["median"] for z in zeilen)
    hoch = max(z["median"] for z in zeilen)
    return "info", (f"Baukasten (nur Normteile geteilt, {len(zeilen)} Zellen, {n} Instanzen): Besuche ÷ Einheiten im Median zwischen {komma(tief)} und {komma(hoch)}, größter Einzelwert {komma(hoechst, 3)}; "
                    f"Besuche = Verknüpfungen + 1 in {ident} von {n} Instanzen. Das folgt aus dem Bau (jede Verknüpfung auf ein Blatt gibt genau einen Weg), der Wertebereich gehört dem Generator.")


def verdict_baumdenken(teil_name, wahr_teil, baum_teil, summe_wahr, summe_baum, unterdeckt):
    """Experiment 3 an der gewählten Stückliste: Baumdenken gegen das Netto im DAG; Stück je Teil und Summe über alle Teile."""
    if summe_baum == summe_wahr:
        return "info", (f"Baumdenken und DAG-Netto geben dasselbe Netto (Summe {ganz(summe_wahr)} Stück): hier wird kein Bestand zu Lasten des Netto mehrfach vergeben, "
                        "zum Beispiel weil es keinen Bestand gibt, kein Teil mit Bestand an mehreren Wegen sitzt oder bei jedem solchen Teil der Bestand den gesamten "
                        "Bedarf (alle Vorkommen zusammen) deckt.")
    return "warning", (f"Baumdenken: Netto {teil_name} {ganz(baum_teil)} statt {ganz(wahr_teil)} Stück (der Bestand wird bei jedem Vorkommen neu vergeben); über alle Teile Summe {ganz(summe_baum)} statt "
                       f"{ganz(summe_wahr)}, es fehlen {prozent(unterdeckt)} des richtigen Netto. Baumdenken liefert nie mehr als das richtige Netto.")


def verdict_baumdenken_zaehlung(z, familie_name):
    """Live-Nachmessung (Experiment 3): Zeile von messe_baumdenken_live."""
    if z["gerechnet"] == 0:
        return "info", f"Alle {z['n']} Instanzen der Familie „{familie_name}“ sind größer als {ganz(C.BAUMDENKEN_LIMIT)} Besuche: Baumdenken wird dort nicht gerechnet und nichts behauptet."
    teil = f"Baumdenken weicht in {z['abweichend']} von {z['gerechnet']} gerechneten Instanzen ab (Familie „{familie_name}“, Median der relativen Abweichung {prozent(z['median_abweichung'])} über die abweichenden"
    teil += f"; {z['zu_gross']} von {z['n']} Instanzen zu groß, nicht gerechnet)."
    kind = "warning" if z["abweichend"] else "info"
    if z["abweichend"] == 0:
        teil += (" Keine Abweichung. Baumdenken ist zum Beispiel richtig ohne Bestand, ohne mehrfach besuchte Teile mit Bestand oder wenn bei jedem solchen Teil der "
                 "Bestand den gesamten Bedarf (alle Vorkommen zusammen) deckt.")
    return kind, teil


def verdict_baumdenken_raster(zeilen, c=5, L=6, skip=0.0):
    """Eingefrorenes Raster (Experiment 3): Baumdenken je Bestandsdichte; Zeilen von messe_baumdenken."""
    z = sorted((r for r in zeilen if r["c"] == c and r["L"] == L and r["skip"] == skip), key=lambda r: r["dichte"])
    teile_ = [f"Dichte {komma(r['dichte'])}: {r['abweichend']} von {r['gerechnet']}" for r in z]
    ueber = sum(r["ueber_wahr"] for r in zeilen)
    n = sum(r["gerechnet"] for r in zeilen)
    null = [r for r in zeilen if r["dichte"] == 0.0]
    null_abw, null_n = sum(r["abweichend"] for r in null), sum(r["gerechnet"] for r in null)
    return "info", (f"Eingefroren (c = {c}, L = {L}, Ebenensprung {komma(skip)}, geschichtet, Instanzen mit Abweichung von gerechneten): " + "; ".join(teile_)
                    + f". Ohne Bestand (Dichte 0) weicht Baumdenken in {null_abw} von {ganz(null_n)} Instanzen ab. "
                    f"Über das ganze Raster ({len(zeilen)} Zellen, {ganz(n)} gerechnete Instanzen) lieferte Baumdenken in {ueber} Instanzen mehr als das richtige Netto.")


def verdict_reihenfolge(zeilen, c=5, L=6, skip=0.2, gleichstand="nummer", dichte=0.5):
    """Absatz Reihenfolge: eingefrorene Zählung einer Zelle; Zeilen von messe_reihenfolge."""
    r = next(x for x in zeilen if x["c"] == c and x["L"] == L and x["skip"] == skip and x["gleichstand"] == gleichstand and x["dichte"] == dichte)
    return "info", (f"c = {c}, L = {L}, Ebenensprung {komma(skip)}, Gleichstand {C.GLEICHSTAND_NAME[gleichstand]}, Bestandsdichte {komma(r['dichte'])}, {r['n']} Instanzen: Tiefenreihenfolge nicht topologisch in "
                    f"{r['nicht_topologisch']} von {r['n']}; „verwerfen“ weicht ab in {r['verwerfen']} (Median {prozent(r['median_verwerfen'])} der Netto-Summe, über die abweichenden), "
                    f"„ungenettet addieren“ in {r['addieren']} (Median {prozent(r['median_addieren'])}). Low-Level-Code ≠ kürzeste Tiefe in {r['llc_ne_tiefe']} von {r['n']}.")


def reihenfolge_ohne_bestand(zeilen, c=5, L=6, skip=0.2, gleichstand="nummer"):
    """Für eine Zelle ohne und mit Bestand (Dichte 0 und 0,5): ((verwerfen ohne, verwerfen mit), (addieren ohne, addieren mit), Instanzen). „Verwerfen“ weicht ohne Bestand
    ebenso ab; „ungenettet addieren“ braucht Bestand (ohne Bestand ist das Netto die Summe, und Addieren stimmt in jeder Reihenfolge)."""
    z0 = next(x for x in zeilen if (x["c"], x["L"], x["skip"], x["gleichstand"], x["dichte"]) == (c, L, skip, gleichstand, 0.0))
    z5 = next(x for x in zeilen if (x["c"], x["L"], x["skip"], x["gleichstand"], x["dichte"]) == (c, L, skip, gleichstand, 0.5))
    return (z0["verwerfen"], z5["verwerfen"]), (z0["addieren"], z5["addieren"]), z0["n"]


def verdict_wanduhr(besuche_, einheiten_, sek_auffalten, sek_dag):
    """Experiment 5: Wanduhr; Mediane über die Wiederholungen. Nur diese Python-Implementierung."""
    sa, sd = median(sek_auffalten), median(sek_dag)
    rate = besuche_ / sa
    return "info", (f"Auffalten: {komma(sa, 3)} s für {ganz(besuche_)} Besuche (Median von {len(sek_auffalten)} Wiederholungen, {komma(rate / 1e6, 1)} Mio. Besuche je Sekunde); "
                    f"DAG-Durchlauf: {komma(sd * 1000, 3)} ms für {ganz(einheiten_)} Einheiten. Besuche und Einheiten sind verschiedene Zähleinheiten; die Sekunden gelten nur für diese "
                    "Python-Implementierung auf diesem Rechner.")
