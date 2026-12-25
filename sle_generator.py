"""Erfundene Stücklisten (alle Daten erfunden, keine echten Stücklisten): fester Fächer, geschichtet, Baukasten, Rautenkette und das Fahrrad-Handbeispiel.

Teilenummern steigen in diesen Generatoren mit der Entwurfsebene (Teil 0 = Enderzeugnis). In echten Stücklisten ist das nicht so; die Reihenfolge-Rechnung kennt
deshalb auch den zufälligen Gleichstand (sle_netto, Experiment 4)."""

import sle_constants as C
from sle_struktur import Bom, ohne_unerreichbare


def _ziehe(rng, xs, k):
    """k verschiedene Elemente (Mischen, dann die ersten k)."""
    pool = list(xs)
    rng.shuffle(pool)
    return pool[:k]


def _ebenen(groessen):
    ids, pid = [], 0
    for g in groessen:
        ids.append(list(range(pid, pid + g)))
        pid += g
    return ids, pid


def gen_fest(rng, c, L, s) -> Bom:
    """Fester Fächer: Ebene 0 ein Enderzeugnis, Ebenen 1..L-1 mit je s Teilen (s >= c); jedes Teil außer in der letzten Ebene hat GENAU c verschiedene Kinder in der
    nächsten Ebene (zufällig gezogen), Mengen 1..3. Besuche naiv = (c^L - 1) / (c - 1) für jedes s (Satz, folgt aus der Konstruktion)."""
    if s < c or L < 2:
        raise ValueError("fester Fächer braucht s >= c und L >= 2")
    ids, pid = _ebenen([1] + [s] * (L - 1))
    kids = [() for _ in range(pid)]
    level = [0] * pid
    for l, ebene in enumerate(ids):
        for p in ebene:
            level[p] = l
    for l in range(L - 1):
        for p in ids[l]:
            gewaehlt = _ziehe(rng, ids[l + 1], c)
            kids[p] = tuple((ch, 1 + rng.below(3)) for ch in sorted(gewaehlt))
    return ohne_unerreichbare(kids, level)


def gen_geschichtet(rng, L, c, rho, skip, cap=C.CAP, pbuy=C.P_ZUKAUF, faecher="zufall", breite=None, waisen=True) -> Bom:
    """Geschichtete Zufallsstückliste. Ebene l hat max(c, round(rho * Größe(l-1) * c)) Teile, höchstens cap. Jedes Teil, das nicht zugekauft ist (Wahrscheinlichkeit
    pbuy; nicht in Ebene 0 und L-1), zieht 1..2c-1 verschiedene Kinder aus der nächsten Ebene, jedes mit Wahrscheinlichkeit `skip` aus der übernächsten (Ebenensprung);
    eine doppelte Ziehung wird wiederholt (bei faecher="zufall" höchstens 10 f Versuche, bei schmalen Ebenen bleibt der Fächer deshalb gelegentlich unter f). Teile ohne
    Vater werden an ein zufälliges Teil der Vorebene gehängt, auch an ein Zukaufteil, das dadurch doch Kinder bekommt. Mengen 1..3.

    Die letzten drei Schalter sind für die Zerlegung des Faktors über rho (Experiment 2): faecher="fest" nimmt genau c Kinder statt 1..2c-1 (die Zufallszahl wird
    trotzdem gezogen, die Folgen bleiben vergleichbar; die Ziehung wird ohne Versuchsgrenze wiederholt, bis c verschiedene Kinder da sind), `breite` setzt jede Ebene auf diese Zahl (rho ohne Wirkung), waisen=False lässt vaterlose Teile weg."""
    groessen = [1]
    for _ in range(1, L):
        w = breite if breite is not None else max(c, int(round(rho * groessen[-1] * c)))
        groessen.append(min(cap, w))
    ids, n = _ebenen(groessen)
    level = [0] * n
    for l, ebene in enumerate(ids):
        for p in ebene:
            level[p] = l
    kids = [[] for _ in range(n)]
    zukauf = [False] * n
    for l in range(1, L - 1):
        for p in ids[l]:
            if rng.random() < pbuy:
                zukauf[p] = True
    for l in range(L - 1):
        for p in ids[l]:
            if zukauf[p]:
                continue
            f = 1 + rng.below(2 * c - 1)
            grenze = 10 * f
            if faecher == "fest":
                # genau c Kinder (Satz „Besuche = (c^L - 1)/(c - 1)“): ohne Versuchsgrenze weiterziehen, bis c verschiedene Kinder da sind; bei breite < c nur so viele, wie es gibt
                nah, fern = len(ids[l + 1]), (len(ids[l + 2]) if l + 2 <= L - 1 else 0)
                f = min(c, (fern if skip >= 1 and fern else nah + fern if skip > 0 else nah))
                grenze = None
            gewaehlt, versuche = set(), 0
            while len(gewaehlt) < f and (grenze is None or versuche < grenze):
                tl = l + 1
                if skip > 0 and l + 2 <= L - 1 and rng.random() < skip:
                    tl = l + 2
                gewaehlt.add(ids[tl][rng.below(len(ids[tl]))])
                versuche += 1
            kids[p] = [(ch, 1 + rng.below(3)) for ch in sorted(gewaehlt)]
    if waisen:
        vater = [0] * n
        for p in range(n):
            for ch, _q in kids[p]:
                vater[ch] += 1
        for l in range(1, L):
            for p in ids[l]:
                if vater[p] == 0:
                    par = ids[l - 1][rng.below(len(ids[l - 1]))]
                    kids[par].append((p, 1 + rng.below(3)))
                    vater[p] += 1
    return ohne_unerreichbare([tuple(k) for k in kids], level)


