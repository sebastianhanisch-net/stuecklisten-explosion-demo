"""Low-Level-Code (Dispositionsstufe): Zahl der Kanten des LÄNGSTEN Wegs vom Enderzeugnis zum Teil (Enderzeugnis = 0, wie in den Folien von S. B. Gershwin,
MIT 2.854, „Material Requirements Planning“, 2016: Endprodukt auf Ebene 0, Code = tiefste Ebene, auf der ein Teil vorkommt). Rechenkern wie der längste Weg
im DAG mit Einheitskosten."""

from sle_struktur import topo_order


def llc(b, reihenfolge=None) -> list:
    """Low-Level-Code je Teil, gerechnet in topologischer Reihenfolge (ein Durchlauf, Zeit linear in den Verknüpfungen). Löst ValueError bei einem Kreis aus."""
    ordnung = reihenfolge if reihenfolge is not None else topo_order(b)
    if ordnung is None:
        raise ValueError("Die Stückliste hat einen Kreis: kein Low-Level-Code")
    code = [0] * len(b.kids)
    for p in ordnung:
        for ch, _q in b.kids[p]:
            if code[ch] < code[p] + 1:
                code[ch] = code[p] + 1
    return code


def reihenfolge_nach_llc(b, code=None) -> tuple:
    """Teile aufsteigend nach Low-Level-Code, Gleichstand nach Teilenummer: eine topologische Reihenfolge (jede Kante läuft von kleinerem zu größerem Code)."""
    code = code if code is not None else llc(b)
    return tuple(sorted(range(len(b.kids)), key=lambda p: (code[p], p)))
