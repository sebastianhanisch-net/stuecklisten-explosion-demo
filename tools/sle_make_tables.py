"""Erzeugt die eingefrorenen Messreihen `sle_tables.json` (alles, was live zu teuer ist) und prüft sie (`--check`).

Aufruf (Ordner der Demo, OMP_NUM_THREADS=1; jeder Aufruf mit `< /dev/null`):
    python tools/sle_make_tables.py [--only fest|rho|zerlegung|baukasten|baumdenken|reihenfolge]   # schreibt oder aktualisiert sle_tables.json
    python tools/sle_make_tables.py --check [--only ...]                                          # rechnet neu und vergleicht (ganze Zahlen exakt, Gleitkommazahlen 1e-9)

Entscheidungskriterien, vor dem Lauf festgelegt (DEMO-PLAYBOOK §4, §11a); hält eine Botschaft nicht, wird die Botschaft geändert, nicht die Messung:
  K1 (fest, Satz)       Bei festem Fächer sind die Besuche in JEDER Instanz (c^L - 1)/(c - 1). Eine Abweichung heißt: Generator oder Zählung falsch. Das ist eine Prüfung des
                        Generators, kein Befund über Stücklisten.
  K2 (rho)              Die Aussage „die Explosion hängt kaum an der Wiederverwendung“ gilt nur, wo der Faktor größter durch kleinster Median der Besuche über rho höchstens 2,5 ist;
                        gezählt wird über alle 9 Zellen (c, L). Ist der Faktor irgendwo größer als 10, steht diese Zelle als Gegenfall im Verdikt.
  K3 (Zerlegung)        Eine Eigenschaft des Generators gilt als Ursache, wenn Abschalten allein den Faktor unter 0,5 mal den der Standardvariante senkt UND die Variante mit allem Abgeschalteten
                        den Faktor 1 gibt (Satz). Sonst bleibt die Ursache offen, und das Verdikt sagt es. Abschalten ist keine Herleitung.
  K4 (Baukasten, Satz)  Besuche = Verknüpfungen + 1 in jeder Instanz (nur Normteile geteilt); der Quotient Besuche ÷ Einheiten ist deshalb unter 1. Der Wertebereich des Quotienten ist
                        eine Eigenschaft des Generators.
  K5 (Baumdenken)       Baumdenken liefert nie mehr Netto als das richtige (Zahl der Instanzen mit mehr: 0). Ohne Bestand (Dichte 0) weicht es nie ab. Wo der aufgefaltete Baum mehr als
                        20 000 Besuche hat, wird nicht gerechnet (zu_gross) und nichts behauptet.
  K6 (Reihenfolge)      Eine zufällige topologische Reihenfolge gibt in jeder Instanz dasselbe Netto (Satz: topo_abweichend = 0). Die Tiefenreihenfolge ist bei L = 4 nach Teilenummer in 0 von 60
                        Instanzen nicht topologisch (Vorhersage der Vormessung); ist sie es doch, wird die Aussage „bei L = 4 kein Fehler“ gestrichen.
Alle Stücklisten sind erfunden. Zeiten werden hier nicht gemessen."""

from __future__ import annotations

import argparse
import os
import sys
import time
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.dont_write_bytecode = True

import sle_tables as T  # noqa: E402


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--only", choices=sorted(T.BLOECKE))
    args = ap.parse_args()
    namen = [args.only] if args.only else list(T.BLOECKE)
    t0 = time.time()
    alt = T.PFAD.exists() and T.lade() or {}
    neu = dict(alt)
    fehler = 0
    for name in namen:
        t = time.time()
        rechnung = T.BLOECKE[name]()
        if args.check:
            ok = name in alt and T.gleich(alt[name], rechnung)
            fehler += not ok
            print(f"{name}: {'0 Abweichungen' if ok else 'ABWEICHUNG'} ({time.time() - t:.1f} s)", flush=True)
        else:
            neu[name] = rechnung
            print(f"{name}: berechnet ({time.time() - t:.1f} s)", flush=True)
    if not args.check:
        T.schreibe({k: neu[k] for k in T.BLOECKE if k in neu})
    print(f"GESAMT: {len(namen)} Blöcke, {fehler} Fehler ({time.time() - t0:.0f} s)")
    return 1 if fehler else 0


if __name__ == "__main__":
    sys.exit(main())
