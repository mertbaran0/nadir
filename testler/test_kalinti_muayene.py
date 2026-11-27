"""42. dal: kalıntı muayenesi çekirdeği — Fisher birleştirme, deneysel p, Benjamini–Hochberg, bölgeler, bulgu sınıfı,
Laplace'lı desen tablosu ve teşhis. Bağlı: cekirdek.kalinti_muayene.
"""
from collections import Counter

import numpy as np
import pytest


def test_fisher_scipy_ile():
    from scipy import stats
    from cekirdek.kalinti_muayene import fisher_p
    for p in ([0.5, 0.5], [0.01, 0.2, 0.7, 0.9], [1e-6, 0.3, 0.3, 0.3]):
        assert abs(fisher_p(p) - stats.combine_pvalues(p, method="fisher").pvalue) < 1e-10


def test_deneysel_p():
    from cekirdek.kalinti_muayene import deneysel_p
    null = np.arange(99)
    assert deneysel_p(1000, null) == 1 / 100            # alt sınır 1/(n+1)
    assert deneysel_p(-5, null) == 1.0
    assert abs(deneysel_p(49.5, null) - 50 / 100) < 1e-12   # null ≥ 49.5: 50..98 → 49 değer → (1+49)/100


def test_bh():
    from cekirdek.kalinti_muayene import bh
    p = np.array([0.001, 0.008, 0.039, 0.041, 0.042, 0.06, 0.074, 0.205, 0.212, 0.216])
    assert bh(p, 0.05).tolist() == [True, True] + [False] * 8
    assert bh(np.array([]), 0.05).size == 0
    assert bh(np.array([[0.001, 0.9], [0.9, 0.9]]), 0.05).shape == (2, 2)


def test_bolgeler_4_komsu():
    from cekirdek.kalinti_muayene import bolgeler
    m = np.zeros((5, 4), bool)
    m[0, 0] = m[0, 1] = m[1, 1] = True
    m[3, 3] = True
    m[4, 2] = True                                       # çapraz komşu: ayrı bölge
    b = sorted(sorted(x) for x in bolgeler(m))
    assert b == [[(0, 0), (0, 1), (1, 1)], [(3, 3)], [(4, 2)]]
    assert bolgeler(np.zeros((3, 3), bool)) == []


def test_bulgu_sinifi():
    from cekirdek.kalinti_muayene import bulgu_sinifi
    null = np.random.default_rng(0).normal(1.0, 0.05, 200)
    assert bulgu_sinifi(0.3, null) == "bozuldu"
    assert bulgu_sinifi(1.0, null) == "korundu"
    assert bulgu_sinifi(0.94, null) == "belirsiz"             # 5. (≈0.918) ile 25. (≈0.966) yüzdelik arası
    assert bulgu_sinifi(float("nan"), null) == "belirsiz"


def test_desen_tablosu_laplace():
    from cekirdek.kalinti_muayene import desen_tablosu
    t = desen_tablosu({"A": Counter({"x": 3}), "B": Counter({"y": 1})}, ["x", "y", "z"])
    assert abs(t["A"]["x"] - 4 / 6) < 1e-12 and abs(t["A"]["z"] - 1 / 6) < 1e-12
    assert all(abs(sum(v.values()) - 1) < 1e-12 for v in t.values())


def test_teshis_ayirt_eder_ve_bilinmiyor_yarisir():
    from cekirdek.kalinti_muayene import desen_tablosu, teshis
    tablolar = {
        "desen": desen_tablosu({"H-darbe": Counter({"kbkk": 30}), "H-gurultu": Counter({"kkkk": 30})}, ["kbkk", "kkkk", "bbbb"]),
        "dm_isareti": desen_tablosu({"H-darbe": Counter({"pozitif": 30}), "H-gurultu": Counter({"sifir": 10, "pozitif": 10, "negatif": 10})},
                                    ["pozitif", "sifir", "negatif"]),
    }
    r = teshis({"desen": "kbkk", "dm_isareti": "pozitif"}, tablolar)
    assert r["karar"] == "H-darbe" and r["sonsal"]["H-darbe"] > 0.8
    r2 = teshis({"desen": "bbbb", "dm_isareti": "negatif"}, tablolar)     # hiç görülmemiş desen + negatif DM
    assert r2["sonsal"]["BILINMIYOR"] > r["sonsal"]["BILINMIYOR"]
    assert r2["en_ayirt_edici"] in ("desen", "dm_isareti")
