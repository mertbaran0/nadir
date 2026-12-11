"""80. dal testleri: 64 grup seyreltmesi, iş listesinin kuruluşu (kümeler, pozitif denetim dosya/dünya kuralı, sağlamlık
seçimi), kapı kararının özetlenmesi ve F1 iki terimli fazlalık sınaması. Bağlı: gercek.zincir_a5."""
import os
import sys

import numpy as np
import pytest

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, KOK)

from gercek import zincir_a5 as Z  # noqa: E402


def test_seyrelt64_ortalama_ve_pasif():
    C, n = 128, 10
    x = np.arange(C * n, dtype=float).reshape(C, n)
    m = np.ones(C, bool)
    m[0:2] = False                         # ilk grubun iki kanalı da pasif
    f = 1700.0 - np.arange(C)
    xb, mb, fb = Z.seyrelt64(x, m, f)
    assert xb.shape == (64, n) and mb.shape == (64,) and len(fb) == 64
    assert not mb[0] and np.all(xb[0] == 0)
    assert mb[1] and np.allclose(xb[1], x[2:4].mean(0))
    assert fb[1] == pytest.approx(f[2:4].mean())


def test_pozitif_kural():
    P = Z.pozitif_isler(["a", "b", "c"])
    assert len(P) == 20
    assert P[0][:3] == ("ters", "a", 29) and P[1][:3] == ("ters", "b", 30) and P[10][:3] == ("dizi", "b", 31)
    assert P[0][3] == 80000 and P[19][3] == 80019


def test_karar_ozeti():
    kap = [{"kabul": False, "kazanc": 5.0}, {"kabul": True, "kazanc": 3.0}, {"kabul": True, "kazanc": 9.0},
           {"kabul": False, "kazanc": 20.0}]
    assert Z.karar_sablonu(kap) == "T2"
    assert Z.karar_sablonu([{"kabul": False, "kazanc": 1.0}] * 4) is None


def test_f1_fazlalik():
    assert Z.ikiterim_ust(2, 48, 0.05) > 0.5
    assert Z.ikiterim_ust(10, 48, 0.05) < 0.01
    assert Z.ikiterim_ust(0, 48, 0.05) == 1.0
