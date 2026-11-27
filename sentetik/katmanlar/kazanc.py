"""Katman 6 — alıcı kazancı (ÇARPIMSAL): durağan bant geçirgen biçimi g₀(ν) × zamanla yavaş sürüklenme (1 + ε(t)).
Önceki her şeyi (gürültü, darbe, parazit) birlikte çarpar; Δ = önceki·g − önceki. Hüzme başına ayrı faz.
Bağlı: sentetik.tohum.
"""
from __future__ import annotations

from dataclasses import asdict

import numpy as np

from sentetik.ayar import VektorAyari
from sentetik.tohum import katman_rng

KATMAN = "kazanc"


def kazanc(onceki: np.ndarray, ayar: VektorAyari) -> tuple[np.ndarray, dict]:
    p = ayar.kazanc
    o = ayar.olcek
    f = o.frekanslar_mhz
    t = np.arange(onceki.shape[2]) * o.tsamp_s
    g0 = 1.0 + p.bant_egim * (f - f.mean()) / (o.f_ust_mhz - o.f_alt_mhz) \
        + p.dalga_genlik * np.sin(2 * np.pi * f / p.dalga_periyot_mhz)
    delta = np.empty_like(onceki, dtype=np.float64)
    fazlar = []
    for k in range(onceki.shape[0]):
        faz = float(katman_rng(ayar.ana_tohum, KATMAN, k).uniform(0, 2 * np.pi))
        eps = p.surukleme_genlik * np.sin(2 * np.pi * t / p.surukleme_periyot_s + faz)
        g = g0[:, None] * (1.0 + eps)[None, :]
        delta[k] = onceki[k] * g - onceki[k]
        fazlar.append(faz)
    return delta, {"parametreler": asdict(p), "fazlar": fazlar, "nonlinear": True}
