"""Geri bulma sınavı testleri (12. dal): ekleme listesi kurallara uyar ve tekrarlanabilir; saf gürültüye eklenen güçlü
darbe tam arama zinciriyle doğru zamanda bulunur, eklenmeyen yerde bulunmaz; McNemar ve S/N50 hesapları; kaldığı yerden."""
import numpy as np
import pytest

from gercek.geri_bulma import bulma_snr, ekleme_listesi, mcnemar_tek_yonlu, sinav, snr50
from moduller.rf.okuyucu import FilDosyasi
from sentetik.ayar import Olcek, VektorAyari
from sentetik.sigproc import fil_yaz, nicemle
from sentetik.uretec import uret


@pytest.fixture(scope="module")
def dosya_yolu(tmp_path_factory):
    o = Olcek("a", 64, 8.192e-05, 30.0, f_ust_mhz=1780.78125, f_alt_mhz=980.78125)
    u8, _ = nicemle(uret(VektorAyari(o, 8)).veri[0])
    u8[53:] = 0
    yol = str(tmp_path_factory.mktemp("g") / "puppi_57644_x.fil")
    fil_yaz(yol, u8, {"nchans": 64, "nbits": 8, "nifs": 1, "tsamp": o.tsamp_s, "fch1": o.fch1_mhz,
                      "foff": o.foff_mhz, "tstart": 57644.0})
    return yol


def test_ekleme_listesi_kurallar():
    kat = {"57644": [100.0, 200.0]}
    a = ekleme_listesi({"57644": 600.0}, kat, n_duzey=20)
    assert a == ekleme_listesi({"57644": 600.0}, kat, n_duzey=20)
    assert len(a) == 8 * 20
    assert sorted({e["snr"] for e in a}) == [6, 7, 8, 9, 10, 12, 15, 20]
    assert all(455 <= e["dm"] <= 645 and 1e-3 <= e["w_s"] <= 1e-2 for e in a)
    assert all(min(abs(e["tau"] - t) for t in kat["57644"]) > 2.0 for e in a)
    assert all(2.0 <= e["tau"] - e["ofset"] and e["tau"] <= 600.0 - 11.0 and 0.5 <= e["ofset"] <= 7.5 for e in a)


def test_guclu_darbe_bulunur(dosya_yolu):
    e = {"kimlik": "t", "gun": "57644", "tau": 9.0, "ofset": 4.0, "dm": 550.0, "w_s": 0.003,
         "f_merkez": 1450.0, "fwhm": 1000.0, "snr": 25.0}
    r = bulma_snr(FilDosyasi(dosya_yolu), e, ["ham", "svd_prizma"])
    assert r["ham"] > 15 and r["svd_prizma"] > 15
    e0 = dict(e, snr=0.0)
    r0 = bulma_snr(FilDosyasi(dosya_yolu), e0, ["ham"])
    assert r0["ham"] < 8  # eklenmeyen yerde güçlü aday yok (saf gürültü)


def test_mcnemar_ve_snr50():
    a = np.array([0, 0, 0, 0, 0, 1, 1], bool)
    b = np.array([1, 1, 1, 1, 0, 1, 1], bool)
    # uyumsuz çiftler: b>a 4, a>b 0 → p = 0.5^4
    assert mcnemar_tek_yonlu(a, b) == pytest.approx(0.0625)
    assert mcnemar_tek_yonlu(b, a) == pytest.approx(1.0)
    assert snr50([6, 8, 10], [0.0, 0.4, 0.8]) == pytest.approx(8.5)
    assert snr50([6, 8], [0.6, 0.9]) == 6.0
    assert np.isnan(snr50([6, 8], [0.1, 0.2]))


def test_sinav_devam(dosya_yolu, tmp_path):
    c = str(tmp_path / "g.csv")
    eks = ekleme_listesi({"57644": 30.0}, {}, n_duzey=1)[:2]
    assert sinav({"57644": dosya_yolu}, eks, ["ham"], c) == 2
    assert sinav({"57644": dosya_yolu}, eks, ["ham"], c) == 0
