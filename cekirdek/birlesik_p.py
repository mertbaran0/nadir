"""Simetrik birleşik p (43c): veri ve n sıfır dünyası değiş tokuş edilebilir bir küme olarak ele alınır; her bölümde
(oktav, bant…) kümenin kendisinden momentle uydurulan Gumbel kuyruğu sürekli puan verir; üye istatistiği en küçük puandır;
genel p, verinin bu istatistikteki sırasıdır (eşitlik tutucu). Neden: veri n dünyaya, dünyalar n−1 dünyaya karşı
sıralanınca eşit derecede uç dünyalardan "daha uç" sayılıyordu (43/43b P1). Alana bağımsız. Bağlı: numpy.
"""
from __future__ import annotations

import numpy as np

EULER = 0.5772156649015329


def simetrik_genel_p(S) -> dict:
    """S: (bölüm, 1 + n) S/N matrisi; sütun 0 veri. Döner: p (genel), p_okt (betimleyici ayrık bölüm p'leri), q (log kuyruk)."""
    S = np.asarray(S, float)
    nn = S.shape[1]
    m, s = S.mean(1, keepdims=True), S.std(1, ddof=1, keepdims=True)
    beta = np.maximum(s * np.sqrt(6) / np.pi, 1e-12)
    mu = m - EULER * beta
    q = np.log(np.maximum(-np.expm1(-np.exp(-(S - mu) / beta)), 1e-300))
    T = q.min(0)
    p = float((T <= T[0] + 1e-12).sum() / nn)
    p_okt = (1 + (S[:, 1:] >= S[:, [0]] - 1e-12).sum(1)) / nn
    return {"p": p, "p_okt": p_okt, "q": q, "T": T}
