"""46a kovalarda FDR (ön kayıt docs/superpowers/specs/2026-11-23-kova-fdr-onkayit.md): bölge başına sıfır dünya p'si
(en küçük 1/81) koşu düzeyinde FDR için çok kaba; bu yüzden sıfır kazançlar bölgenin kendi sıfır dağılımıyla (medyan, MAD)
normallenip koşudaki bütün bölgelerde havuzlanır (konformal p), sonra Benjamini–Hochberg uygulanır. Kova kuralı:
kalibrasyon yoksa K1/K2'ye terfi yok. Bağlı: numpy, cekirdek.kovalar.Bucket.
"""
from __future__ import annotations

import numpy as np

from cekirdek.kovalar import Bucket


def normalle(g: float, bos) -> tuple[float, np.ndarray]:
    """(verinin z'si, sıfırların z'leri); ölçek = sıfırların medyanı ve MAD'ı (MAD 0 ise std, o da 0 ise 1)."""
    b = np.asarray(bos, float)
    med = float(np.median(b))
    s = float(1.4826 * np.median(np.abs(b - med))) or float(np.std(b)) or 1.0
    return (float(g) - med) / s, (b - med) / s


def havuz_p(z: float, havuz) -> float:
    h = np.asarray(havuz, float)
    return float((1 + np.sum(h >= z)) / (h.size + 1))


def bh(p, q: float) -> np.ndarray:
    """Benjamini–Hochberg (1995): reddedilen hipotezlerin maskesi."""
    p = np.asarray(p, float)
    n = p.size
    if n == 0:
        return np.zeros(0, bool)
    sira = np.argsort(p, kind="stable")
    alt = np.flatnonzero(p[sira] <= q * np.arange(1, n + 1) / n)
    r = np.zeros(n, bool)
    if alt.size:
        r[sira[:alt[-1] + 1]] = True
    return r


def bolge_pleri(bolgeler: list[list[tuple[float, np.ndarray]]]) -> tuple[np.ndarray, np.ndarray]:
    """bolgeler[i][s] = (veri kazancı, sıfır kazançları) — i bölge, s şablon (her bölgede aynı şablon sırası).
    Döner: (bölge p'si = k · en küçük şablon p'si, 1'de kırpılmış; karar şablonunun sırası: en küçük p, eşitlikte en
    büyük kazanç)."""
    n_s = len(bolgeler[0])
    z = [[normalle(g, b) for g, b in r] for r in bolgeler]
    havuz = [np.concatenate([z[i][s][1] for i in range(len(bolgeler))]) for s in range(n_s)]
    p = np.array([[havuz_p(z[i][s][0], havuz[s]) for s in range(n_s)] for i in range(len(bolgeler))])
    g = np.array([[r[s][0] for s in range(n_s)] for r in bolgeler], float)
    karar = np.array([np.lexsort((-g[i], p[i]))[0] for i in range(len(bolgeler))])   # en küçük p, eşitlikte en büyük kazanç
    return np.minimum(n_s * p.min(1), 1.0), karar


def kova(reddedildi: bool, kitaplik_imzasi: bool, yerel_kabul: bool, kalibrasyon: str) -> Bucket:
    """Reddedildi (BH) → kitaplık imzasıysa K1, değilse K2. Reddedilmediyse yerel (bölge başına) kabul varsa K3, yoksa K4.
    Kalibrasyon "yok" ise BH reddi anlamsızdır: karar yalnız yerel kabule göre (K3 ya da K4)."""
    if reddedildi and kalibrasyon != "yok":
        return Bucket.K1 if kitaplik_imzasi else Bucket.K2
    return Bucket.K3 if yerel_kabul else Bucket.K4
