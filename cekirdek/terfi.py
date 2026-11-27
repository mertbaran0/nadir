"""46b terfi kuralı (ön kayıt docs/superpowers/specs/2026-11-23-terfi-onkayit.md): açıklanamayan (K4) üyelerin biçim
tanımlayıcılarını bağımsız gözlemler arasında kümeler; puan ≥ s0, açıklık ≥ 0.02 ve RMS uzaklık ≤ d0 ile bağlanan ≥ k
gözlemlik küme terfi önerisidir (insan onayı gerekir). s0 ve d0 yalnız sıfır gözlemlerle kalibre edilir. Alana bağımsız:
tanımlayıcıyı modül verir. Bağlı: numpy.
"""
from __future__ import annotations

import numpy as np

ACIKLIK = 0.02


def _bilesenler(n: int, kenar: list[tuple[int, int]]) -> list[list[int]]:
    ata = list(range(n))

    def bul(i):
        while ata[i] != i:
            ata[i] = ata[ata[i]]
            i = ata[i]
        return i
    for a, b in kenar:
        ata[bul(a)] = bul(b)
    g: dict[int, list[int]] = {}
    for i in range(n):
        g.setdefault(bul(i), []).append(i)
    return list(g.values())


def oneri(uyeler: list[tuple], s0: float, d0: float, k: int = 5, aciklik: float = ACIKLIK) -> list[dict]:
    """uyeler: [(gözlem kimliği, tanımlayıcı, puan[, tam biçim])]. Bağlama tanımlayıcıyla; önerilen biçim, varsa üyelerin
    tam biçimlerinin, yoksa tanımlayıcıların ortalaması. Döner: [{uyeler, bicim}], büyükten küçüğe."""
    sec = [(u[0], np.asarray(u[1], float), np.asarray(u[3] if len(u) > 3 else u[1], float)) for u in uyeler
           if u[2] >= s0 and float(np.ptp(u[1])) >= aciklik]
    if len(sec) < k:
        return []
    T = np.stack([t for _, t, _ in sec])
    tam = np.stack([b for _, _, b in sec])
    D = np.sqrt(((T[:, None, :] - T[None, :, :]) ** 2).mean(2))
    kenar = [(i, j) for i in range(len(sec)) for j in range(i + 1, len(sec)) if D[i, j] <= d0]
    out = []
    for b in _bilesenler(len(sec), kenar):
        gozlem = sorted({sec[i][0] for i in b})
        if len(gozlem) >= k:
            out.append({"uyeler": gozlem, "bicim": tam[b].mean(0)})
    return sorted(out, key=lambda o: -len(o["uyeler"]))


def d0_kalibre(kalibrasyon: list[tuple], izgara, boy: int, n_kampanya: int, tohum0: int, hedef: float,
               k: int = 5) -> tuple[float, float, dict]:
    """s0 = sıfır puanlarının 95. yüzdeliği; d0 = ızgarada, `boy` gözlemlik önyükleme kampanyalarında öneri olasılığını
    ≤ hedef tutan en büyük değer (hiçbiri tutmazsa ızgaranın en küçüğü ve tablo). Döner: (s0, d0, {d: olasılık})."""
    s0 = float(np.percentile([u[2] for u in kalibrasyon], 95))
    kampanyalar = [np.random.default_rng(tohum0 + b).choice(len(kalibrasyon), boy, replace=False)
                   for b in range(n_kampanya)]
    tablo = {}
    for d in izgara:
        tablo[float(d)] = float(np.mean([bool(oneri([kalibrasyon[i] for i in c], s0, float(d), k)) for c in kampanyalar]))
    uygun = [d for d, v in tablo.items() if v <= hedef]
    # tekdüzelik: d0'ın altındaki her değer de hedefi tutmalı (muhafazakâr)
    d0 = float(izgara[0])
    for d in sorted(tablo):
        if tablo[d] <= hedef:
            d0 = d
        else:
            break
    return s0, d0 if uygun else float(izgara[0]), tablo
