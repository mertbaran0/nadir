"""43c: simetrik, Gumbel puanlı birleşik p (veri + n dünya)."""
import numpy as np

from cekirdek.birlesik_p import simetrik_genel_p


def test_sifirda_duzgun_ve_gecerli():
    rng = np.random.default_rng(0)
    ps = []
    for _ in range(2000):
        S = rng.gumbel(5, 1, size=(6, 41))
        ps.append(simetrik_genel_p(S)["p"])
    ps = np.array(ps)
    assert abs(np.mean(ps <= 0.05) - 2 / 41) < 0.015          # ayrık: P(p ≤ 0.05) = 2/41
    assert abs(ps.mean() - 21 / 41) < 0.02


def test_guclu_isaret_en_kucuk_p():
    rng = np.random.default_rng(1)
    S = rng.gumbel(5, 1, size=(6, 41))
    S[3, 0] += 15
    o = simetrik_genel_p(S)
    assert o["p"] == 1 / 41 and o["p_okt"][3] == 1 / 41


def test_esitlik_tutucu():
    S = np.ones((6, 41))
    assert simetrik_genel_p(S)["p"] == 1.0
