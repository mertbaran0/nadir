"""FRB ayırıcı tanı testleri: test sonuçları özelliklerden doğru çıkarılır; olabilirlik tabloları kalibrasyon kümelerinden
(Laplace) kurulur ve ön bilgi değerleri korunur; tipik gerçek darbe H1'e, sınıra denk gelen aday H3'e, DM 0'da güçlü
tek kanallı aday H2'ye gider."""
import numpy as np
import pytest

from gercek.hipotez_frb import HIPOTEZLER, olabilirlikler, sonuclar, tani


def _oz(dm=565.0, t=1003.0, sure=5000.0, dm0=0.1, tek=0.05, doy=0.0):
    return {"dm": dm, "t_s": t, "sure_s": sure, "dm0_orani": dm0, "en_parlak_kanal_payi": tek, "doygun_oran": doy}


def test_sonuclar():
    s = sonuclar(_oz())
    assert s == {"kimlik": "evet", "sinir": "hayir", "dm0": "hayir", "tek_kanal": "hayir", "doygunluk": "hayir"}
    assert sonuclar(_oz(t=4999.5))["sinir"] == "evet"                 # dosya sonuna 1 s'den yakın
    assert sonuclar(_oz(t=8.0 * 12207 * 655.36e-6 + 0.004))["sinir"] == "evet"   # parça sınırına 10 ms'den yakın
    assert sonuclar(_oz(dm=500.0, dm0=0.9, tek=0.5, doy=0.05)) == {"kimlik": "hayir", "sinir": "hayir", "dm0": "evet",
                                                                    "tek_kanal": "evet", "doygunluk": "evet"}


def test_olabilirlik_ve_tani():
    G = [_oz(t=100.5 + i) for i in range(50)]
    S = [_oz(dm=float(d), t=200.5 + i) for i, d in enumerate(np.linspace(455, 645, 50))]
    L = olabilirlikler(G, S)
    assert L["kimlik"]["H1"]["evet"] == pytest.approx(51 / 52)          # Laplace
    assert L["sinir"]["H3"]["evet"] == 0.95 and L["dm0"]["H2"]["evet"] == 0.8
    assert {h.ad for h in HIPOTEZLER} == {"H1", "H2", "H3", "H4"}
    assert tani(_oz(), L)["karar"] == "H1"
    r = tani(_oz(t=4999.6, dm=500.0), L)
    assert r["karar"] == "H3"
    r = tani(_oz(dm=480.0, dm0=0.9, tek=0.6, doy=0.1), L)
    assert r["karar"] in ("H2", "BILINMIYOR") and r["sonsal"]["H1"] < 0.05
