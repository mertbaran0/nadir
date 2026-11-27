"""Tarama testi: Arecibo düzenine benzer sentetik .fil'de parça sınırına (8 s) denk gelen darbe birleştirmeden sonra tek
aday; DM ve zaman doğru; ters yönde (negatif kontrol) aynı darbe eşiği aşmaz."""
import numpy as np
import pytest

from gercek.kiyas import aday_oku, birlestir
from gercek.tarama import tara
from sentetik.ayar import DarbeAyari, Olcek, VektorAyari
from sentetik.sigproc import fil_yaz, nicemle
from sentetik.uretec import uret


@pytest.fixture(scope="module")
def fil(tmp_path_factory):
    o = Olcek("arecibo_kucuk", 64, 8.192e-05, 20.0, f_ust_mhz=1780.78125, f_alt_mhz=980.78125)
    s = uret(VektorAyari(o, 4, darbeler=(DarbeAyari("frb", 560.0, 0.003, 40.0, ilk_varis_s=7.995),)))
    u8, _ = nicemle(s.veri[0])
    yol = str(tmp_path_factory.mktemp("fil") / "t.fil")
    fil_yaz(yol, u8, {"nchans": 64, "nbits": 8, "nifs": 1, "tsamp": o.tsamp_s, "fch1": o.fch1_mhz,
                      "foff": o.foff_mhz, "tstart": 57644.0})
    return yol


def test_sinirdaki_darbe_tek_aday(fil, tmp_path):
    c = str(tmp_path / "ileri.csv")
    tara(fil, c, "zdmf", "ileri")
    ad = [a for a in birlestir(aday_oku(c)) if a.snr >= 8.0]
    assert len(ad) == 1
    assert abs(ad[0].t_s - 7.9965) < 0.01 and abs(ad[0].dm - 560) < 10


def test_ters_yonde_darbe_yok(fil, tmp_path):
    c = str(tmp_path / "ters.csv")
    tara(fil, c, "zdmf", "ters")
    assert [a for a in aday_oku(c) if a.snr >= 8.0] == []
