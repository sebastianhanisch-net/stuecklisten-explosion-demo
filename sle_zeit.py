"""Wanduhr: naives Auffalten (ausgeführt) gegen den DAG-Durchlauf. Sekunden gelten nur für diese Python-Implementierung auf diesem Rechner und sind eine Verteilung
mit Wiederholungen, nie eine Testgröße (DEMO-PLAYBOOK §4). Zähleinheiten: Besuche und Einheiten, nicht dasselbe."""

import time

import sle_constants as C
from sle_brutto import auffalten, bedarf, besuche, einheiten
from sle_generator import gen_fest
from sle_rng import SplitMix64


def zeit_auffalten(b, D, wiederholungen) -> list:
    """Sekunden je Auffaltung (ohne Limit); Liste der Wiederholungen."""
    res = []
    for _ in range(wiederholungen):
        t = time.perf_counter()
        auffalten(b, D, 10 ** 12)
        res.append(time.perf_counter() - t)
    return res


def zeit_dag(b, D, wiederholungen, innen=50) -> list:
    """Sekunden je DAG-Durchlauf (Mittel über `innen` Durchläufe); Liste der Wiederholungen."""
    res = []
    for _ in range(wiederholungen):
        t = time.perf_counter()
        for _ in range(innen):
            bedarf(b, D)
        res.append((time.perf_counter() - t) / innen)
    return res


def referenz_ebenen(c, limit=C.ZEIT_LIMIT) -> int:
    """Größte Ebenenzahl L, für die der feste Fächer c höchstens `limit` Besuche hat ((c^L - 1)/(c - 1), Satz)."""
    L = 2
    while (c ** (L + 1) - 1) // (c - 1) <= limit:
        L += 1
    return L


def messe_referenz(c, wiederholungen=C.ZEIT_WIEDERHOLUNGEN, seed=1):
    """Misst Auffalten und DAG-Durchlauf an einem festen Fächer c mit höchstens ZEIT_LIMIT Besuchen (Zahl der Besuche bekannt: Satz). Gibt (Besuche, Einheiten,
    Sekunden Auffalten, Sekunden DAG) zurück."""
    L = referenz_ebenen(c)
    b = gen_fest(SplitMix64(seed), c, L, max(10, c))
    v = besuche(b)
    return v, einheiten(b), zeit_auffalten(b, C.BEDARF, wiederholungen), zeit_dag(b, C.BEDARF, wiederholungen)


def dauer(sekunden: float) -> str:
    """Dauer in der größten passenden Einheit (Umrechnung, keine Messung)."""
    if sekunden < 1:
        return f"{sekunden * 1000:.0f} ms".replace(".", ",")
    for grenze, einheit in ((60, "s"), (3600, "min"), (86400, "h"), (86400 * 365, "Tage")):
        if sekunden < grenze:
            teiler = {"s": 1, "min": 60, "h": 3600, "Tage": 86400}[einheit]
            return f"{sekunden / teiler:.1f} {einheit}".replace(".", ",")
    jahre = sekunden / (86400 * 365)
    return f"{jahre:.1f} Jahre".replace(".", ",") if jahre < 1e6 else f"{jahre:.1e} Jahre".replace(".", ",")
