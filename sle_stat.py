"""Kleine Statistik-Helfer ohne Abhängigkeit (Median, geometrisches Mittel)."""

import math


def median(xs):
    """Median (bei gerader Anzahl das Mittel der beiden mittleren Werte)."""
    ys = sorted(xs)
    n = len(ys)
    if n == 0:
        raise ValueError("leere Liste")
    return ys[n // 2] if n % 2 else (ys[n // 2 - 1] + ys[n // 2]) / 2


def log10_median(xs) -> float:
    return math.log10(median(xs))
