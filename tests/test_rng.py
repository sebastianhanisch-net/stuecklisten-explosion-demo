"""Eigene Kopie des SplitMix64-Zufallszahlenerzeugers: Anker der Referenzwerte und Kopierprüfung gegen den gespeicherten Hash."""

import hashlib
from pathlib import Path

from sle_rng import SplitMix64

ROOT = Path(__file__).resolve().parent.parent
# SHA-256 der Vorlage rng_splitmix64_exact.py (Zeilenenden auf LF vereinheitlicht), Stand der Kopie
HASH_VORLAGE = "d69b2b2fd67c1234cc0d79249676a662a2189d02803eea7d2edfb04b7a505a3f"


def test_kopie_ist_byte_gleich_der_vorlage():
    daten = (ROOT / "sle_rng.py").read_bytes().replace(b"\r\n", b"\n")
    assert hashlib.sha256(daten).hexdigest() == HASH_VORLAGE


def test_referenzwerte_von_splitmix64_bei_seed_0():
    r = SplitMix64(0)
    assert [r.next_u64() for _ in range(3)] == [0xE220A8397B1DCDAF, 0x6E789E6AA1B965F4, 0x06C45D188009454F]


def test_gleicher_seed_gleiche_folge_und_below_bleibt_im_bereich():
    a, b = SplitMix64(42), SplitMix64(42)
    assert [a.random() for _ in range(20)] == [b.random() for _ in range(20)]
    r = SplitMix64(1)
    assert all(0 <= r.below(7) < 7 for _ in range(500)) and all(0 <= r.random() < 1 for _ in range(500))