def gen_baukasten(rng, L, c, K=C.NORMTEILE, pa=C.P_BAUGRUPPE, cap=20000) -> Bom:
    """Baukasten: nur Normteile (Blätter, Vorrat K) werden mehrfach verwendet; Baugruppen bilden einen Baum (jede hat genau einen Vater). Die Kinder einer Baugruppe sind mit
    Wahrscheinlichkeit pa Baugruppen (solange die Ebene unter L-1 liegt), sonst Normteile; 1..2c-1 Kinder, Mengen 1..3."""
    baugruppen = [[]]
    ebenen = [0]
    front = [0]
    for l in range(L - 1):
        neu = []
        for a in front:
            f = 1 + rng.below(2 * c - 1)
            kinder, benutzt = [], set()
            for _ in range(f):
                if l + 1 < L - 1 and len(baugruppen) < cap and rng.random() < pa:
                    baugruppen.append([])
                    ebenen.append(l + 1)
                    idx = len(baugruppen) - 1
                    kinder.append(("A", idx, 1 + rng.below(3)))
                    neu.append(idx)
                else:
                    nr = rng.below(K)
                    if nr in benutzt:
                        continue
                    benutzt.add(nr)
                    kinder.append(("N", nr, 1 + rng.below(3)))
            baugruppen[a] = kinder
        front = neu
    A = len(baugruppen)
    kids = [() for _ in range(A + K)]
    for a in range(A):
        kids[a] = tuple((i if art == "A" else A + i, q) for art, i, q in baugruppen[a])
    return ohne_unerreichbare(kids, ebenen + [L] * K)


def gen_raute(k) -> Bom:
    """Leiter aus k Rauten: Ebene 0 ein Teil, Ebenen 1..k je zwei Teile, jedes Teil verweist auf beide Teile der nächsten Ebene (Menge 2).
    Teile 2k + 1, Verknüpfungen 4k - 2, Einheiten DAG 6k - 1, Besuche 2^(k+1) - 1."""
    ids, n = _ebenen([1] + [2] * k)
    kids = [() for _ in range(n)]
    level = [0] * n
    for l, ebene in enumerate(ids):
        for p in ebene:
            level[p] = l
    for l in range(k):
        for p in ids[l]:
            kids[p] = tuple((ch, 2) for ch in ids[l + 1])
    return ohne_unerreichbare(kids, level)


# Das erfundene Fahrrad: Teil 0 Fahrrad, 1 Gabel, 2 Laufrad, 3 Halter (Bremshalter), 4 Schraube. Die Schraube sitzt am Fahrrad (2), am Laufrad (1) und am Halter (3):
# der kürzeste Weg zu ihr hat 1 Kante, der längste 3 (Fahrrad - Gabel - Halter - Schraube).
FAHRRAD_BOM = Bom(
    kids=(((1, 1), (2, 1), (4, 2)), ((3, 2),), ((4, 1),), ((4, 3),), ()),
    level=(0, 1, 1, 2, 3),
    names=("Fahrrad", "Gabel", "Laufrad", "Halter", "Schraube"),
)
FAHRRAD_BESTAND = (0, 0, 0, 4, 35)
FAHRRAD_BEDARF = 10


def fahrrad():
    return FAHRRAD_BOM, FAHRRAD_BESTAND
