"""Katman 1 — beyaz gürültü: her hüzme, kanal ve örnek için bağımsız N(0, 1).
Tüm şiddet birimleri (S/N, parazit kσ) bu σ = 1'e göre tanımlıdır.
Bağlı: sentetik.tohum.
"""
from __future__ import annotations

import numpy as np

from sentetik.ayar import VektorAyari
from sentetik.tohum import katman_rng

KATMAN = "gurultu"


def beyaz(onceki: np.ndarray, ayar: VektorAyari) -> tuple[np.ndarray, dict]:
    delta = np.empty_like(onceki, dtype=np.float64)
    for k in range(onceki.shape[0]):
        delta[k] = katman_rng(ayar.ana_tohum, KATMAN, k).standard_normal(onceki.shape[1:])
    return delta, {"sigma": 1.0}
