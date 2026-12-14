"""Struktur einer Stückliste: Darstellung, Väter, topologische Reihenfolge, kürzeste Tiefe, Kreiserkennung (alle Daten erfunden).

Eine Stückliste ist ein gerichteter Graph: Teil 0 ist das Enderzeugnis, `kids[p]` listet die Verknüpfungen (Kind, Menge) des Teils p. Die Menge q
vervielfacht den Bedarf, nicht die Zahl der Besuche beim Auffalten. Teile ohne Kinder sind Zukauf- oder Normteile."""

from collections import deque
from typing import NamedTuple


class Bom(NamedTuple):
    kids: tuple    # kids[p] = ((Kind, Menge), ...)
    level: tuple   # Entwurfsebene je Teil (die Teilenummern des Generators steigen mit ihr; Normteile des Baukastens liegen in der letzten Ebene)
    names: tuple   # Anzeigename je Teil


def ohne_unerreichbare(kids, level, names=None) -> Bom:
    """Teile entfernen, die vom Enderzeugnis (Teil 0) nicht erreichbar sind; die übrigen behalten ihre Reihenfolge und werden neu nummeriert."""
    n = len(kids)
    gesehen = [False] * n
    gesehen[0] = True
    stapel = [0]
    while stapel:
        p = stapel.pop()
        for ch, _q in kids[p]:
            if not gesehen[ch]:
                gesehen[ch] = True
                stapel.append(ch)
    neu = {}
    for p in range(n):
        if gesehen[p]:
            neu[p] = len(neu)
    k2 = [None] * len(neu)
    l2 = [0] * len(neu)
    n2 = [""] * len(neu)
    for p, np_ in neu.items():
        k2[np_] = tuple((neu[ch], q) for ch, q in kids[p])
        l2[np_] = level[p]
        n2[np_] = names[p] if names is not None else f"T{np_}"
    return Bom(tuple(k2), tuple(l2), tuple(n2))


def teile(b: Bom) -> int:
    return len(b.kids)


def verknuepfungen(b: Bom) -> int:
    return sum(len(k) for k in b.kids)


def vaeter(b: Bom) -> list:
    """vaeter(b)[p] = [(Vater, Menge), ...]."""
    v = [[] for _ in range(teile(b))]
    for p, kids in enumerate(b.kids):
        for ch, q in kids:
            v[ch].append((p, q))
    return v


def topo_order(b: Bom, rng=None):
    """Topologische Reihenfolge nach Kahn (jedes Teil nach all seinen Vätern); mit `rng` wird unter den bereiten Teilen zufällig gewählt.
    None, wenn die Stückliste einen Kreis hat (dann kommt nicht jedes Teil an die Reihe)."""
    n = teile(b)
    eingang = [0] * n
    for kids in b.kids:
        for ch, _q in kids:
            eingang[ch] += 1
    bereit = [p for p in range(n) if eingang[p] == 0]
    reihenfolge = []
    if rng is None:
        queue = deque(bereit)
        while queue:
            p = queue.popleft()
            reihenfolge.append(p)
            for ch, _q in b.kids[p]:
                eingang[ch] -= 1
                if eingang[ch] == 0:
                    queue.append(ch)
    else:
        while bereit:
            i = rng.below(len(bereit))
            bereit[i], bereit[-1] = bereit[-1], bereit[i]
            p = bereit.pop()
            reihenfolge.append(p)
            for ch, _q in b.kids[p]:
                eingang[ch] -= 1
                if eingang[ch] == 0:
                    bereit.append(ch)
    return tuple(reihenfolge) if len(reihenfolge) == n else None


def ist_topologisch(b: Bom, reihenfolge) -> bool:
    """Steht jedes Teil vor all seinen Kindern? (Voraussetzung dafür, dass ein einmaliges Netten von oben nach unten richtig rechnet.)"""
    pos = {p: i for i, p in enumerate(reihenfolge)}
    return len(pos) == teile(b) and all(pos[p] < pos[ch] for p, kids in enumerate(b.kids) for ch, _q in kids)


def kuerzeste_tiefe(b: Bom) -> list:
    """Kürzeste Zahl Kanten vom Enderzeugnis zum Teil (Breitensuche); -1, wenn nicht erreichbar."""
    tiefe = [-1] * teile(b)
    tiefe[0] = 0
    queue = deque([0])
    while queue:
        p = queue.popleft()
        for ch, _q in b.kids[p]:
            if tiefe[ch] < 0:
                tiefe[ch] = tiefe[p] + 1
                queue.append(ch)
    return tiefe


def anteil_mehrere_vaeter(b: Bom) -> float:
    """Anteil der Teile (ohne das Enderzeugnis) mit mehr als einem Vater."""
    eingang = [0] * teile(b)
    for kids in b.kids:
        for ch, _q in kids:
            eingang[ch] += 1
    n = teile(b) - 1
    return sum(1 for p in range(1, teile(b)) if eingang[p] > 1) / n if n > 0 else 0.0


def ist_kreisfrei(b: Bom) -> bool:
    return topo_order(b) is not None
