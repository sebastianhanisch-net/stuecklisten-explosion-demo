"""Explosion: Bruttobedarf und Größe des aufgefalteten Baums (Zähleinheiten: Besuche naiv, Einheiten DAG).

Besuche naiv = Zahl der Vorkommen im aufgefalteten Baum = Zahl der Wege vom Enderzeugnis zu allen Teilen. Einheiten DAG = Teile + Verknüpfungen.
Alles in Python-Ganzzahlen (kein Überlauf)."""

from sle_struktur import teile, topo_order, verknuepfungen


def _ordnung(b, reihenfolge):
    ordnung = reihenfolge if reihenfolge is not None else topo_order(b)
    if ordnung is None:
        raise ValueError("Die Stückliste hat einen Kreis")
    return ordnung


def einheiten(b) -> int:
    """Einheiten DAG: Teile plus Verknüpfungen (ein Besuch je Teil, eine Verrechnung je Verknüpfung)."""
    return teile(b) + verknuepfungen(b)


def besuche(b, reihenfolge=None) -> int:
    """Besuche naiv = Größe des aufgefalteten Baums, von unten gerechnet: size(p) = 1 + Summe size(Kind) (ein Merkzettel je Teil, ohne aufzufalten)."""
    groesse = [0] * teile(b)
    for p in reversed(_ordnung(b, reihenfolge)):
        groesse[p] = 1 + sum(groesse[ch] for ch, _q in b.kids[p])
    return groesse[0]


def wege_je_teil(b, reihenfolge=None) -> list:
    """Zahl der Wege vom Enderzeugnis zum Teil (jede Menge zählt 1): so oft wird das Teil beim Auffalten besucht. Die Summe über alle Teile sind die Besuche."""
    wege = [0] * teile(b)
    wege[0] = 1
    for p in _ordnung(b, reihenfolge):
        for ch, _q in b.kids[p]:
            wege[ch] += wege[p]
    return wege


def bedarf(b, D, reihenfolge=None) -> list:
    """Bruttobedarf je Teil ohne Bestand: D am Enderzeugnis, Summe über die Väter von Menge mal Bedarf des Vaters (ein Durchlauf in topologischer Reihenfolge)."""
    g = [0] * teile(b)
    g[0] = D
    for p in _ordnung(b, reihenfolge):
        for ch, q in b.kids[p]:
            g[ch] += q * g[p]
    return g


def auffalten(b, D, limit):
    """Naives Auffalten, wirklich ausgeführt (Stapel, ein Besuch je Weg): (Besuche, Bruttobedarf je Teil); None, sobald mehr als `limit` Besuche anfallen."""
    g = [0] * teile(b)
    stapel = [(0, D)]
    zahl = 0
    while stapel:
        p, m = stapel.pop()
        zahl += 1
        if zahl > limit:
            return None
        g[p] += m
        for ch, q in b.kids[p]:
            stapel.append((ch, m * q))
    return zahl, g
