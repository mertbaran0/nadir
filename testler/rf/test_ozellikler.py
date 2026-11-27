"""RF bileşen özellikleri (bakış açıları) testleri: sonlu ve sabit uzunluk; her bakış açısı beklenen türü ayırır."""
import numpy as np
import pytest

from moduller.rf.modul import RFGeometri
from moduller.rf.ozellikler import GRUPLAR, OZELLIK_ADLARI, ozellikler
from sentetik.ayar import DarbeAyari, Olcek, ParazitK1, VektorAyari
from sentetik.uretec import uret

O = Olcek("k8", 256, 1.024e-3, 8.0)
GEO = RFGeometri(O.tsamp_s, tuple(O.frekanslar_mhz))


def _katman(ad, **kw):
    s = uret(VektorAyari(O, 11, **kw))
    rng = np.random.default_rng(5)
    return s.katmanlar[ad][0] + 0.2 * rng.normal(size=(O.n_kanal, O.n_ornek))


def _oz(x):
    return dict(zip(OZELLIK_ADLARI, ozellikler(x, GEO)))


@pytest.fixture(scope="module")
def ornekler():
    return {
        "dar": _oz(_katman("parazit_k1", k1=(ParazitK1("dar", 2.0, 0.05),))),
        "genis": _oz(_katman("parazit_k1", k1=(ParazitK1("genis", 2.0, 0.02),))),
        "frb": _oz(_katman("darbe", darbeler=(DarbeAyari("frb", 300.0, 0.005, 40.0, ilk_varis_s=3.0),))),
        "pulsar": _oz(_katman("darbe", darbeler=(DarbeAyari("pulsar", 50.0, 0.01, 60.0, periyot_s=0.5, sayi=15),))),
    }


def test_uzunluk_ve_gruplar_tutarli():
    assert len(OZELLIK_ADLARI) == len(set(OZELLIK_ADLARI))
    assert sorted(sum(GRUPLAR.values(), [])) == sorted(OZELLIK_ADLARI)


def test_sonlu_ve_sabit_uzunluk(ornekler):
    for o in ornekler.values():
        assert len(o) == len(OZELLIK_ADLARI) and all(np.isfinite(v) for v in o.values())


def test_sifir_bilesen_sonlu():
    v = ozellikler(np.zeros((O.n_kanal, O.n_ornek)), GEO)
    assert v.shape == (len(OZELLIK_ADLARI),) and np.all(np.isfinite(v))


def test_gurultusuz_model_bileseni_sonlu():
    s = uret(VektorAyari(O, 2, darbeler=(DarbeAyari("frb", 100.0, 0.004, 30.0, ilk_varis_s=2.0),)))
    assert np.all(np.isfinite(ozellikler(s.katmanlar["darbe"][0], GEO)))


def test_frekans_bakisi_dar_parazit(ornekler):
    assert ornekler["dar"]["frekans_doluluk"] < 0.2 < ornekler["genis"]["frekans_doluluk"]


def test_zaman_bakisi_genis_parazit(ornekler):
    assert ornekler["genis"]["zaman_doluluk"] < 0.2 < ornekler["dar"]["zaman_doluluk"]


def test_dispersiyon_bakisi(ornekler):
    assert ornekler["frb"]["disp_ustunluk"] > 0.5
    assert abs(ornekler["genis"]["disp_ustunluk"]) < 0.1
    assert ornekler["frb"]["disp_log_dm"] > np.log1p(100)


def test_periyodiklik_bakisi(ornekler):
    assert ornekler["pulsar"]["per_guc"] > ornekler["frb"]["per_guc"] + 1.0
    assert ornekler["pulsar"]["per_log_periyot"] == pytest.approx(np.log10(0.5), abs=0.05)


def test_olcek_bagimsiz_oranlar(ornekler):
    x = _katman("parazit_k1", k1=(ParazitK1("dar", 2.0, 0.05),))
    a, b = _oz(x), _oz(3.0 * x)
    for k in OZELLIK_ADLARI:
        if k != "genlik_log":
            assert a[k] == pytest.approx(b[k], abs=1e-6), k
