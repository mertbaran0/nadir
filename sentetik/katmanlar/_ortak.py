"""Parazit katmanlarının ortak yardımcısı: tek bir yersel desen, her hüzmeye ≈ 1 civarı küçük kazanç farkıyla yayılır.
Yersel parazit antenin her hüzmesine girer; gökteki kaynaklardan farkı budur (G1 stratejisinin dayanağı).
Bağlı: sentetik.tohum.
"""
from __future__ import annotations

import numpy as np

from sentetik.ayar import VektorAyari
from sentetik.tohum import katman_rng


def huzmelere_yay(desen: np.ndarray, ayar: VektorAyari, katman: str) -> tuple[np.ndarray, list[float]]:
    n = ayar.huzme.n
    kazanc = [float(katman_rng(ayar.ana_tohum, f"{katman}_huzme", k).normal(1.0, ayar.huzme.parazit_kazanc_sapma))
              for k in range(n)]
    return np.stack([g * desen for g in kazanc]), kazanc
