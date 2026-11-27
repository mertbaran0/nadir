"""Kıyas testleri: parça sınırındaki çift adayın birleşmesi, bire bir eşleştirme, eşik eğrisi, ters kontrolden eşik seçimi."""
import numpy as np

from gercek.katalog import Darbe
from gercek.kiyas import Aday, birlestir, egri, eslestir, esik_sec


def _d(k, t, snr=8.0):
    return Darbe(k, "57644", 57644.4, t, 560.0, snr, 1)


def test_birlestir_yakin_adaylar_tek():
    a = [Aday(10.0, 560, 0.002, 9.0), Aday(10.01, 561, 0.002, 7.0), Aday(20.0, 560, 0.002, 8.0)]
    b = birlestir(a, bosluk_s=0.084)
    assert [(x.t_s, x.snr) for x in b] == [(10.0, 9.0), (20.0, 8.0)]


def test_eslestir_bire_bir_ve_tolerans():
    kat = [_d("B1", 10.0), _d("B2", 10.03), _d("B3", 50.0)]
    ad = [Aday(10.01, 560, 0.002, 12.0), Aday(50.2, 560, 0.002, 9.0), Aday(70.0, 560, 0.002, 8.0)]
    e = eslestir(kat, ad, tolerans_s=0.05)
    assert e["B1"].snr == 12.0 and "B2" not in e and "B3" not in e  # B3: 0.2 s uzak


def test_egri_ve_esik():
    kat = [_d("B1", 10.0), _d("B2", 30.0)]
    ad = [Aday(10.0, 560, 0.002, 12.0), Aday(30.0, 560, 0.002, 7.0), Aday(40.0, 560, 0.002, 6.5)]
    g = egri(kat, ad, [6.0, 8.0, 13.0])
    assert g[6.0] == {"bulunan": 2, "geri_kazanim": 1.0, "katalog_disi": 1}
    assert g[8.0] == {"bulunan": 1, "geri_kazanim": 0.5, "katalog_disi": 0}
    assert g[13.0]["bulunan"] == 0
    ters = [Aday(1.0, 500, 0.002, s) for s in (6.1, 6.5, 7.5, 9.0)]
    # 2 saatlik veri, saatte ≤ 1 yanlış alarm → en çok 2 ters aday eşiği aşabilir → 6.6'da yalnız 7.5 ve 9.0 aşar
    assert esik_sec(ters, sure_saat=2.0, saatte=1.0, izgara=np.arange(6.0, 12.01, 0.1)) == 6.6
    assert esik_sec(ters, sure_saat=1.0, saatte=1.0, izgara=np.arange(6.0, 12.01, 0.1)) == 7.6


def test_gecerlilik_kurallari():
    from gercek.kiyas import gecerli
    kw = dict(dm_aralik=(450.0, 650.0), w_max_s=0.0839, sure_s=100.0, f_ust=1774.5, f_alt=1149.5)
    assert gecerli(Aday(50.0, 560.0, 0.003, 9.0), **kw)
    assert not gecerli(Aday(50.0, 450.5, 0.003, 9.0), **kw)       # DM alt sınıra yapışık
    assert not gecerli(Aday(50.0, 649.5, 0.003, 9.0), **kw)       # DM üst sınıra yapışık
    assert not gecerli(Aday(50.0, 560.0, 0.0839, 9.0), **kw)      # en geniş kutu: tepe kapsanmıyor
    assert not gecerli(Aday(99.5, 560.0, 0.003, 9.0), **kw)       # süpürme (~1 s) dosya sonunu aşıyor
    assert gecerli(Aday(98.0, 560.0, 0.003, 9.0), **kw)
