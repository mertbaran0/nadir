"""75b (kör bütün motor + ağın ince ayarı) testleri, koddan önce (ön kayıt
docs/superpowers/specs/2026-12-10-kor-motor-75b-onkayit.md): kimliksiz tanının kimlik testini kullanmaması, eğitim kümesinin
yalnız d25–d32 olması, eğitim/doğrulama ayrımı, eklemenin motor yolundan geçmesi, tutarlılık denetimi.
Bağlı: gercek.kor_motor_75b, gercek.tam_motor_75.
"""
import numpy as np
import pytest

from testler.rf.test_parca_cekirdek import sentetik_parca
from testler.test_tam_motor_75 import _sahte_tablo

T_EVET = {"kimlik": "evet", "sinir": "hayir", "dm0": "hayir", "tek_kanal": "hayir"}


def test_kimliksiz_karar_kimlikten_bagimsiz():
    from gercek.kor_motor_75b import karar
    L = _sahte_tablo()
    h = dict(T_EVET, kimlik="hayir")
    assert karar(T_EVET, L, kimlikli=False) == karar(h, L, kimlikli=False)
    # kimlikli kararda sahte tablo kimlik = evet / hayır ile ayırır
    assert karar(T_EVET, L, kimlikli=True) == "H1"
    assert karar(h, L, kimlikli=True) != "H1"


def test_kimlikli_karar_tani_ile_ayni():
    from gercek.kor_motor_75b import karar
    from gercek.tam_motor_75 import KIMLIK
    from moduller.rf.tani import tani
    L = _sahte_tablo()
    o = {"dm": 570.0, "dm0_orani": 0.1, "en_parlak_kanal_payi": 0.05, "sinir": False}
    r = tani(o, KIMLIK, L=L)
    assert karar(r["testler"], L, kimlikli=True) == r["karar"]
    o["dm"] = 470.0
    r = tani(o, KIMLIK, L=L)
    assert karar(r["testler"], L, kimlikli=True) == r["karar"]


def test_egitim_isleri_yalniz_ayrilmis_dunyalar():
    from gercek.kor_motor_75b import DOGRULAMA_DUNYA, EGITIM_DUNYA, egitim_isleri, egitim_rol
    assert set(EGITIM_DUNYA) | set(DOGRULAMA_DUNYA) == set(range(25, 33))
    assert not set(EGITIM_DUNYA) & set(DOGRULAMA_DUNYA)
    isler = egitim_isleri(["a.fil", "b.fil"])
    assert isler and all(25 <= a[3] <= 32 for a in isler)
    assert {a[0] for a in isler} == {"tara", "ekle"}
    assert egitim_rol(25) == "egitim" and egitim_rol(31) == "dogrulama"
    with pytest.raises(ValueError):
        egitim_rol(33)


def test_ekleme_motor_yolundan_gecer():
    from gercek.kor_motor_75b import ekle_parca
    z, m, geo = sentetik_parca()
    r = ekle_parca(z, m, geo, 3000, 560.0, 25.0, _sahte_tablo())
    assert r is not None
    X, a = r
    assert X.shape == (2, 64, 64)
    assert abs(a["dm"] - 560.0) <= 15 and a["korunum"] < 1e-9
    assert "testler" in a


def test_tutarlilik_denetimi():
    from gercek.kor_motor_75b import tutarlilik
    assert tutarlilik({"esik": 6.911389924291013, "bulunan": 24})
    assert not tutarlilik({"esik": 6.95, "bulunan": 24})
    assert not tutarlilik({"esik": 6.911389924291013, "bulunan": 23})


def test_kollar_ayni_uygun_kume():
    from gercek.kor_motor_75b import kollar
    L = _sahte_tablo()
    sat = [{"dosya": "a", "rol": "T", "t_s": 1.0, "dm": 470.0, "snr": 8.0, "pN": 0.3, "pN2": 0.6, "testler": dict(T_EVET, kimlik="hayir")},
           {"dosya": "a", "rol": "ileri", "t_s": 2.0, "dm": 560.0, "snr": 9.0, "pN": 0.9, "pN2": 0.8, "testler": T_EVET}]
    k = kollar(sat, L)
    assert {r["t_s"] for r in k["E_k"]} == {r["t_s"] for r in k["E_kN"]} == {r["t_s"] for r in k["E_kN2"]}
    assert [r["puan"] for r in k["E_kN2"]] == [r["pN2"] for r in k["E_k"]]
    assert len(k["S_k"]) == 2 and [r["puan"] for r in k["S_k"]] == [8.0, 9.0]
    assert [r["t_s"] for r in k["E"]] == [2.0]          # kimlikli kol pencere dışını eler
