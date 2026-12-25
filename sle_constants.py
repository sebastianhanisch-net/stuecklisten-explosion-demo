"""Konstanten: Regler-Grenzen, feste Annahmen, Farben und Presets (Gerüst aus tools/new_demo.py).

Zähleinheiten (nie vermischen): **Besuche naiv** = Vorkommen im aufgefalteten Baum (ein Besuch je Weg Enderzeugnis -> Teil; die Menge q
vervielfacht den Bedarf, nicht die Besuche). **Einheiten DAG** = Teile + Verknüpfungen. Alle Stücklisten sind erfunden."""

# --- Familien (Kennungen für Adresszeile und Tests; die Namen stehen in FAMILIE_NAME) ---------------------------------------------------------
FAHRRAD, FEST, GESCHICHTET, BAUKASTEN, RAUTE = "fahrrad", "fest", "geschichtet", "baukasten", "raute"
FAMILIEN = (FAHRRAD, FEST, GESCHICHTET, BAUKASTEN, RAUTE)
FAMILIE_NAME = {
    FAHRRAD: "Fahrrad (Handbeispiel)",
    FEST: "Fester Fächer",
    GESCHICHTET: "Zufall, geschichtet",
    BAUKASTEN: "Baukasten (nur Normteile geteilt)",
    RAUTE: "Rautenkette (Gegenfall)",
}
DEFAULT_FAMILIE = FAHRRAD

# --- Regler ---------------------------------------------------------------------------------------------------------------------------------
C_MIN, C_MAX, DEFAULT_C = 2, 8, 3          # Fächer c: Kinder je Baugruppe (geschichtet: Mittel von 1..2c-1)
L_MIN, L_MAX, DEFAULT_L = 3, 20, 6         # Ebenen L (Rautenkette: Rauten k = L); Aufwand der Erzeugung O(L * Breitengrenze * c), unter 0,05 s
S_MIN, S_MAX, DEFAULT_S = 8, 60, 12        # Teile je Ebene beim festen Fächer; S_MIN >= C_MAX, sonst gäbe es keine c verschiedenen Kinder
RHO_OPTIONS = (0.25, 0.5, 1.0, 2.0)        # Ebenenbreite rho: Ebenengröße = rho * Größe der Vorebene * c (mindestens c, höchstens CAP)
DEFAULT_RHO = 1.0
SKIP_OPTIONS = (0.0, 0.05, 0.1, 0.2, 0.4)  # Wahrscheinlichkeit, dass ein Kind aus der übernächsten Ebene kommt (Ebenensprung)
DEFAULT_SKIP = 0.2
DENSITY_OPTIONS = (0.0, 0.25, 0.5, 1.0)   # Anteil der Teile mit Bestand (5 oder 20 Stück); das Enderzeugnis hat nie Bestand
DEFAULT_DENSITY = 0.5
GLEICHSTAND = ("zufall", "nummer")
GLEICHSTAND_NAME = {"zufall": "zufällig", "nummer": "nach Teilenummer"}
DEFAULT_GLEICHSTAND = "zufall"
SEED_MAX, DEFAULT_SEED = 999999, 35

# --- feste Annahmen des Generators ----------------------------------------------------------------------------------------------------------
BEDARF = 10                                # Bedarf an Enderzeugnissen
BESTAND_GROESSEN = (5, 20)                 # Bestand eines Teils, falls es Bestand hat
CAP = 60                                   # Breitengrenze der geschichteten Stückliste (Teile je Ebene)
P_ZUKAUF = 0.15                            # Anteil Zukaufteile (ziehen keine Kinder) in den Ebenen 1 bis L-2; angehängte vaterlose Teile können ihnen Kinder geben
NORMTEILE = 12                             # Vorrat an Normteilen im Baukasten
P_BAUGRUPPE = 0.6                          # Baukasten: Wahrscheinlichkeit, dass ein Kind eine Baugruppe ist
SKIP_MESS = 0.2                            # Ebenensprung in den Messreihen der Experimente 2 und 4
RHO_REIHE = (2.0, 1.0, 0.5, 0.25)          # Reihe der Wiederverwendung im Experiment 2

# --- Rechenbudget (Komplexität am Reglermaximum als Kommentar) -------------------------------------------------------------------------------
UNFOLD_LIMIT = 300_000                     # so viele Besuche führt die App beim Auffalten wirklich aus (etwa 0,06 s lokal, 0,2 s in der Cloud); darüber nur Rechnung von unten
BAUMDENKEN_LIMIT = 20_000                  # Baumdenken wird nur gerechnet, wenn der aufgefaltete Baum höchstens so viele Besuche hat
ZEIT_LIMIT = 1_000_000                     # Wanduhr-Messung bis zu dieser Zahl Besuche (5 Wiederholungen, etwa 1 s lokal)
ZEIT_WIEDERHOLUNGEN = 5
N_LIVE = 40                                # Instanzen je Zelle der Live-Nachmessungen (Experiment 2 und 3)
DAG_ZEICHNUNG_MAX = 80                     # so viele Teile zeichnet die App als Graph

COLOR_ONE = "#2F6B65"
COLOR_SHARED = "#E4572E"
COLOR_LINE = "#4c78a8"
COLOR_OTHER = "rgba(150,150,150,0.55)"

PRESETS = {
    "Fahrrad (Handbeispiel)": {"familie": FAHRRAD},
    "Fester Fächer (c = 3, L = 8)": {"familie": FEST, "c": 3, "L": 8, "s": 12},
    "Baukasten (nur Normteile geteilt)": {"familie": BAUKASTEN, "c": 3, "L": 8},
    "Rautenkette (k = 10)": {"familie": RAUTE, "L": 10},
    "Zufallsstückliste": {"familie": GESCHICHTET, "c": 3, "L": 6, "rho": 1.0, "skip": 0.0, "density": 0.5},
    "Ohne Bestand": {"familie": GESCHICHTET, "c": 3, "L": 6, "rho": 1.0, "skip": 0.0, "density": 0.0},
}
PRESET_HELP = {
    "Fahrrad (Handbeispiel)": "Das erfundene Fahrrad: Fahrrad, Gabel, Laufrad, Halter und eine Schraube, die an drei Stellen sitzt. 7 Besuche gegen 11 Einheiten, Bestand 4 (Halter) und 35 (Schraube).",
    "Fester Fächer (c = 3, L = 8)": "Jedes Teil hat genau 3 Kinder, 8 Ebenen, 12 Teile je Ebene: Besuche (3^8 - 1) / 2 = 3280, wie viele Teile es auch gibt (Satz, Experiment 2).",
    "Baukasten (nur Normteile geteilt)": "Nur Normteile werden mehrfach verwendet: keine Explosion, Besuche liegen unter den Einheiten (Satz, Experiment 1). Ein Fall ohne Effekt.",
    "Rautenkette (k = 10)": "Gestapelte Mehrfachverwendung von Baugruppen: 2047 Besuche gegen 59 Einheiten. Hier explodiert die Auflösung als Baum.",
    "Zufallsstückliste": "Eine erfundene Zufallsstückliste (c = 3, 6 Ebenen, ρ = 1, ohne Ebenensprung, Bestandsdichte 0,5): Baumdenken weicht ab.",
    "Ohne Bestand": "Dieselbe Zufallsstückliste ohne Bestand: Baumdenken und die Rechnung im DAG geben dasselbe Netto (kein Bestand, der doppelt vergeben werden könnte). Ein Fall ohne Effekt.",
}
