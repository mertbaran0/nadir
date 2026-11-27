"""F6 (63. dal): yalnız-DM taban çizgisi — eşleştirme sayımı, kesin McNemar ve L1 kararı; 37. dalın toplu oranlarının
yeniden üretimi (veri yoksa atlanır). Bağlı: gercek.yalniz_dm.
"""
import os

import numpy as np
import pytest

from gercek import yalniz_dm as Y

VERI_VAR = pytest.mark.skipif(
    not os.path.exists(os.path.join(os.path.dirname(__file__), "..", "data", "lovell", "tani", "sonuc.json")),
    reason="Lovell tanı sonucu yok (data/ git dışında)")


def test_eslestir():
    tani = np.array([1, 1, 0, 0, 1], bool)
    taban = np.array([1, 0, 1, 1, 1], bool)
    e = Y.eslestir(tani, taban)
    assert (e["ikisi"], e["b"], e["c"], e["hicbiri"]) == (2, 2, 1, 0)


def test_mcnemar_kesin():
    assert Y.mcnemar_iki_yonlu(0, 0) == 1.0
    assert np.isclose(Y.mcnemar_iki_yonlu(4, 0), 0.125)
    assert np.isclose(Y.mcnemar_iki_yonlu(5, 0), 0.0625)
    assert np.isclose(Y.mcnemar_iki_yonlu(1, 6), Y.mcnemar_iki_yonlu(6, 1))


def test_L1_karari():
    assert Y.l1_karar({"b": 6, "c": 0, "p": 0.03}, {"b": 1, "c": 0}) == "TUTTU"
    assert Y.l1_karar({"b": 6, "c": 0, "p": 0.03}, {"b": 2, "c": 0}) == "TUTMADI"
    assert Y.l1_karar({"b": 0, "c": 0, "p": 1.0}, {"b": 0, "c": 0}) == "TUTMADI"
    assert Y.l1_karar({"b": 0, "c": 6, "p": 0.03}, {"b": 0, "c": 0}) == "TUTMADI"   # tanı daha çok "gerçek" diyor


@VERI_VAR
def test_lovell_toplu_oranlar_37_dal_ile_ayni():
    import json
    kok = os.path.join(os.path.dirname(__file__), "..")
    s = json.load(open(os.path.join(kok, "data", "lovell", "tani", "sonuc.json"), encoding="utf-8"))
    r = Y.lovell()
    assert np.isclose(r["G"]["tani_pay"], s["T1"]["pay"]) and np.isclose(r["S"]["tani_pay"], s["T2"]["pay"])
    assert np.isclose(r["S"]["taban_pay"], s["test_paylari"]["kimlik"]["S"])
