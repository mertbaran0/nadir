"""Ekleme sınavı testleri: saf gürültülü sentetik .fil'e eklenen darbenin S/N'si ham yöntemde hedefe yakın; ortak zemin
eklenince zdmf onu siler ve S/N'yi korur; kaldığı yerden devam."""
import numpy as np
import pytest

from gercek.ekleme_sinavi import ekleme_listesi, olc, sinav
from moduller.rf.okuyucu import FilDosyasi
from sentetik.ayar import Olcek, VektorAyari
from sentetik.sigproc import fil_yaz, nicemle
from sentetik.uretec import uret


@pytest.fixture(scope="module")
def dosya_yolu(tmp_path_factory):
    o = Olcek("a", 64, 8.192e-05, 30.0, f_ust_mhz=1780.78125, f_alt_mhz=980.78125)
    u8, _ = nicemle(uret(VektorAyari(o, 8)).veri[0])
    u8[53:] = 0
    yol = str(tmp_path_factory.mktemp("e") / "puppi_57644_x.fil")
    fil_yaz(yol, u8, {"nchans": 64, "nbits": 8, "nifs": 1, "tsamp": o.tsamp_s, "fch1": o.fch1_mhz,
                      "foff": o.foff_mhz, "tstart": 57644.0})
    return yol


def test_ekleme_listesi_tekrarlanabilir():
    a = ekleme_listesi({"57644": 30.0}, n_dusuk=5, n_yuksek=3)
    b = ekleme_listesi({"57644": 30.0}, n_dusuk=5, n_yuksek=3)
    assert a == b and len(a) == 8
    assert all(20 <= e["dm"] <= 100 for e in a if e["tur"] == "dusuk")
    assert all(450 <= e["dm"] <= 650 for e in a if e["tur"] == "yuksek")


def test_ham_hedefe_yakin(dosya_yolu):
    e = {"kimlik": "t", "tur": "dusuk", "gun": "57644", "tau": 10.0, "dm": 50.0, "w_s": 0.003,
         "f_merkez": 1450.0, "fwhm": 1000.0, "snr": 15.0}
    r = olc(FilDosyasi(dosya_yolu), e, ["ham", "zdmf"])
    assert 10 < r["ham"] < 20 and r["zdmf"] > 0.5 * r["ham"]


def test_sinav_devam(dosya_yolu, tmp_path):
    c = str(tmp_path / "s.csv")
    eks = ekleme_listesi({"57644": 30.0}, n_dusuk=2, n_yuksek=1)
    assert sinav({"57644": dosya_yolu}, eks, ["ham"], c) == 3
    assert sinav({"57644": dosya_yolu}, eks, ["ham"], c) == 0
