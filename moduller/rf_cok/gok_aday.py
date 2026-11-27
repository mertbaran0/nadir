"""Gök adayı bulma: hüzme farkı verisinde (her hüzmeden hüzmeler arası ortanca çıkarılmış → ortak parazit büyük ölçüde
gider) tek darbe araması; kaynağın konumu θ, her hüzmedeki darbe kutusu toplamının B_k = g_k·R + G_k(θ)·S modeline
EKK uyumuyla bir ızgarada seçilir; darbe izinin (kanal, örnek) maskesi döner.
Bağlı: moduller.rf.arama, moduller.rf_cok.kazanc, sentetik.fizik.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from moduller.rf.arama import dedisperse, tek_darbe_ara
from moduller.rf_cok.ayarlar import GOK_SNR, THETA_IZGARA_ADIM_DERECE
from moduller.rf_cok.kazanc import parazit_kazanci
from sentetik.fizik import dm_gecikme_s

EN_FAZLA_ADAY = 3


@dataclass
class Aday:
    dm: float
    t0: int
    w: int
    snr: float
    huzme: int
    theta: np.ndarray
    iz: np.ndarray


def iz_maskesi(geo, dm: float, t0: int, w: int, n_s: int) -> np.ndarray:
    kay = np.rint(dm_gecikme_s(dm, geo.f, geo.f[0]) / geo.tsamp_s).astype(int)
    m = np.zeros((geo.f.size, n_s), dtype=bool)
    for c, k in enumerate(kay):
        a, b = max(t0 + k - w, 0), min(t0 + k + 2 * w, n_s)
        if b > a:
            m[c, a:b] = True
    return m


def _theta(x: np.ndarray, geo, g: np.ndarray, dm: float, t0: int, w: int, en_parlak: int) -> np.ndarray:
    """B_k (hüzme k'nin dedispers serisinde kutu toplamı) = g_k·R + G_k(θ)·S; ızgarada EKK kalıntısı en küçük θ.
    Hüzmeler bir doğru üzerindeyse dik yön ÖLÇÜLEMEZ (oranları değiştirmez, yalnız ölçeği S'ye karışır): eşitlikleri
    en parlak hüzmeye en yakın konumla bozmak için çok küçük bir uzaklık cezası eklenir."""
    tek = geo.tek()
    B = np.array([dedisperse(x[k], dm, tek)[t0:t0 + w].sum() for k in range(x.shape[0])])
    B = B - np.median([dedisperse(x[k], dm, tek)[max(t0 - 20 * w, 0):t0].mean() * w for k in range(x.shape[0])])
    lo = geo.konumlar.min(axis=0) - 2 * geo.sigma_b
    hi = geo.konumlar.max(axis=0) + 2 * geo.sigma_b
    xs = np.arange(lo[0], hi[0] + 1e-9, THETA_IZGARA_ADIM_DERECE)
    ys = np.arange(lo[1], hi[1] + 1e-9, THETA_IZGARA_ADIM_DERECE)
    en, en_t = np.inf, geo.konumlar[0]
    for tx in xs:
        for ty in ys:
            t = np.array([tx, ty])
            A = np.column_stack([g, geo.G(t)])
            coef, res, rank, _ = np.linalg.lstsq(A, B, rcond=None)
            if rank < 2 or coef[1] <= 0:
                continue
            k = float(np.sum((A @ coef - B) ** 2)) + 1e-9 * float(B @ B) * float(np.sum((t - geo.konumlar[en_parlak]) ** 2))
            if k < en:
                en, en_t = k, t
    return en_t


def gok_adaylari(x: np.ndarray, geo) -> list[Aday]:
    x = np.asarray(x, dtype=np.float64)
    n_h, n_c, n_s = x.shape
    g = parazit_kazanci(x)
    fark = x - np.median(x, axis=0)[None]
    tek = geo.tek()
    adaylar: list[Aday] = []
    maske = np.zeros((n_c, n_s), dtype=bool)
    for _ in range(EN_FAZLA_ADAY):
        en = None
        for k in range(n_h):
            d = np.where(maske, 0.0, fark[k])
            b = tek_darbe_ara(d, tek)
            if en is None or b.snr > en[0].snr:
                en = (b, k)
        b, k = en
        if b.snr < GOK_SNR:
            break
        theta = _theta(x, geo, g, b.dm, b.t0_ornek, b.w_ornek, k)
        iz = iz_maskesi(geo, b.dm, b.t0_ornek, b.w_ornek, n_s)
        adaylar.append(Aday(b.dm, b.t0_ornek, b.w_ornek, b.snr, k, theta, iz))
        maske |= iz
    return adaylar
