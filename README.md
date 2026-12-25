# Stücklisten-Explosion: Baum gegen DAG – Streamlit-Demo

**[→ Demo live ausprobieren](https://sebastianhanisch-stuecklisten-explosion-demo.streamlit.app/)** (Adresse `sebastianhanisch-stuecklisten-explosion-demo`). Quellcode: [github.com/sebastianhanisch-net/stuecklisten-explosion-demo](https://github.com/sebastianhanisch-net/stuecklisten-explosion-demo).

Stück der Bäume-Linie „Struktur und Suche“ in der „Konzepte“-Reihe für die Website „Sebastian Hanisch – Operations Research und Machine Learning“. Vehikel ist die **Stückliste**: sobald Teile mehrfach verwendet werden, ist sie kein Baum mehr, sondern ein **DAG** (gerichteter Graph ohne Kreise). Die Demo zählt in **zwei getrennten Einheiten**, den **Besuchen** eines naiven Auffaltens (jedes Vorkommen im aufgefalteten Baum) und den **Einheiten des DAG-Durchlaufs** (Teile plus Verknüpfungen), und prüft an erfundenen Stücklisten, wann die Besuche explodieren, wann nicht, und was „Baumdenken“ beim Bestand kaputt macht. Alle Stücklisten sind erfunden; die Zahlen gelten für die Generatoren dieser Demo, nicht für echte Stücklisten.

## Warum dieses Problem

Ein Fahrrad besteht aus Gabel, Laufrad und zwei Schrauben; Gabel und Laufrad brauchen ihrerseits Halter und Schrauben. Dieselbe Schraube sitzt an drei Stellen. Wer die Stückliste als Baum liest, besucht sie dreimal (7 Besuche), wer sie als DAG liest, einmal (11 Einheiten: 5 Teile und 6 Verknüpfungen). Beim Bruttobedarf ist das nur Rechenaufwand. Beim **Netto** wird es ein Fehler: der Bestand gehört dem **Teil**, nicht dem Vorkommen, und wer jedes Vorkommen einzeln gegen den vollen Bestand nettet, vergibt ihn mehrfach. Die Kernfrage: **wann ist der Baum eine brauchbare Näherung des DAG, und was kostet Baumdenken?**

## Modell

* **Stückliste:** Teile 0 bis n − 1, Teil 0 ist das Enderzeugnis (Bedarf 10 Stück); jede Verknüpfung hat eine Menge 1 bis 3; Blätter sind Zukauf- oder Normteile. Der Bestand gehört dem Teil, das Enderzeugnis hat nie Bestand (5 oder 20 Stück, Dichte als Regler).
* **Zähleinheiten, nie vermischt:** *Besuche naiv* = Vorkommen im aufgefalteten Baum = Wege vom Enderzeugnis (die Menge vervielfacht den Bedarf, nicht die Besuche); *Einheiten DAG* = Teile + Verknüpfungen; *Instanzen* (Zähler und Nenner stehen bei jeder Zählung).
* **Netto:** `N(p) = max(0, G(p) − B(p))`, `G(p) = D·[p = 0] + Σ Menge · N(Vater)`. Ein Durchlauf in **topologischer Reihenfolge** (kein Teil vor einem seiner Väter) löst das. **Low-Level-Code** = längster Weg in Kanten vom Enderzeugnis (Enderzeugnis = 0), nicht die kürzeste Tiefe.
* **Drei falsche Abläufe** (eigene Modellierungen von Fehlern, keine Aussage über echte Systeme): „verwerfen“ (später eintreffender Bedarf geht verloren), „ungenettet addieren“ (er wird addiert und ungenettet weitergereicht), **Baumdenken** (jedes Vorkommen nettet gegen den vollen Bestand). Die ersten beiden sind **reihenfolgeabhängig** (in jeder topologischen Reihenfolge richtig), Baumdenken **hängt nicht von der Reihenfolge ab**: wo es abweicht (möglich bei Bestand an mehrfach besuchten Teilen), weicht es in jeder Reihenfolge gleich ab; deckt der Bestand bei jedem solchen Teil den gesamten Bedarf, stimmt das Netto.
* **Generatoren (erfunden):** fester Fächer (jedes Teil genau c Kinder), geschichtet (Ebenengröße ρ · Vorebene · c, Zukauf 0,15, Ebenensprung, Obergrenze 60 Teile je Ebene, vaterlose Teile werden an ein Teil der Vorebene gehängt, auch an ein Zukaufteil, das dadurch doch Kinder bekommt: bei c = 3, L = 6, ρ = 1, ohne Sprung und den Zufalls-Seeds 0 bis 199 sind es 850 von 2961 Zukaufteilen), Baukasten (nur Normteile mehrfach verwendet), Rautenkette, und das Fahrrad als Handbeispiel. **Teilenummern steigen mit der Entwurfsebene**; beim zufälligen Gleichstand der Tiefenreihenfolge entscheidet ein Zufallsschlüssel, sonst die Teilenummer.
* Formeln: im Expander „📐 Mathematische Formulierung“ der App.

## Methodik

Fünf Experimente und ein Absatz. Jede Messung nennt ihre Zähleinheit; eingefrorene Raster stehen in `sle_tables.json` (Erzeuger `tools/sle_make_tables.py`, mit `--check` neu gerechnet), Live-Nachmessungen rechnen 40 Instanzen für die Einstellungen der Seitenleiste.

1. **Auflösen, Teil für Teil:** Besuche gegen Einheiten, Brutto, Bestand, Netto je Teil; bis 300 000 Besuche wird wirklich aufgefaltet und gezählt, darüber rechnet die App von unten (ein Merkzettel je Teil).
2. **Macht die Wiederverwendung die Explosion?** Fester Fächer (Satz), Faktor über ρ für 9 Zellen (c, L), **Zerlegung** durch Abschalten je einer Eigenschaft des Generators, Streuung des Faktors über Zufalls-Seed-Mengen, Rautenkette und Baukasten als Gegenfälle.
3. **Baumdenken:** Teil für Teil an der gewählten Stückliste, Nachzählen über 40 Instanzen, eingefrorenes Raster über Bestandsdichte.
4. **Absatz Reihenfolge:** Netto je Ablauf und Reihenfolge, eingefrorene Zählung über Ebenensprung, Ebenenzahl und Gleichstand.
5. **Wanduhr:** auf Knopfdruck, an einem festen Fächer mit höchstens 10^6 Besuchen, 5 Wiederholungen; die Zeit der aktuellen Stückliste ist eine Umrechnung, keine Messung. Sekunden sind nie Testwerte.

## Befunde (gemessen, keine Behauptungen)

Alle Werte mit den festen Zufalls-Seeds der Tabellen (`sle_tables.json`). Jede Zahl ist in `tests/test_claims.py` nachgerechnet. Die Einheit steht in jeder Zeile. **Sätze** folgen aus dem Bau der Generatoren und sind in den Tests als Identität geprüft; sie sind keine Messbefunde.

| Frage | Befund | Art |
|---|---|---|
| Fahrrad: Besuche und Einheiten | 7 Besuche gegen 11 Einheiten (5 Teile + 6 Verknüpfungen); Schraube 3 Wege; Low-Level-Code der Schraube 3, kürzeste Tiefe 1; Netto 10, 10, 10, 16, 43 | Handrechnung, Test |
| Fahrrad: drei falsche Abläufe | Schraube in Tiefenreihenfolge (Fahrrad, Gabel, Laufrad, Schraube, Halter): „verwerfen“ 0, „addieren“ 48, Baumdenken 13, richtig 43; Baumdenken liefert über alle Teile 59 statt 89 Stück Netto (33,7 % fehlen) | Handrechnung, Test |
| Fahrrad: alle 120 Reihenfolgen | 3 sind topologisch; „verwerfen“ ist genau in diesen 3 richtig, „addieren“ in 10 | Zählung |
| Fester Fächer | Besuche (c^L − 1)/(c − 1) in 480 von 480 Instanzen (48 Zellen aus c = 2, 3, 5, 8, L = 4, 8, 12 und je 4 Werten von s), unabhängig davon, wie viele Teile jede Ebene hat; die Einheiten wachsen mit s (c = 3, L = 8: Median 79 bei s = 3, 779 bei s = 60) | **Satz** (Prüfung des Generators) |
| Faktor über ρ, geschichtet | Faktor größter ÷ kleinster Median der Besuche über ρ = 2; 1; 0,5; 0,25 (Ebenensprung 0,2, 40 Instanzen je ρ): c = 3: 9,8 (L = 6), 15,6 (L = 10), 21,8 (L = 14); c = 5: 4,6; 4,1; 4,1; c = 8: 2,6; 2,1; 2,2 | gemessen, Generator |
| Der Faktor streut | gleiche Zelle, fünf getrennte Mengen zu je 40 Instanzen: c = 3, L = 10: 14,3 bis 18,3; c = 3, L = 14: 19,5 bis 41,9 | gemessen |
| Woher der Faktor kommt (c = 3, L = 14) | Standard 21,8; ohne Zukauf 14,1; fester Fächer 14,5; ohne Zukauf und fester Fächer 8,8; ohne Zukauf, Sprung und Streuung 5,6; **ohne Anhängen vaterloser Teile 3,9**; alles Genannte abgeschaltet 1,00 (Satz: gleiche Besuchszahl (c^L − 1)/(c − 1) in allen ρ; die Stücklisten selbst sind verschieden); ohne Ebenensprung 125,2; alle Ebenen 60 Teile breit 1,1. Mittlerer Fächer der Teile in den Ebenen 0 bis 2: bei ρ = 2 6,8 / 6,7 / 3,4, bei ρ = 0,25 4,0 / 3,3 / 2,9; der Mittelwert über alle Teile bleibt bei 3,11 gegen 3,05 | Zerlegung durch Abschalten, **Ursache nicht bewiesen** |
| Rautenkette (k = 10) | 2047 Besuche gegen 59 Einheiten; Besuche 2^(k+1) − 1, Einheiten 6k − 1 für k = 1 bis 12 | **Satz**, Test |
| Baukasten (nur Normteile geteilt) | Besuche = Verknüpfungen + 1 in 320 von 320 Instanzen, also unter den Einheiten; Besuche ÷ Einheiten im Median 0,58 bis 0,81, größter Einzelwert 0,814 | **Satz** (Identität), Wertebereich gehört dem Generator |
| Baumdenken, ohne Bestand | weicht in 0 von 480 gerechneten Instanzen ab (Dichte 0) | gemessen |
| Baumdenken, mit Bestand | weicht in 1350 von 1440 gerechneten Instanzen ab (Dichten 0,25; 0,5; 1,0). c = 5, L = 6, ohne Sprung: in 60 von 60 bei jeder Dichte; Median der Abweichung (Summe der Beträge ÷ Summe des richtigen Netto, über die abweichenden) 6,6 % bei Dichte 0,25, 12,9 % bei 0,5, 31,2 % bei 1,0 | gemessen |
| Baumdenken liefert nie mehr als das richtige Netto | 0 von 1920 gerechneten Instanzen mit mehr | gemessen (Herleitung: Konvexität, im Expander der App) |
| Reihenfolge, topologisch | Zufällig gezogene topologische Reihenfolgen geben in 1440 von 1440 Instanzen dasselbe Netto | **Satz**, als Identität geprüft |
| Reihenfolge, Tiefenreihenfolge (Bestandsdichte 0,5) | c = 5, L = 6, Sprung 0,2, Gleichstand nach Teilenummer: nicht topologisch in 59 von 60 Instanzen, „verwerfen“ weicht in 59 ab, „addieren“ in 4; mit zufälligem Gleichstand 60 von 60 und 39 | gemessen |
| Reihenfolge, wo es **nicht** greift (Bestandsdichte 0,5; ohne Sprung ist die kürzeste Tiefe gleich der Ebene und jede Tiefenreihenfolge topologisch, die Null bei Sprung 0,05 folgt daraus, dass die Teilenummern des Generators mit der Entwurfsebene steigen) | L = 4 ohne Sprung: 0 von 60; L = 4, Sprung 0,05, Gleichstand nach Teilenummer: 0 von 60 (mit zufälligem Gleichstand 42 von 60); L = 6, Sprung 0,05, nach Teilenummer: 35 von 60 | gemessen |
| Reihenfolge ohne Bestand | „verwerfen“ weicht ohne Bestand in 59 von 60 ab (mit Bestand 59), „addieren“ in 0 (mit Bestand 4) | gemessen |

## Befunde und Korrekturen

Abweichungen von der Planung, die vor dem Bau stand (alles neu gemessen, anderer Generator, andere Zufalls-Seeds). **Entscheidungskriterium vor dem Lauf** (im Kopf von `tools/sle_make_tables.py`): ein Befund der Planung gilt als bestätigt, wenn die Neumessung dasselbe Vorzeichen und dieselbe Größenordnung zeigt; sonst wird er geändert.

* **Der Faktor über ρ ist nicht der mittlere Fächer.** Die Planung nannte den Faktor 36 (c = 3, L = 14) und erklärte ihn zunächst mit dem mittleren Fächer; mit dem mittleren Fächer der Tabelle (3,11 gegen 3,05) erklärt sich nur etwa der Faktor 1,3 (Abschätzung Fächer hoch Ebenenzahl; mit den Zahlen der Planung 1,7). Hier: 21,8 in der Tabelle, aber 19,5 bis 41,9 über fünf Zufalls-Seed-Mengen. Der Mittelwert des Fächers über alle Teile ist bei ρ = 2 und ρ = 0,25 fast gleich (3,11 gegen 3,05). Von den einzeln abgeschalteten Eigenschaften senkt das Abschalten des Anhängens vaterloser Teile den Faktor am stärksten (ohne: 3,9); der Ebenensprung wirkt gegenläufig (ohne ihn 125,2). **Ursache offen:** Abschalten ist keine Herleitung, die Wirkungen multiplizieren sich nicht einfach.
* **Kernbotschaft: Baum gegen DAG, Baumdenken und Explosionsgröße.** Die Reihenfolge ist nur ein Absatz mit Verweis; `wege-und-huelle-demo` steht beim Namen, nicht als Link. Der Befund der Planung, die Reihenfolge-Falle hänge vom Bestand ab, galt nur für „ungenettet addieren“ und Baumdenken: „verwerfen“ weicht ohne Bestand ebenso ab (59 von 60 gegen 59 von 60).
* **Drei Aussagen sind Sätze, keine Messbefunde:** fester Fächer (c^L − 1)/(c − 1), der Baukasten-Quotient unter 1 (Besuche = Verknüpfungen + 1), „jede topologische Reihenfolge gibt dasselbe Netto“. Sie stehen in der App als Sätze und werden als Identitäten geprüft.
* **Teilenummern:** aufsteigend nach Entwurfsebene; im Fall „zufälliger Gleichstand“ entscheidet ein Zufallsschlüssel. Die Planung sagte, die Teilenummern seien nicht nach Ebene sortiert; das stimmte für die Generatoren nicht.
* **„Sobald Ebenensprünge“ ist zu stark:** bei L = 4 ohne Sprung 0 von 60, mit Sprung 0,05 und Gleichstand nach Teilenummer ebenfalls 0 von 60; L = 6, Sprung 0,05: 35 von 60. Die Zelle c = 5, L = 6, Sprung 0,2 gibt 59 von 60 (Planung: 58 von 60, andere Zufalls-Seeds).
* **Baumdenken hängt nicht von der Reihenfolge ab** (wo es abweicht, weicht es in jeder Reihenfolge gleich ab; ohne Bestand weicht es gar nicht ab); nur „verwerfen“ und „ungenettet addieren“ sind reihenfolgeabhängig. Die Mediane gelten nur für die abweichenden Instanzen, der Bestand ist 5 oder 20 Stück gegen einen Bedarf von 10.

## Ehrliche Grenzen

* **Erfundene Generatoren.** Die Zahlen gelten für fester Fächer, geschichtet (Ebenengröße, Zukauf 0,15, Sprung, Obergrenze 60), Baukasten, Rautenkette und das Fahrrad. Echte Stücklisten sind nicht gemessen; keine Aussage über sie.
* **Baumdenken, „verwerfen“ und „addieren“ sind eigene Modellierungen** von Fehlern, keine Beobachtung bestimmter Systeme.
* **Kein Kreis, keine Varianten, keine Alternativstücklisten, kein Ausschuss;** ganzzahlige Mengen und Bedarfe.
* **Die Zerlegung des Faktors ist eine Zerlegung, keine Herleitung,** und der Faktor streut stark mit den Zufalls-Seeds.
* **Wanduhr:** nur diese Python-Implementierung auf dem jeweiligen Rechner; die Umrechnung auf die aktuelle Stückliste nimmt gleiche Kosten je Besuch an. Die Tests laufen ohne Browser (AppTest; CI unter Linux), die Darstellung im Browser und auf dem Handy prüfen sie nicht. Keine Zahl zur Wanduhr hier, weil Zeiten keine Testwerte sind.
* **Stücklisten-Explosion in der Praxis** (Dispositionssysteme, Losgrößen, Vorlaufzeiten) ist nicht Gegenstand; das Netto ist ein Durchlauf ohne Zeit.

## Verifikation

Die Suite hat 223 Tests (`pytest tests`).

- **Handwerte:** Fahrrad (Besuche, Einheiten, Wege, Brutto, Netto, Low-Level-Code, die drei Abläufe, alle 120 Reihenfolgen), Kette mit Menge 2, fester Fächer c = 3, L = 5, Rautenkette k = 1 bis 12 und k = 30, Baukasten, Kreiserkennung, geschichteter Generator mit festem Fächer bei schmaler Ebene (`tests/test_algorithm.py`).
- **Orakel gegen die Definition:** Aufzählung aller Wege (Besuche, Wege, Brutto), Fixpunkt-Iteration und Rekursion für das Netto, networkx `topological_generations` für den Low-Level-Code, zufällige topologische Reihenfolgen, eine zweite Umsetzung des Baumdenkens, 400 Zufallsinstanzen, absichtlicher Fehlerfinder am Fahrrad (`tests/test_oracle_stuecklisten_explosion.py`).
- **Randfälle und Verdikte:** ein Teil, zwei Teile, Bestand über Bedarf, Limits genau an der Grenze; jeder Zweig und jede genannte Zahl der Verdikte (`tests/test_edge_cases.py`, `tests/test_verdicts.py`).
- **Zahlen dieser README:** `tests/test_claims.py` rechnet jede Zahl nach; die eingefrorenen Tabellen werden mit `tools/sle_make_tables.py --check` komplett neu berechnet und verglichen, die schnellen Blöcke zusätzlich in `tests/test_tables.py`.
- **Presets und Layout:** vollständig, innerhalb der Reglergrenzen, zwei Fälle ohne Effekt (Baukasten, ohne Bestand), jeder Regler in `SETTING_SPECS`, jedes Preset setzt jeden Regler (`tests/test_presets.py`, `tests/test_layout.py`).
- **Oberfläche:** AppTest für jedes Preset, jede Familie, jede Auswahl, Ränder der Regler, ungültige Adresszeilen und die Live-Knöpfe, Footer, Laufzeit-Importe, Aktualisierung der Hilfsmodule (`tests/test_app.py`, `tests/test_app_zustaende.py`, `tests/test_footer.py`, `tests/test_runtime_imports.py`, `tests/test_modul_frisch.py`).
- **Zufall und Wortlaut:** `sle_rng.py` ist eine Kopie der Vorlage mit gespeichertem Hash (`tests/test_rng.py`); verbotene Wörter, Links, Umlaute (`tests/test_wording.py`).

## Dateistruktur

| Datei | Zweck |
|---|---|
| `.github/workflows/tests.yml` | CI: Push, Pull Request, wöchentlicher Canary |
| `.gitignore` | venv, Caches, Streamlit-Secrets |
| `.streamlit/config.toml` | Streamlit-Einstellungen (keine Nutzungsstatistik) |
| `app.py` | Streamlit-App (Aufbau nach DEMO-PLAYBOOK §2) |
| `modul_frisch.py` | lädt geänderte Hilfsmodule neu (Streamlit Cloud) |
| `requirements-dev.txt` | Laufzeit plus pytest und networkx (nur für die Gegenprobe) |
| `requirements.txt` | Laufzeit-Bibliotheken (ungepinnt) |
| `sle_bestand.py` | Bestand je Teil |
| `sle_brutto.py` | Besuche, Wege, Bruttobedarf, wirkliches Auffalten |
| `sle_constants.py` | Regler-Grenzen, feste Annahmen, Farben, Presets |
| `sle_evaluation.py` | Einstellungen, Analyse, Verdikte als reine Funktionen |
| `sle_generator.py` | die erfundenen Stücklisten (fester Fächer, geschichtet, Baukasten, Raute, Fahrrad) |
| `sle_layout.py` | Fester Kopf (Stylesheet) |
| `sle_llc.py` | Low-Level-Code |
| `sle_messung.py` | Messreihen der Experimente (reine Funktionen) |
| `sle_netto.py` | Netto, die drei falschen Abläufe |
| `sle_presets.py` | Permalink (Begrenzen), Presets, Zufalls-Seed-Button |
| `sle_rng.py` | SplitMix64, Kopie der Vorlage (Hash-Test) |
| `sle_stat.py` | Median |
| `sle_struktur.py` | Darstellung, Väter, topologische Reihenfolge, Tiefe |
| `sle_tables.py` / `sle_tables.json` | eingefrorene Messreihen und ihre Definition |
| `sle_visualization.py` | Plotly-Abbildungen (Achsen gesperrt) |
| `sle_zeit.py` | Wanduhr-Messung (nie Testwert) |
| `tools/sle_make_tables.py` | erzeugt und prüft (`--check`) die eingefrorenen Tabellen |
| `tests/` | Handwerte, Orakel, Randfälle, Verdikte, Zahlen der README, Tabellen, Presets, Layout, AppTest, Footer, Importe, Wortlaut |

## Bewusst nicht umgesetzt

* **Kreise und Rückkopplung in Stücklisten,** Alternativstücklisten und Varianten, Ausschuss und Ausbeute.
* **Losgrößen, Vorlaufzeiten und Terminrechnung.** Das Netto ist ein Durchlauf ohne Zeit.
* **Eine Wanduhr-Tabelle im README:** Zeiten sind eine Verteilung auf dem jeweiligen Rechner; sie stehen nur in der App, auf Knopfdruck.
* **Ein eigener Beweis der Ursache des Faktors über ρ.**

## Lokal ausführen

```bash
python3 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate

pip install -r requirements.txt
streamlit run app.py
```

## Tests ausführen

```bash
pip install -r requirements-dev.txt
pytest tests/ -v
```

Gebaut mit Streamlit und Plotly.

---

Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). Mehr zu den Demos: [Interaktive Demos](https://sebastianhanisch.net/demos.html).
