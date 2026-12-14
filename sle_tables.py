"""Eingefrorene Messreihen (JSON neben diesem Modul), erzeugt von `tools/sle_make_tables.py`, geprüft mit `--check` (rechnet neu und vergleicht).

Jeder Block nennt seine Zähleinheit: Instanzen (Zähler und Nenner), Besuche naiv (Median über die Instanzen einer Zelle), Einheiten DAG. Die Stücklisten sind erfunden."""

import json
from functools import lru_cache
from pathlib import Path

import sle_constants as C
import sle_messung as M

PFAD = Path(__file__).resolve().parent / "sle_tables.json"
N_ZELLE = 40  # Instanzen je Zelle der Reihe über rho und der Zerlegung


def _rho():
    zellen = []
    for c in (3, 5, 8):
        for L in (6, 10, 14):
            reihe = M.messe_rho(c, L, C.RHO_REIHE, N_ZELLE, 3_200_000)
            zellen.append({"c": c, "L": L, "faktor": M.faktor(reihe), "reihe": reihe})
    return zellen


def _zerlegung():
    """Gleiche Zufalls-Seeds wie der Block „rho“ (Basis 3_200_000): die Zeile „Standard“ ist dort die Zelle (c, L)."""
    return M.messe_zerlegung(3, 10, N_ZELLE, 3_200_000) + M.messe_zerlegung(3, 14, N_ZELLE, 3_200_000)


def _streuung():
    """Faktor über rho für (c, L) mit fünf getrennten Zufalls-Seed-Mengen zu je N_ZELLE Instanzen: wie weit der Faktor allein durch die Zufalls-Seeds streut."""
    zeilen = []
    for c, L in ((3, 10), (3, 14)):
        faktoren = [M.faktor(M.messe_rho(c, L, C.RHO_REIHE, N_ZELLE, 5_000_000 + 1_000_000 * k)) for k in range(5)]
        zeilen.append({"c": c, "L": L, "n": N_ZELLE, "mengen": 5, "faktoren": faktoren})
    return zeilen


BLOECKE = {
    "fest": lambda: M.messe_fest((2, 3, 5, 8), (4, 8, 12), 10, 3_100_000),
    "rho": _rho,
    "zerlegung": _zerlegung,
    "streuung": _streuung,
    "baukasten": lambda: M.messe_baukasten((3, 5), (4, 6, 8, 10), 40, 3_300_000),
    "baumdenken": lambda: M.messe_baumdenken((3, 5), (4, 6), (0.0, 0.2), C.DENSITY_OPTIONS, 60, 3_400_000),
    # Dichte 0,5 für das ganze Raster; dieselben 60 Instanzen der Zellen (L = 6, Sprung 0,2) (L = 6) zusätzlich ohne Bestand (Dichte 0)
    "reihenfolge": lambda: (M.messe_reihenfolge((5,), (4, 6, 8), (0.0, 0.05, 0.2), ("nummer", "zufall"), 60, 3_500_000)
                            + M.messe_reihenfolge((5,), (6,), (0.0, 0.05, 0.2), ("nummer", "zufall"), 60, 3_500_000, dichte=0.0)),
}


@lru_cache(maxsize=1)
def lade() -> dict:
    return json.loads(PFAD.read_text(encoding="utf-8"))


def schreibe(daten: dict) -> None:
    PFAD.write_text(json.dumps(daten, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")


def gleich(a, b, tol=1e-9) -> bool:
    """Rekursiver Vergleich; Gleitkommazahlen mit relativer Toleranz (Ganzzahlen und Zeichenketten exakt)."""
    if isinstance(a, dict) and isinstance(b, dict):
        return a.keys() == b.keys() and all(gleich(a[k], b[k], tol) for k in a)
    if isinstance(a, list) and isinstance(b, list):
        return len(a) == len(b) and all(gleich(x, y, tol) for x, y in zip(a, b))
    if isinstance(a, float) or isinstance(b, float):
        return abs(a - b) <= tol * max(1.0, abs(a), abs(b))
    return a == b
