"""Parazitin hüzme kazançları g_k: yersel parazit tüm hüzmelere yaklaşık aynı girer (g ≈ 1), küçük farklar veriden
kestirilir. Güçlü ortak parazit ZAMANLARI (geniş bant) ve KANALLARI (dar bant), kanal/zaman ortalamasıyla seçilir — tek
örnek gürültüsü seçime girmesin (seçim yanlılığı); orada hüzme kovaryansının ilk özvektörü ∝ g (bağımsız gürültü yalnız
σ²·I ekler, yönü değiştirmez). Ortalama 1'e normalize. Bağlı: numpy, moduller.rf_cok.ayarlar.
"""
from __future__ import annotations

import numpy as np

from moduller.rf_cok.ayarlar import KAZANC_SIGMA


def _guclu(seri: np.ndarray) -> np.ndarray:
    r = seri - np.median(seri)
    sig = 1.4826 * float(np.median(np.abs(r)))
    return np.abs(r) > KAZANC_SIGMA * sig if sig > 0 else np.zeros(seri.shape, bool)


def parazit_kazanci(x: np.ndarray) -> np.ndarray:
    x = np.asarray(x, dtype=np.float64)
    n_h = x.shape[0]
    ortanca = np.median(x, axis=0)                 # (kanal, zaman): gök kaynağı çoğu hüzmede zayıf → girmez
    zaman = _guclu(ortanca.mean(axis=0))           # geniş bant parazit anları
    kanal = _guclu(ortanca.mean(axis=1))           # dar bant parazit kanalları
    parcalar = []
    if zaman.sum() >= 3:
        parcalar.append(x[:, :, zaman].reshape(n_h, -1))
    if kanal.sum() >= 1:
        parcalar.append(x[:, kanal, :].reshape(n_h, -1))
    if not parcalar:
        return np.ones(n_h)
    Xs = np.concatenate(parcalar, axis=1)
    _, v = np.linalg.eigh(Xs @ Xs.T)
    g = np.abs(v[:, -1])
    return g / g.mean()
