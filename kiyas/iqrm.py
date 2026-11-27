"""IQRM'nin (Morello, Rajwade & Stappers 2022) yeniden uygulaması — kıyas için rakip yöntem, resmî kod DEĞİL.
Algoritma (literatür taraması 2): gecikmeler k=1, k←max(⌊1.5k⌋, k+1) (k ≤ r, ±k); fark d_i = s_i − s_{i−k} (kenarda sınır
değeri); aykırı: d − medyan(d) > t·IQR/1.349 (üst kuyruk); oylama: seçmen j = clip(i−k); i, kendisine oy veren bir
seçmen kendisinin aldığından AZ oy vermişse işaretlenir. Hombal ve ark. 2026 ayarı: istatistik ACF1, r = kanalların
%10'u, t = 3, ~1 s bloklar; işaretlenen veri Gauss gürültüsüyle değiştirilir (kayıplı — rakibin davranışı).
VARSAYIM: ACF1 kanal ortalamasıyla değil, bloğun genel ortancasıyla merkezlenir (kaynakta açık değil; sabit seviyeli dar
bant parazitin görünmesi için). Bağlı: numpy.
"""
from __future__ import annotations

from collections import defaultdict

import numpy as np

BLOK_S = 1.0
YARICAP_ORAN = 0.10
ESIK = 3.0


def gecikmeler(yaricap: int) -> list[int]:
    out, k = [], 1
    while k <= yaricap:
        out.append(k)
        k = max(int(np.floor(1.5 * k)), k + 1)
    return out


def _aykiri(d: np.ndarray, esik: float) -> np.ndarray:
    q1, med, q3 = np.nanpercentile(d, [25, 50, 75])
    sig = (q3 - q1) / 1.349
    return (d - med) > esik * sig


def iqrm_maske(s: np.ndarray, yaricap: int, esik: float = ESIK) -> np.ndarray:
    s = np.asarray(s, dtype=np.float64)
    n = s.size
    alinan: dict[int, set[int]] = defaultdict(set)   # i → ona oy verenler
    verilen: dict[int, set[int]] = defaultdict(set)  # j → oy verdiği kanallar
    for k in gecikmeler(yaricap):
        for lag in (k, -k):
            j = np.clip(np.arange(n) - lag, 0, n - 1)
            d = s - s[j]
            for i in np.flatnonzero(_aykiri(d, esik)):
                alinan[int(i)].add(int(j[i]))
                verilen[int(j[i])].add(int(i))
    maske = np.zeros(n, dtype=bool)
    for i, secmenler in alinan.items():
        if any(len(verilen[j]) < len(secmenler) for j in secmenler):
            maske[i] = True
    return maske


def _acf1(blok: np.ndarray) -> np.ndarray:
    r = blok - np.median(blok)
    pay = np.sum(r[:, :-1] * r[:, 1:], axis=1)
    payda = np.sum(r * r, axis=1)
    return np.abs(np.where(payda > 0, pay / np.where(payda > 0, payda, 1.0), 0.0))


def iqrm_temizle(x: np.ndarray, geo, oran_dondur: bool = False, tohum: int = 0):
    x = np.array(x, dtype=np.float64, copy=True)
    n_c, n = x.shape
    L = max(int(round(BLOK_S / geo.tsamp_s)), 2)
    r = max(int(round(YARICAP_ORAN * n_c)), 1)
    rng = np.random.default_rng(tohum)
    isaretli = 0
    for a in range(0, n, L):
        blok = x[:, a:a + L]
        m = iqrm_maske(_acf1(blok), r)
        if m.any() and (~m).any():
            temiz = blok[~m]
            mu, sig = float(np.median(temiz)), float(1.4826 * np.median(np.abs(temiz - np.median(temiz))))
            blok[m] = rng.normal(mu, sig, size=(int(m.sum()), blok.shape[1]))
            isaretli += int(m.sum()) * blok.shape[1]
    return (x, isaretli / x.size) if oran_dondur else x
