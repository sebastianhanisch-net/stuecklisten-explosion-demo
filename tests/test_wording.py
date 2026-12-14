"""Wortregeln des Portfolios: nicht „trägt/tragen“, nicht „Schwanz“ (Tail), keine Umgebungsaussage „läuft lokal“, „Zufalls-Seed“ nie „Saatwert“, keine Links auf unveröffentlichte Demos."""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATEIEN = ["README.md", "app.py", *(p.name for p in sorted(ROOT.glob("sle_*.py")))]
VERBOTEN = [r"\btr[äa]gt\b", r"\btragen\b", r"\btragende\w*", r"Schwanz", r"läuft lokal", r"lokal läuft", r"Saatwert"]


def _text(name):
    return (ROOT / name).read_text(encoding="utf-8")


def test_keine_verbotenen_woerter():
    treffer = []
    for name in DATEIEN:
        for muster in VERBOTEN:
            for m in re.finditer(muster, _text(name), flags=re.IGNORECASE):
                treffer.append((name, m.group(0)))
    assert not treffer, treffer


def test_keine_links_auf_andere_unveroeffentlichte_demos():
    """Die Reihe ist unveröffentlicht: andere Demos stehen beim Namen, nie als Link (die einzigen Links gehen auf die Portfolio-Seite und das eigene Repo)."""
    for name in ("README.md", "app.py"):
        for ziel in re.findall(r"\]\((https?://[^)\s]+)\)", _text(name)):
            assert ziel.startswith("https://sebastianhanisch.net") or ziel.startswith("https://sebastianhanisch-stuecklisten-explosion-demo.streamlit.app") or ziel == (
                "https://github.com/sebastianhanisch-net/stuecklisten-explosion-demo"
            ), (name, ziel)


def test_keine_geplant_zusaetze_und_keine_neuheitsbehauptungen():
    for name in ("README.md", "app.py"):
        t = _text(name).lower()
        for wort in ("geplant", "erstmals", "neuartig", "noch nie gezeigt"):
            assert wort not in t, (name, wort)


def test_echte_umlaute_im_readme_und_in_der_app():
    for name in ("README.md", "app.py"):
        t = _text(name)
        assert not re.search(r"\b(waehrend|fuer|Stueck|Baeume|Staerke|Faecher|Verknuepfung)\w*", t), name
