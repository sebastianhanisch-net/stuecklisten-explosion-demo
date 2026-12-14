"""Gemeinsame Fixtures: das Fahrrad-Handbeispiel (DEMO-PLAYBOOK §1b), an dem jede Einheit von Hand geprüft wird."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from sle_generator import FAHRRAD_BESTAND, FAHRRAD_BEDARF, fahrrad  # noqa: E402


@pytest.fixture
def rad():
    """(Stückliste, Bestand, Bedarf): 0 Fahrrad, 1 Gabel, 2 Laufrad, 3 Halter, 4 Schraube. Fahrrad = 1 Gabel + 1 Laufrad + 2 Schrauben; Gabel = 2 Halter; Laufrad = 1 Schraube;
    Halter = 3 Schrauben. Bestand Halter 4, Schraube 35. Handrechnung: 7 Besuche, 11 Einheiten (5 Teile + 6 Verknüpfungen)."""
    b, bestand = fahrrad()
    assert bestand == FAHRRAD_BESTAND
    return b, bestand, FAHRRAD_BEDARF
