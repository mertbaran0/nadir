"""Katman 5 — kırmızı gürültü: tayfı P(f) ∝ f^(−α) olan, düşük frekanslarda güçlü gürültü; kanallar arası ortak kısım
oranı ρ ile ayarlanır (alıcı kaynaklı yavaş dalgalanmalar tüm kanalları birlikte etkiler). Hüzmeler bağımsızdır.
Bağlı: sentetik.tohum.
"""
from __future__ import annotations

import numpy as np

from sentetik.ayar import VektorAyari
from sentetik.tohum import katman_rng

KATMAN = "kirmizi"


def _renkli(rng: np.random.Generator, n: int, alfa: float, adet: int) -> np.ndarray:
    X = np.fft.rfft(rng.standard_normal((adet, n)), axis=1)
    f = np.fft.rfftfreq(n)
    sekil = np.zeros_like(f)
    sekil[1:] = f[1:] ** (-alfa / 2.0)
    x = np.fft.irfft(X * sekil, n=n, axis=1)
    return x / x.std(axis=1, keepdims=True)


def kirmizi(onceki: np.ndarray, ayar: VektorAyari) -> tuple[np.ndarray, dict]:
    p = ayar.kirmizi
    n_h, n_c, n_s = onceki.shape
    delta = np.empty_like(onceki, dtype=np.float64)
    for k in range(n_h):
        rng = katman_rng(ayar.ana_tohum, KATMAN, k)
        ortak = _renkli(rng, n_s, p.alfa, 1)
        kendi = _renkli(rng, n_s, p.alfa, n_c)
        x = np.sqrt(p.ortak_oran) * ortak + np.sqrt(1.0 - p.ortak_oran) * kendi
        delta[k] = p.genlik * x / x.std(axis=1, keepdims=True)
    return delta, {"alfa": p.alfa, "genlik": p.genlik, "ortak_oran": p.ortak_oran}
