"""F1 (62. dal): CNN için yan bant cetvelli sertifika — saf işlevler (değişke seçimi, birleşik aralık, makaleye yazma kuralı)
ve 18. dalın eşiklerinin yeniden üretimi (G0; veri yoksa atlanır). Bağlı: gercek.oz_kalibrasyon_cnn.
"""
import os

import numpy as np
import pytest

from gercek import oz_kalibrasyon_cnn as F

VERI_VAR = pytest.mark.skipif(
    not os.path.exists(os.path.join(os.path.dirname(__file__), "..", "data", "gercek", "derin_ag", "puanlar.npz")),
    reason="CNN puanları yok (data/ git dışında)")


def test_degiske_secimi():
    # (gün, t, dm) → değişke i, ii, iii'de sayılır mı
    assert F.degiskede("57644", 100.0, 615.0, "i")
    assert not F.degiskede("57644", 100.0, 615.0, "ii")
    assert not F.degiskede("57644", 100.0, 615.0, "iii")
    assert F.degiskede("57644", 5964.4, 480.0, "ii")
    assert not F.degiskede("57644", 5964.4, 480.0, "iii")
    assert F.degiskede("57645", 5964.4, 480.0, "iii")          # dosya sonu kuralı yalnız 57644
    assert F.degiskede("57644", 100.0, 611.9, "ii") and F.degiskede("57644", 100.0, 620.1, "ii")


def test_birlesik_aralik_gecerli_gunler():
    gunler = [{"durum": "gecerli", "C_sayim": 3, "C_saat": 2.0, "alt": 0.3, "ust": 4.4},
              {"durum": "gecerli", "C_sayim": 1, "C_saat": 2.0, "alt": 0.01, "ust": 2.8}]
    b = F.birlesik_aralik(gunler)
    from cekirdek.kalibrasyon_denetci import poisson_araligi
    lo, hi = poisson_araligi(4)
    assert b["durum"] == "gecerli"
    assert np.isclose(b["nokta"], 1.0) and np.isclose(b["alt"], lo / 4) and np.isclose(b["ust"], hi / 4)


def test_birlesik_aralik_aralikli_gun_birlesimi_alir():
    gunler = [{"durum": "aralikli", "C_sayim": 3, "C_saat": 2.0, "alt": 0.0, "ust": 9.0},
              {"durum": "gecerli", "C_sayim": 1, "C_saat": 2.0, "alt": 0.01, "ust": 2.8}]
    b = F.birlesik_aralik(gunler)
    assert b["durum"] == "aralikli" and b["alt"] == 0.0 and b["ust"] == 9.0


def test_yazma_kurali():
    assert F.yazma_kurali({"i": False, "ii": False, "iii": False}) == "ucunde_uyumsuz"
    assert F.yazma_kurali({"i": False, "ii": False, "iii": True}) == "yalniz_i_ii"
    assert F.yazma_kurali({"i": False, "ii": True, "iii": True}) == "yalniz_i_ii"
    assert F.yazma_kurali({"i": True, "ii": False, "iii": False}) == "uyumlu"


@VERI_VAR
def test_G0_esikler_ve_sayimlar_18_dal_ile_ayni():
    import json
    kok = os.path.join(os.path.dirname(__file__), "..")
    s = json.load(open(os.path.join(kok, "data", "gercek", "derin_ag", "sonuc.json"), encoding="utf-8"))
    for g, o in s["tam"]["gunler"].items():
        aile, _ = F.aile_gun(g)
        from cekirdek.kalibrasyon_denetci import esik_kur
        e = esik_kur(aile.esik_puan, aile.esik_saat)
        assert abs(e - o["esik"]) <= 1e-12
        assert int(np.sum(aile.esik_puan >= e)) == o["B_ustu"]
        assert int(np.sum(aile.denetim_puan >= e)) == o["C_ustu"]
