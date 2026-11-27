"""47b ON/OFF dizisi: tarama başına 1024 kanallık (adım 512) bantlarda tepe z ölçüsü; gerçek ON/OFF etiketiyle 47a çekirdeğinin
işaretli z'si (DL τ², c = 3), 18 alternatif atamadan havuzlanmış p (46a) ve sınıf (hedefe bağlı / bilinmiyor). Neden: "hedefte
var, başka yerde yok" testini motorun ortak parçalarıyla yapmak. Bağlı: numpy, cekirdek.zaman_degisim.
"""
from __future__ import annotations

import itertools

import numpy as np

from cekirdek.zaman_degisim import dl_tau2

GEN, ADIM = 1024, 512
GERCEK = (0, 2, 4)
ATAMALAR = [a for a in itertools.combinations(range(6), 3) if a not in ((0, 2, 4), (1, 3, 5))]


def bant_olcu(X, gen: int = GEN, adim: int = ADIM, parti: int = 128) -> tuple[np.ndarray, np.ndarray, float]:
    """X: (zaman, kanal). Döner: y (bant,), se (bant,), korunum. y = ort_t max_k z_t,k (bandın kendi medyan/MAD'i)."""
    T, N = X.shape
    B = (N - gen) // adim + 1
    y, se, kor = np.empty(B), np.empty(B), 0.0
    for b0 in range(0, B, parti):
        b1 = min(B, b0 + parti)
        P = np.stack([np.asarray(X[:, b * adim:b * adim + gen], np.float64) for b in range(b0, b1)], 1)  # (T, b, gen)
        med = np.median(P, 2, keepdims=True)
        kal = P - med
        kor = max(kor, float(np.abs(P - (med + kal)).max()))
        mad = 1.4826 * np.median(np.abs(kal), 2, keepdims=True)
        m = (kal / np.where(mad > 0, mad, np.inf)).max(2)                # (T, b)
        y[b0:b1], se[b0:b1] = m.mean(0), m.std(0, ddof=1) / np.sqrt(T)
    return y, se, kor


def _tau2_ic(Y, SE, on) -> np.ndarray:
    """48: ON içi + OFF içi DL saçılması (bant başına, vektörel)."""
    w = 1.0 / SE ** 2
    Q = C = 0.0
    for g in (on, ~on):
        wg, yg = w[:, g], Y[:, g]
        m = (wg * yg).sum(1, keepdims=True) / wg.sum(1, keepdims=True)
        Q = Q + (wg * (yg - m) ** 2).sum(1)
        C = C + wg.sum(1) - (wg ** 2).sum(1) / wg.sum(1)
    return np.maximum(0.0, (Q - (Y.shape[1] - 2)) / C)


def etiket_z(Y, SE, on, tau: str = "dl") -> np.ndarray:
    """Y, SE: (bant, 6). İşaretli z = (m_ON − m_OFF)/√(v_ON + v_OFF); w = 1/(se² + τ²). tau="dl": τ² tüm 6 değerden
    (47b); tau="ic": ON içi + OFF içi (48)."""
    Y, SE = np.asarray(Y, float), np.maximum(np.asarray(SE, float), 1e-6)
    on = np.array([i in on for i in range(6)])
    if tau == "ic":
        t2 = _tau2_ic(Y, SE, on)[:, None]
    else:
        t2 = np.array([dl_tau2(Y[b], SE[b]) for b in range(len(Y))])[:, None]
    W = 1 / (SE ** 2 + t2)
    w1, w2 = W[:, on].sum(1), W[:, ~on].sum(1)
    m1, m2 = (W * Y)[:, on].sum(1) / w1, (W * Y)[:, ~on].sum(1) / w2
    return (m1 - m2) / np.sqrt(1 / w1 + 1 / w2)


def havuz_p(z, z0) -> np.ndarray:
    """Tek yönlü havuzlanmış konformal p: (1 + #{z0 ≥ z}) / (N0 + 1)."""
    s = np.sort(np.ravel(z0))
    return (1 + len(s) - np.searchsorted(s, np.asarray(z, float), "left")) / (len(s) + 1)


def iki_asama(z, z0, q: float) -> tuple[np.ndarray, np.ndarray]:
    """48: aşama 1 tüm havuzla BH; aşama 2 aşama 1'de reddedilen bantların alternatiflerini havuzdan çıkarıp p ve BH."""
    from cekirdek.zaman_degisim import bh
    z0 = np.asarray(z0, float)
    r1 = bh(havuz_p(z, z0), q)
    p = havuz_p(z, z0[~r1]) if r1.any() and (~r1).any() else havuz_p(z, z0)
    return p, bh(p, q)


def sinifla(Y, on) -> list[str]:
    """Her ON değeri tüm OFF değerlerinden büyükse hedefe bağlı, değilse bilinmiyor."""
    on = np.array([i in on for i in range(6)])
    Y = np.asarray(Y, float)
    return ["hedefe_bagli" if Y[b, on].min() > Y[b, ~on].max() else "bilinmiyor" for b in range(len(Y))]
