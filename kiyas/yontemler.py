"""Kıyaslanan parazit temizleme yöntemleri: ham, ZDMF (Men ve ark. 2019), IQRM (Morello ve ark. 2022, yeniden uygulama),
IQRM+ZDMF (Hombal ve ark. 2026'nın en iyisi) ve bizim korumalı RF zincirimiz. Hepsi aynı (kanal, örnek) girdiyi alır.
Bağlı: moduller.rf (bizim zincir), kiyas.iqrm.
"""
from __future__ import annotations

from typing import Callable

import numpy as np


def ham(x: np.ndarray, geo) -> np.ndarray:
    return np.array(x, dtype=np.float64, copy=True)


def zdmf(x: np.ndarray, geo=None) -> np.ndarray:
    """Sıfır-DM eşleşmiş süzgeci: her örnekte her kanaldan w_c·z(t); z = kanal ortalaması, w_c = Σ x_c z / Σ z²."""
    x = np.asarray(x, dtype=np.float64)
    z = x.mean(axis=0)
    zz = float(z @ z)
    if zz == 0.0:
        return x.copy()
    w = (x @ z) / zz
    return x - np.outer(w, z)


def iqrm(x: np.ndarray, geo) -> np.ndarray:
    from kiyas.iqrm import iqrm_temizle
    return iqrm_temizle(x, geo)


def iqrm_zdmf(x: np.ndarray, geo) -> np.ndarray:
    return zdmf(iqrm(x, geo), geo)


def rf_korumali(x: np.ndarray, geo, bilesenleri_dondur: bool = False, esikler: tuple[float, float] | None = None):
    """Bizim zincir: dar parazit → arka plan → korumalı geniş bant. Çıkarılan her şey bileşen olarak döner (atılmaz)."""
    from moduller.rf.ayristiricilar.arka_plan import ArkaPlan
    from moduller.rf.ayristiricilar.dar_parazit import DarParazit
    from moduller.rf.ayristiricilar.genis_parazit import GenisParazitKorumali

    kalan = np.array(x, dtype=np.float64, copy=True)
    bilesenler = []
    for d in (DarParazit(geo), ArkaPlan(geo), GenisParazitKorumali(geo, *(esikler or (None, None)))):
        if d.applicable(kalan)[0]:
            c = d.extract(kalan, {}).materialize()
            kalan = kalan - c
            bilesenler.append(c)
    return (kalan, bilesenler) if bilesenleri_dondur else kalan


def _zemin(ad: str) -> Callable:
    def f(x, geo):
        from moduller.rf.zemin import ayir
        return ayir(ad, x, geo)[0]
    f.__name__ = ad
    return f


def svd_zdmf(x: np.ndarray, geo) -> np.ndarray:
    """12. dal: önce SVD prizma (ortak zemin kipleri), sonra ZDMF; maskeli (sıfır) kanallar sıfır kalır."""
    from moduller.rf.zemin import ayir
    x = np.asarray(x, dtype=np.float64)
    y = zdmf(ayir("svd_prizma", x, geo)[0])
    y[~np.any(x != 0, axis=1)] = 0.0
    return y


YONTEMLER: dict[str, Callable] = {
    "ham": ham,
    "zdmf": zdmf,
    "iqrm": iqrm,
    "iqrm_zdmf": iqrm_zdmf,
    "rf_korumali": rf_korumali,
    # 11. dal: ortak zemin ayırma yöntemleri (moduller/rf/zemin.py; beyin fırtınası 1)
    **{ad: _zemin(ad) for ad in ("medyan_zemin", "komsu_fark", "svd_prizma", "hizli_avci", "kalbur", "etiketle")},
    "svd_zdmf": svd_zdmf,  # 12. dal
}
