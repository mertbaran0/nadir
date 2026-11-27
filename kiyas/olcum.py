"""Kıyas ölçütleri: darbenin bilinen yerinde S/N, tespit oranı (Fp, S/N ≥ 7), doğru geri kazanım (0.8–1.25 × referans),
şişme (> 1.25: parazitle karışmış) / yenme (< 0.8), kalan parazit (DM 0 serisinde > 5σ örnek).
Bağlı: moduller.rf.arama.
"""
from __future__ import annotations

import numpy as np

from moduller.rf.arama import _hazirla, dedisperse
from moduller.rf.ayarlar import KUTU_IZGARASI

TESPIT_SNR = 7.0
ALT, UST = 0.8, 1.25


def darbe_snr(x, geo, dm: float, t_varis_s: float, w_s: float) -> float:
    """Darbenin BİLİNEN yerinde ve DM'inde S/N: varışın çevresinde en uygun kutu (≤ 3W). Global en yüksek S/N, darbe
    yerine geride kalan bir parazit izini bulabileceği için kıyasta bu kullanılır."""
    r, sig = _hazirla(dedisperse(x, dm, geo), geo.tsamp_s)
    if sig == 0.0:
        return 0.0
    t0, wo = round(t_varis_s / geo.tsamp_s), w_s / geo.tsamp_s
    S = np.concatenate([[0.0], np.cumsum(r)])
    en = -np.inf
    for k in KUTU_IZGARASI:
        if k > max(3 * wo, 1):
            break
        lo, hi = max(t0 - k, 0), min(t0 + int(wo) + 1, r.size - k + 1)
        if hi > lo:
            en = max(en, float(((S[lo + k:hi + k] - S[lo:hi]) / (sig * np.sqrt(k))).max()))
    return en


def ozetle(snr: np.ndarray, snr_ref: np.ndarray) -> dict:
    snr, snr_ref = np.asarray(snr, float), np.asarray(snr_ref, float)
    oran = np.where(snr_ref > 0, snr / np.where(snr_ref > 0, snr_ref, 1.0), np.nan)
    return {
        "fp": float(np.mean(snr >= TESPIT_SNR)),
        "dogru_geri_kazanim": float(np.mean((oran >= ALT) & (oran <= UST))),
        "sisme": float(np.mean(oran > UST)),
        "yenme": float(np.mean(oran < ALT)),
    }


def kalan_parazit(x: np.ndarray, tsamp_s: float, sigma: float = 5.0, haric=()) -> int:
    """DM 0 (kanal ortalaması) serisinde > sigma·σ örnek sayısı; `haric` [a, b) pencereleri (darbe izleri) sayılmaz."""
    r, sig = _hazirla(np.asarray(x, dtype=np.float64).mean(axis=0), tsamp_s)
    if sig <= 0:
        return 0
    m = np.abs(r) > sigma * sig
    for a, b in haric:
        m[max(a, 0):max(b, 0)] = False
    return int(np.sum(m))
