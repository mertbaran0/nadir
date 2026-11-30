"""73. dal erratumu (hakem raporu 5, Bulgu 1): listedeki MJD sütunu 57991'in gün kesridir; ön kayıtlı değerlendirme günü
eklemiyordu. Sonradan (kör olmayan) hizalama işlevlerinin saf sınamaları. Bağlı: gercek.bl73_sonradan."""
import numpy as np

from gercek import bl73_sonradan as Z


def test_gun_kesri_tam_mjd_olur():
    assert Z.tam_mjd(0.5776) == 57991.5776
    assert Z.tam_mjd(57991.5776) == 57991.5776          # zaten tam MJD ise dokunmaz


def test_eski_hata_gun_eklenmezse_hic_darbe_dusmez():
    t0, sure = 57991.5776041667, 1800.0
    kesir = [0.5776041667 + 100 / 86400]
    assert Z.taramaya_dusen(kesir, {"a": (t0, sure)}, gun_ekle=False) == []
    assert [(n, round(t, 3)) for n, t in Z.taramaya_dusen(kesir, {"a": (t0, sure)})] == [("a", 100.0)]


def test_eslesme_tolerans_ve_esik():
    ad = {"a": [{"t_s": 10.0, "w_s": 0.002, "snr": 9.0}, {"t_s": 20.0, "w_s": 0.002, "snr": 5.0}]}
    liste = [("a", 10.15), ("a", 20.0), ("a", 30.0)]
    assert Z.eslesen(liste, ad, esik=None) == [True, True, False]
    assert Z.eslesen(liste, ad, esik=6.0) == [True, False, False]
    assert Z.eslesen([("a", 10.25)], ad, esik=None) == [False]          # 0.2 s + w/2 dışında


def test_dogrusal_kayma_bulunur():
    t = np.linspace(0, 3000, 14)
    kayma = 9e-5 * t - 0.025
    a, b = Z.kayma_uydur(t, t + kayma)
    assert abs(a - 9e-5) < 1e-12 and abs(b + 0.025) < 1e-9


def test_rastlanti_payi_bos_adayda_sifir():
    ad = {"a": []}
    h = Z.rastlanti([("a", 5.0)], ad, {"a": 100.0}, esik=None, n=50, tohum=1)
    assert h.shape == (50,) and h.max() == 0


def test_dogrusal_esleme_ortak_darbelerden():
    """Listenin (gün kesri) taramaya çevrilmesi: ortak darbelerden t_tarama = a·g + b uydurulur."""
    g = np.array([0.0, 100.0, 300.0, 900.0])
    t = 16.0 + g * (1 - 9e-5)
    a, b = Z.esleme_uydur(g, t)
    assert abs(a - (1 - 9e-5)) < 1e-12 and abs(b - 16.0) < 1e-9
