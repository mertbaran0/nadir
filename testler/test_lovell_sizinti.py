"""F2 (64. dal): Lovell sızıntı — liste (tekrarlanabilir, aralıklar), sızıntı kuralı, özet ve kapılar; sentetik pencerede
ölçüm (darbe C dönüşümünde dağılır, R'de dağılmaz, eklemesiz ölçümde sızıntı yok). Bağlı: gercek.lovell_sizinti.
"""
import numpy as np

from gercek import lovell_sizinti as L


def test_liste_tekrarlanabilir_ve_araliklar():
    sure = {"a.fil": 60.0, "b.fil": 60.0}
    l1, l2 = L.liste(sure), L.liste(sure)
    assert l1 == l2 and len(l1) == 200
    assert {e["snr"] for e in l1} == {8, 15, 30, 60, 120}
    for e in l1:
        assert 4.5 <= e["t"] <= 55.5 and 455 <= e["dm"] <= 645 and 1e-3 <= e["w_s"] <= 1e-2
        assert 80 <= e["fwhm"] <= 1000 and 9 <= e["dunya"] <= 16


def test_sizinti_kurali_ve_ozet():
    assert L.sizdi(6.0, 5.5) and not L.sizdi(5.9, 0.0) and not L.sizdi(8.0, 7.6)
    satir = [{"aile": "C", "snr": 8, "v": 7.0, "y": 0.0}, {"aile": "C", "snr": 15, "v": 0.0, "y": 0.0},
             {"aile": "R", "snr": 8, "v": 9.0, "y": 8.8}, {"aile": "C", "snr": 30, "v": 12.0, "y": 0.0}]
    o = L.ozet(satir)
    assert o["C"][8] == {"n": 1, "sizinti": 1} and o["C"][15]["sizinti"] == 0 and o["R"][8]["sizinti"] == 0
    k = L.kapilar(o)
    assert k["K1"]["sayim"] == 1 and k["K1"]["n"] == 2 and k["K1"]["karar"] == "TUTMADI"   # 1/2 > 4/80


def test_kapi_tavani():
    o = {"C": {8: {"n": 40, "sizinti": 3}, 15: {"n": 40, "sizinti": 2}}, "R": {8: {"n": 40, "sizinti": 0}, 15: {"n": 40, "sizinti": 4}}}
    k = L.kapilar(o)
    assert k["K1"]["karar"] == "TUTMADI" and k["K2"]["karar"] == "TUTTU"


def test_sentetik_pencere_donusumsuz_bulur_dunyalar_bozar():
    from moduller.rf.modul import RFGeometri
    geo = RFGeometri(7.68e-4, tuple(1732.0 - 2.0 * np.arange(200)))
    rng = np.random.default_rng(1)
    z = rng.normal(size=(200, int(8.0 / geo.tsamp_s)))
    m = np.ones(200, bool)
    e = {"dm": 560.0, "w_s": 0.003, "f_merkez": 1532.0, "fwhm": 1000.0, "snr": 30, "dunya": 9}
    vI, yI = L.olc_pencere(z, m, geo, e, "I")     # dönüşümsüz: darbe bulunmalı (ölçüm zincirinin sağlaması)
    vC, yC = L.olc_pencere(z, m, geo, e, "C")
    vR, yR = L.olc_pencere(z, m, geo, e, "R")
    assert vI >= 15 and L.sizdi(vI, yI)
    assert vC < vI / 2 and vR < vI / 2            # dünyalar dağılım süpürmesini bozar
    assert yI == yC == yR or max(yI, yC, yR) < 6.5
