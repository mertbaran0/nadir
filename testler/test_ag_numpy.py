"""Ağın numpy ileri geçişi (72. dal): yayımlanan .npz ağırlıklarıyla, torch olmadan, Colab'daki puanları (pA) yeniden üretir.
Bağlı: gercek.ag_numpy, data/model, data/lovell/ag.
"""
import os

import numpy as np
import pytest

from gercek import ag_numpy as A

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VERI = pytest.mark.skipif(not os.path.exists(os.path.join(KOK, "data", "lovell", "ag", "resimler_lovell.npz")),
                          reason="Lovell resimleri yok")


def test_evrisim_elle_hesapla():
    x = np.zeros((1, 1, 4, 4), np.float32)
    x[0, 0, 1, 1] = 1.0
    w = np.zeros((1, 1, 3, 3), np.float32)
    w[0, 0, 1, 1] = 2.0
    w[0, 0, 0, 0] = 1.0                               # (−1,−1) komşusu
    y = A.evrisim(x, w, np.zeros(1, np.float32))
    assert y[0, 0, 1, 1] == 2.0 and y[0, 0, 2, 2] == 1.0 and y.sum() == 3.0


def test_havuz_ve_softmax():
    x = np.arange(16, dtype=np.float32).reshape(1, 1, 4, 4)
    assert A.havuz(x).tolist() == [[[[5.0, 7.0], [13.0, 15.0]]]]
    p = A.olasilik(np.array([[0.0, np.log(3.0)]]), 1.0)
    assert abs(p[0] - 0.75) < 1e-12


@VERI
def test_lovell_puanlari_yeniden_uretilir():
    L = np.load(os.path.join(KOK, "data", "lovell", "ag", "resimler_lovell.npz"))
    P = np.load(os.path.join(KOK, "data", "lovell", "ag", "puanlar_lovell_s2.npz"))["pA"]
    i = np.random.default_rng(0).choice(len(P), 300, replace=False)
    p = A.pA(L["X"][i])
    assert np.max(np.abs(p - P[i])) < 1e-4
