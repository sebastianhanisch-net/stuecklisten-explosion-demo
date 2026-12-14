"""Netto mit Bestand: Netto(p) = max(0, Brutto(p) - Bestand(p)), Brutto(p) = D [p = Enderzeugnis] + Summe über die Väter f von Menge(f, p) * Netto(f).

Der Bestand gehört dem TEIL, nicht dem Vorkommen. Die Rechnung ist wegen des Maximums nichtlinear: ein Teil darf erst abgerechnet werden, wenn all seine Väter es sind
(topologische Reihenfolge). Die drei falschen Abläufe (verwerfen, ungenettet addieren, Baumdenken) sind EIGENE Modellierungen von Fehlern, keine Aussage über echte Systeme."""

from sle_struktur import teile

ABLAEUFE = ("verwerfen", "addieren")


def netto_exakt(b, D, bestand, reihenfolge) -> list:
    """Netto von oben nach unten in der gegebenen Reihenfolge. Das Ergebnis ist die Lösung der Gleichungen, wenn die Reihenfolge topologisch ist; sonst ValueError
    (ein Teil wäre schon abgerechnet, wenn noch Bedarf eintrifft)."""
    g = [0] * teile(b)
    g[0] = D
    netto = [0] * teile(b)
    fertig = [False] * teile(b)
    for p in reihenfolge:
        netto[p] = max(0, g[p] - bestand[p])
        fertig[p] = True
        for ch, q in b.kids[p]:
            if fertig[ch]:
                raise ValueError("Die Reihenfolge ist nicht topologisch")
            g[ch] += q * netto[p]
    return netto


def netto_in_reihenfolge(b, D, bestand, reihenfolge, ablauf) -> list:
    """Netten in IRGENDEINER Reihenfolge, auch einer nicht topologischen, mit einem der beiden falschen Abläufe für Bedarf, der ein schon abgerechnetes Teil erreicht:
    "verwerfen" = der Bedarf geht verloren; "addieren" = er wird ungenettet zum Netto addiert und ungenettet an die Kinder weitergereicht.
    In einer topologischen Reihenfolge tritt dieser Fall nie ein: beide Abläufe geben dann das Netto von `netto_exakt`."""
    if ablauf not in ABLAEUFE:
        raise ValueError(ablauf)
    g = [0] * teile(b)
    g[0] = D
    netto = [0] * teile(b)
    fertig = [False] * teile(b)

    def spaet(p, menge):
        netto[p] += menge
        for ch, q in b.kids[p]:
            if fertig[ch]:
                spaet(ch, q * menge)
            else:
                g[ch] += q * menge

    for p in reihenfolge:
        n = max(0, g[p] - bestand[p])
        netto[p] += n
        fertig[p] = True
        for ch, q in b.kids[p]:
            if fertig[ch]:
                if ablauf == "addieren":
                    spaet(ch, q * n)
            else:
                g[ch] += q * n
    return netto


def netto_baumdenken(b, D, bestand, limit):
    """Baumdenken: jedes Vorkommen im aufgefalteten Baum nettet gegen den VOLLEN Bestand des Teils (der Bestand wird so oft vergeben, wie das Teil vorkommt). Wirklich
    ausgeführt (ein Besuch je Weg); None, sobald mehr als `limit` Besuche anfallen. Nie mehr als das richtige Netto: max(0, x - s) ist konvex mit Wert 0 in 0, also
    superadditiv (eigene Herleitung, im Test an allen Zufallsinstanzen und am Fahrrad geprüft)."""
    netto = [0] * teile(b)
    stapel = [(0, D)]
    zahl = 0
    while stapel:
        p, m = stapel.pop()
        zahl += 1
        if zahl > limit:
            return None
        n = max(0, m - bestand[p])
        netto[p] += n
        if n > 0:
            for ch, q in b.kids[p]:
                stapel.append((ch, q * n))
    return netto


def abweichung(netto, wahr) -> float:
    """Relative Abweichung: Summe |netto - wahr| geteilt durch die Summe von wahr (0, wenn die Summe 0 ist)."""
    s = sum(wahr)
    return sum(abs(x - y) for x, y in zip(netto, wahr)) / s if s > 0 else 0.0


def unterdeckung(netto, wahr) -> float:
    """Anteil des wahren Netto, den ein zu kleines Netto nicht abdeckt: Summe max(0, wahr - netto) geteilt durch die Summe von wahr."""
    s = sum(wahr)
    return sum(max(0, y - x) for x, y in zip(netto, wahr)) / s if s > 0 else 0.0
