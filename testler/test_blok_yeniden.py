"""C3 (66. dal): blok yeniden örnekleme — blok saatleri (maske düşülür), Clopper–Pearson, yeniden örnekleme (tek bloğa
yığılmış adaylar aralığı genişletir), Arecibo S5 ve Lovell S2 sayımlarının yeniden üretimi (veri yoksa atlanır).
Bağlı: gercek.blok_yeniden.
"""
import json
import os

import numpy as np
import pytest

from gercek import blok_yeniden as B

KOK = os.path.join(os.path.dirname(__file__), "..")
VERI_VAR = pytest.mark.skipif(not os.path.exists(os.path.join(KOK, "data", "lovell", "ag", "puanlar_lovell_s2.npz")),
                              reason="sonuç dosyaları yok (data/ git dışında)")


def test_blok_saatleri():
    h = B.blok_saatleri(150.0, [(50.0, 70.0)], 60.0)
    assert np.allclose(h * 3600, [50.0, 50.0, 30.0])     # maske 50–70 iki bloğa 10’ar s düşer


def test_clopper_pearson():
    lo, hi = B.clopper_pearson(5, 10)
    assert abs(lo - 0.187086) < 1e-5 and abs(hi - 0.812914) < 1e-5
    assert B.clopper_pearson(0, 10)[0] == 0.0 and B.clopper_pearson(10, 10)[1] == 1.0


def test_yigilma_araligi_genisletir():
    n = 50
    kB = np.zeros(n, int); kC = np.zeros(n, int)
    kB[:30] = 1; kC[30:40] = 1                         # dağınık: 30 / 10
    dag, _ = B.ozet_kur(kB, kC, np.ones(n), np.zeros(n), 3, 1, 1, "dag", B=2000)
    kB2 = np.zeros(n, int); kC2 = np.zeros(n, int)
    kB2[0] = 30; kC2[1] = 10                           # aynı sayımlar iki bloğa yığılmış
    yig, _ = B.ozet_kur(kB2, kC2, np.ones(n), np.zeros(n), 3, 1, 1, "yig", B=2000)
    assert (yig["pi_blok"][1] - yig["pi_blok"][0]) > (dag["pi_blok"][1] - dag["pi_blok"][0])
    assert yig["genislik_orani_hiz"] > 2


ARECIBO_VAR = pytest.mark.skipif(not os.path.exists(os.path.join(KOK, "data", "gercek", "derin_ag", "resimler.npz")),
                                 reason="Arecibo resimleri yok (182 MB; pakette değil)")


@VERI_VAR
@ARECIBO_VAR
def test_sayimlar_onceki_kayitlarla_ayni():
    A = B.arecibo_tablo(60.0)
    assert (sum(A["kB"]), sum(A["kC"])) == (37, 17)
    L = B.lovell_tablo()
    s2 = json.load(open(os.path.join(KOK, "data", "gercek", "oz_kalibrasyon", "S2.json"), encoding="utf-8"))
    c = s2["sertifika"]["aileler"]["C"]
    assert sum(L["kB"]) + sum(L["kC"]) == c["sayim"]
    from cekirdek.kalibrasyon_denetci import _hiz_binom
    sa = sum(L["saat"])
    assert abs(_hiz_binom(sum(L["kB"]), 8 * sa, sum(L["kC"]), 4 * sa) - c["c_p"]) < 1e-12
