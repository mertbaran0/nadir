"""Kalibrasyon denetçisi (41. dal): eşik kuralı, binom, KS, Poisson aralığı, üç geçerlilik sınaması ve karar döngüsü.
Mevcut gercek/ fonksiyonlarıyla ve scipy ile birebirlik. Bağlı: cekirdek.kalibrasyon_denetci.
"""
import numpy as np
import pytest


def _aile(ad="C", kB=3, sB=3.97, kC=8, sC=1.99, sizinti=(2, 80), alet=True, rng_seed=0, denetim=True, n_alt=300):
    from cekirdek.kalibrasyon_denetci import Aile
    rng = np.random.default_rng(rng_seed)
    esik = np.concatenate([rng.uniform(0, 0.5, n_alt), np.full(kB, 0.99)])
    den = np.concatenate([rng.uniform(0, 0.5, n_alt // 2), np.full(kC, 0.99)]) if denetim else None
    ag = rng.normal(6.4, 0.2, 400) if alet else None
    ad_ = rng.normal(6.4, 0.2, 400) if alet else None
    return Aile(ad=ad, yok_ettigi=("dagilmis_darbe",), esik_puan=esik, esik_saat=sB, denetim_puan=den,
                denetim_saat=sC if denetim else 0.0, sizinti=sizinti, alet_gercek=ag, alet_dunya=ad_,
                alet_gercek_saat=10.0 if alet else 0.0, alet_dunya_saat=10.0 if alet else 0.0)


def test_esik_kur_puan_esigi_ile_ayni():
    from cekirdek.kalibrasyon_denetci import esik_kur
    from gercek.siniflandirici import puan_esigi
    p = np.random.default_rng(0).uniform(size=500)
    for saat in (0.5, 3.7, 10.0, 600.0):
        assert esik_kur(p, saat) == puan_esigi(p, saat)


def test_binom_ayni():
    from cekirdek.kalibrasyon_denetci import binom_iki_yonlu
    from gercek.dunya_analiz import binom_cift_yonlu
    for k, n, p in ((3, 11, 0.666), (8, 11, 0.333), (0, 0, 0.5), (12, 49, 0.25)):
        assert abs(binom_iki_yonlu(k, n, p) - binom_cift_yonlu(k, n, p)) < 1e-12


def test_ks_ve_poisson_scipy_ile():
    from scipy import stats
    from cekirdek.kalibrasyon_denetci import ks_iki_ornek, poisson_araligi
    rng = np.random.default_rng(1)
    x, y = rng.normal(size=300), rng.normal(0.3, size=400)
    assert abs(ks_iki_ornek(x, y) - stats.ks_2samp(x, y, method="asymp").pvalue) < 1e-6
    for k in (0, 1, 8, 37):
        lo, hi = poisson_araligi(k)
        assert abs(lo - (0 if k == 0 else stats.chi2.ppf(0.025, 2 * k) / 2)) < 1e-6
        assert abs(hi - stats.chi2.ppf(0.975, 2 * k + 2) / 2) < 1e-6


def test_sinama_a():
    from cekirdek.kalibrasyon_denetci import sinama_a
    assert sinama_a(_aile(sizinti=(5, 80)), (4, 80)) == "kaldi"
    assert sinama_a(_aile(sizinti=(2, 80)), (4, 80)) == "gecti"
    assert sinama_a(_aile(sizinti=None), (4, 80)) == "yok"


def test_sinama_b():
    from cekirdek.kalibrasyon_denetci import sinama_b
    assert sinama_b(_aile(), 0.01) == "gecti"
    a = _aile()
    a.alet_dunya = np.concatenate([a.alet_dunya] * 3)          # dünyada parazit hızı 3 kat
    assert sinama_b(a, 0.01) == "kaldi"
    b = _aile()
    b.alet_dunya = b.alet_dunya + 0.5                         # aynı hız, kayık dağılım
    assert sinama_b(b, 0.01) == "kaldi"
    assert sinama_b(_aile(alet=False), 0.01) == "yok"


def test_sinama_c():
    from cekirdek.kalibrasyon_denetci import esik_kur, sinama_c
    a = _aile()
    durum, p = sinama_c(a, 0.9, 0.01)
    assert durum == "kaldi" and abs(p - 0.0088) < 5e-4         # Lovell K2: 3/3.97 sa vs 8/1.99 sa
    durum, p = sinama_c(_aile(kB=4, kC=2), 0.9, 0.01)
    assert durum == "gecti"
    assert sinama_c(_aile(denetim=False), 0.9, 0.01)[0] == "yetersiz"
    assert sinama_c(_aile(kB=0, kC=0), 0.9, 0.01) == ("gecti", 1.0)


def test_binom_buyuk_sayim_scipy_ile():
    from scipy import stats
    from cekirdek.kalibrasyon_denetci import binom_iki_yonlu
    for k, n, p in ((1200, 1600, 0.5), (700, 1600, 0.45), (30, 900, 0.02)):
        assert abs(binom_iki_yonlu(k, n, p) - stats.binomtest(k, n, p).pvalue) < 1e-6


# ---------------------------------------------------------------- Görev 2: karar döngüsü ve sertifika

def _temiz(ad, seed, kB=4, kC=2, sB=4.0, sC=2.0):
    return _aile(ad=ad, kB=kB, sB=sB, kC=kC, sC=sC, rng_seed=seed)


def test_tum_aileler_temiz_gecerli():
    from cekirdek.kalibrasyon_denetci import denetle, terfi_izni
    s = denetle([_temiz("C", 1), _temiz("R", 2)])
    assert s["durum"] == "gecerli" and s["esik"] is not None and terfi_izni(s)
    assert s["hiz"]["alt"] <= s["hiz"]["nokta"] <= s["hiz"]["ust"]
    assert not any(a["silindi"] for a in s["aileler"].values())


def test_sizan_aile_silinir_kayitta_kalir():
    from cekirdek.kalibrasyon_denetci import denetle
    s = denetle([_temiz("C", 1), _aile(ad="TD", sizinti=(15, 40), kB=4, kC=2, sB=4.0, sC=2.0)])
    assert s["aileler"]["TD"]["silindi"] and s["aileler"]["TD"]["gerekce"] == "a"
    assert s["durum"] == "gecerli"


def test_birincil_silinince_yedek_birincil():
    from cekirdek.kalibrasyon_denetci import denetle
    s = denetle([_aile(ad="C", sizinti=(20, 80), kB=4, kC=2, sB=4.0, sC=2.0), _temiz("R", 2)])
    assert s["aileler"]["C"]["silindi"] and s["birincil"] == "R" and s["esik"] is not None


def test_c_kalan_aralikli_silinmez():
    from cekirdek.kalibrasyon_denetci import denetle, terfi_izni
    s = denetle([_aile(ad="C"), _temiz("R", 2)])                # C: 3/3.97 vs 8/1.99 → c kaldı
    assert s["aileler"]["C"]["c"] == "kaldi" and not s["aileler"]["C"]["silindi"]
    assert s["durum"] == "aralikli" and terfi_izni(s)


def test_aileler_uyusmaz_aralikli():
    from cekirdek.kalibrasyon_denetci import denetle
    s = denetle([_temiz("C", 1, kB=4, kC=2), _temiz("R", 2, kB=40, kC=20)])
    assert s["durum"] == "aralikli" and s["hiz"]["ust"] > 5 * s["hiz"]["nokta"]


def test_hepsi_silinir_yok_ve_terfi_kapali():
    from cekirdek.kalibrasyon_denetci import denetle, terfi_izni
    s = denetle([_aile(ad="C", sizinti=(20, 80)), _aile(ad="R", sizinti=(30, 80))])
    assert s["durum"] == "yok" and s["esik"] is None and not terfi_izni(s)


def test_tek_dunyali_aile_yetersiz_ama_gecerli():
    from cekirdek.kalibrasyon_denetci import denetle
    s = denetle([_temiz("C", 1), _aile(ad="R", denetim=False, kB=4, sB=4.0, rng_seed=3)])
    assert s["aileler"]["R"]["c"] == "yetersiz" and not s["aileler"]["R"]["silindi"]
    assert s["durum"] == "gecerli"


def test_esik_tabana_dayaninca_uyari():
    from cekirdek.kalibrasyon_denetci import denetle
    s = denetle([_aile(ad="C", n_alt=1, kB=0, kC=0, sB=50.0, sC=20.0)])
    assert s["esik"] == 0.0 and any("taban" in u for u in s["uyarilar"])


def test_cetvel_sertifikayi_degistirmez():
    import copy
    from cekirdek.kalibrasyon_denetci import cetvel, denetle
    s = denetle([_temiz("C", 1), _temiz("R", 2)])
    once = copy.deepcopy(s)
    c = cetvel(s, 9, 1.8)
    assert s == once and c["hiz"] == 9 / 1.8 and isinstance(c["uyumlu"], bool)
    assert cetvel(s, 0, 2.0)["aralik"][0] == 0.0


# ---------------------------------------------------------------- denetçi bulguları (Görev 1–2 incelemesi)

def test_c_kalan_ailede_aralik_kume_hizlarini_kapsar():
    from cekirdek.kalibrasyon_denetci import denetle
    s = denetle([_aile(ad="C")])                                 # 3/3.97 sa ve 8/1.99 sa
    assert s["durum"] == "aralikli"
    assert s["hiz"]["alt"] <= 3 / 3.97 + 1e-9 and s["hiz"]["ust"] >= 8 / 1.99


def test_poisson_buyuk_sayim():
    from scipy import stats
    from cekirdek.kalibrasyon_denetci import poisson_araligi
    for k in (130, 200, 1000):
        lo, hi = poisson_araligi(k)
        assert abs(lo - stats.chi2.ppf(0.025, 2 * k) / 2) < 1e-5 * k
        assert abs(hi - stats.chi2.ppf(0.975, 2 * k + 2) / 2) < 1e-5 * k


def test_hicbir_ailenin_suresi_yoksa_yok():
    from cekirdek.kalibrasyon_denetci import Aile, denetle, terfi_izni
    s = denetle([Aile("C", ("x",), np.array([0.5]), 0.0)])
    assert s["durum"] == "yok" and s["hiz"] is None and not terfi_izni(s)


def test_suresiz_aile_birincil_olamaz():
    from cekirdek.kalibrasyon_denetci import denetle
    c = _temiz("C", 1)
    c.esik_saat = 0.0
    s = denetle([c, _temiz("R", 2)])
    assert s["birincil"] == "R" and np.isfinite(s["hiz"]["nokta"])


def test_esik_kumesi_suresizse_c_yetersiz():
    from cekirdek.kalibrasyon_denetci import sinama_c
    a = _aile()
    a.esik_saat = 0.0
    assert sinama_c(a, 0.9, 0.01)[0] == "yetersiz"


def test_cetvel_sifir_sure():
    from cekirdek.kalibrasyon_denetci import cetvel, denetle
    c = cetvel(denetle([_temiz("C", 1)]), 3, 0.0)
    assert not c["uyumlu"] and not np.isfinite(c["hiz"])


def test_float32_puanlarda_esikteki_aday_sayilmaz():
    """Eşiği belirleyen (izin+1)'inci aday eşik üstü sayılmamalı; puanlar float32 olsa bile (S2'de bulunan hata)."""
    from cekirdek.kalibrasyon_denetci import Aile, esik_kur, sinama_c, denetle
    p = np.array([0.97289, 0.92155, 0.80491, 0.7119571, 0.70684, 0.3], np.float32)
    a = Aile("C", ("x",), p, 3.97, np.array([0.9, 0.2], np.float32), 1.99)
    e = esik_kur(a.esik_puan, a.esik_saat)
    assert int(np.sum(a.esik_puan >= e)) == 3
    s = denetle([a])
    assert s["aileler"]["C"]["sayim"] == 3 + 1


def test_sizinti_olculmemisse_uyari():
    from cekirdek.kalibrasyon_denetci import denetle
    s = denetle([_aile(ad="C", sizinti=None, kB=4, kC=2, sB=4.0, sC=2.0)])
    assert any("sızıntı ölçülmedi" in u for u in s["uyarilar"])
