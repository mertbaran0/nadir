"""E4 (67. dal): değerlendirme yolu, kayıtlı 18. dal puanlarıyla 119/133 ve S5 sayımlarını yeniden üretir (veri yoksa
atlanır). Bağlı: gercek.agirlik_e4.
"""
import json
import os

import numpy as np
import pytest

KOK = os.path.join(os.path.dirname(__file__), "..")
VERI_VAR = pytest.mark.skipif(not os.path.exists(os.path.join(KOK, "data", "gercek", "derin_ag", "resimler.npz")),
                              reason="CNN resimleri yok (data/ git dışında)")


@VERI_VAR
def test_kayitli_puanlarla_119():
    from gercek.agirlik_e4 import degerlendir_puan
    P = np.load(os.path.join(KOK, "data", "gercek", "derin_ag", "puanlar.npz"))["tam"]
    d = degerlendir_puan(P)
    s = json.load(open(os.path.join(KOK, "data", "gercek", "derin_ag", "sonuc.json"), encoding="utf-8"))["tam"]
    assert len(d["bulunan"]) == 119 == len(s["bulunan"])
    assert (d["S5"]["B_ustu"], d["S5"]["C_ustu"]) == (37, 17)
