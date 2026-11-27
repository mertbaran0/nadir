"""IQRM yeniden uygulaması: gecikme dizisi, aykırı kanalların işaretlenmesi, temiz veride düşük işaretleme oranı.
Bağlı: kiyas.iqrm.
"""
import numpy as np

from kiyas.iqrm import gecikmeler, iqrm_maske, iqrm_temizle
from moduller.rf.modul import RFGeometri
from sentetik.ayar import Olcek, ParazitK1, VektorAyari
from sentetik.uretec import uret

O = Olcek("t", 256, 1.024e-3, 10.0)
GEO = RFGeometri(O.tsamp_s, tuple(O.frekanslar_mhz))


def test_lags_match_reference():
    assert gecikmeler(10) == [1, 2, 3, 4, 6, 9]
    assert gecikmeler(5) == [1, 2, 3, 4]


def test_mask_flags_outlier_channels():
    s = np.ones(64)
    s[[5, 30, 31]] = 10.0
    m = iqrm_maske(s, yaricap=6, esik=3.0)
    assert set(np.flatnonzero(m)) == {5, 30, 31}


def test_clean_data_low_flag_rate_and_rfi_flagged():
    x = uret(VektorAyari(O, 3)).veri[0]
    _, oran = iqrm_temizle(x, GEO, oran_dondur=True)
    assert oran < 0.02
    s = uret(VektorAyari(O, 3, k1=(ParazitK1("dar", 2.0, 0.1),)))
    gercek = set(s.gercek["parazit_k1"]["k1"][0]["kanallar"])
    y, oran2 = iqrm_temizle(s.veri[0], GEO, oran_dondur=True)
    assert oran2 >= 0.08
    assert np.abs(y[sorted(gercek)].mean()) < 0.2
