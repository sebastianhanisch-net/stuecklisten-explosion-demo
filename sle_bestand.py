"""Bestand je Teil (erfunden). Das Enderzeugnis bekommt KEINEN Bestand: mit Bestand 20 bei Bedarf 10 wäre das gesamte Netto null (die erste Fassung der Vormessung
hatte das, dadurch blieben etwa ein Viertel der Instanzen scheinbar fehlerfrei)."""

import sle_constants as C


def zufalls_bestand(rng, anzahl_teile, dichte, groessen=C.BESTAND_GROESSEN) -> tuple:
    """Jedes Teil bekommt mit Wahrscheinlichkeit `dichte` einen Bestand aus `groessen` (gleich wahrscheinlich), sonst 0; Teil 0 immer 0."""
    bestand = [groessen[rng.below(len(groessen))] if rng.random() < dichte else 0 for _ in range(anzahl_teile)]
    bestand[0] = 0
    return tuple(bestand)
