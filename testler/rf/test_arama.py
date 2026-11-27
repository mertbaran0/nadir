"""RF arama araçları testleri: DM ızgarası, kutu taraması, kaba-ince tek darbe araması, DM eğrisi.
Bağlı: moduller.rf.arama, testler.rf.yardimci.
"""
import numpy as np
import pytest

from moduller.rf.arama import dm_egrisi, dm_izgarasi, kutu_tara, tek_darbe_ara
from moduller.rf.ayarlar import KUTU_IZGARASI
from moduller.rf.modul import RFGeometri
from sentetik.ayar import DarbeAyari, ParazitK1
from sentetik.uretec import uret
from testler.rf.yardimci import O, ayar

GEO = RFGeometri(O.tsamp_s, tuple(O.frekanslar_mhz))


def frb(dm=300.0, w=0.04, snr=30.0, t=5.0, **kw):
    return uret(ayar(darbeler=(DarbeAyari("frb", dm, w, snr, ilk_varis_s=t),), **kw)).veri[0]


def test_dm_grid_step_one_sample():
    g = dm_izgarasi(GEO, 1000.0)
    adim = g[1] - g[0]
    gecikme = 4.148808e3 * adim * (GEO.f[-1] ** -2 - GEO.f[0] ** -2) / GEO.tsamp_s
    assert gecikme == pytest.approx(1.0) and g[0] == 0.0 and g[-1] >= 1000.0


def test_box_scan_finds_injected_box():
    rng = np.random.default_rng(0)
    s = rng.normal(size=20000)
    s[5000:5030] += 2.0
    snr, t0, w = kutu_tara(s)
    assert abs(t0 - 5000) <= 3 and w in KUTU_IZGARASI and 20 <= w <= 45 and snr > 8


def test_single_pulse_search():
    b = tek_darbe_ara(frb(), GEO)
    assert b.dm == pytest.approx(300.0, rel=0.05)
    assert abs(b.t0_ornek - round(5.0 / O.tsamp_s)) <= 2
    gercek_w = 0.04 / O.tsamp_s
    sira = int(np.argmin(np.abs(np.array(KUTU_IZGARASI) - gercek_w)))
    assert abs(KUTU_IZGARASI.index(b.w_ornek) - sira) <= 1
    assert b.snr >= 0.8 * 30.0


def test_pure_noise_below_threshold():
    assert tek_darbe_ara(uret(ayar()).veri[0], GEO).snr < 7.0


def test_dm_curve_peaks():
    x = frb()
    b = tek_darbe_ara(x, GEO)
    dmler = np.array([0.0, 100.0, 200.0, 300.0, 400.0])
    e = dm_egrisi(x, GEO, b.t0_ornek, b.w_ornek, dmler)
    assert int(np.argmax(e)) == 3
    y = uret(ayar(k1=(ParazitK1("genis", 3.0, 0.002),))).veri[0]
    t = int(np.flatnonzero(np.abs(y.mean(axis=0)) > 2.0)[0])
    e0 = dm_egrisi(y, GEO, t, 1, dmler)
    assert int(np.argmax(e0)) == 0


def test_ince_frekans_pencereden_uzun_periyotta_sonlu():
    """Gerileme (7. dal): f0 < 1/T iken aday frekanslar ≤ 0 oluyor, 1/f = sonsuz → OverflowError. Adaylar ≥ 1/T."""
    from moduller.rf.arama import ince_frekans
    seri = np.random.default_rng(0).normal(size=2000)
    T = seri.size * 1e-3
    f = ince_frekans(seri, 0.5 / T, 1e-3)
    assert np.isfinite(f) and f >= 1.0 / T


# --- Çok adaylı arama (8. dal) ---
def _iki_darbe():
    from sentetik.ayar import DarbeAyari, Olcek, VektorAyari
    from sentetik.uretec import uret
    o = Olcek("iki", 64, 1e-3, 12.0)
    a = VektorAyari(o, 21, darbeler=(DarbeAyari("frb", 300.0, 0.004, 25.0, ilk_varis_s=2.0),
                                     DarbeAyari("frb", 500.0, 0.008, 18.0, ilk_varis_s=7.0)))
    return uret(a).veri[0], RFGeometri(o.tsamp_s, tuple(o.frekanslar_mhz))


def test_aday_ara_iki_darbeyi_ayri_bulur():
    from moduller.rf.arama import aday_ara
    x, geo = _iki_darbe()
    dmler = np.arange(200.0, 600.0, 2.0)
    ad = aday_ara(x, geo, dmler, esik=8.0)
    assert len(ad) == 2
    ad = sorted(ad, key=lambda b: b.t0_ornek)
    assert abs(ad[0].t0_ornek * geo.tsamp_s - 2.0) < 0.02 and abs(ad[0].dm - 300) < 10
    assert abs(ad[1].t0_ornek * geo.tsamp_s - 7.0) < 0.02 and abs(ad[1].dm - 500) < 10


def test_aday_ara_saf_gurultude_yuksek_esikte_bos():
    from moduller.rf.arama import aday_ara
    x = np.random.default_rng(3).normal(size=(64, 8000))
    geo = RFGeometri(1e-3, tuple(np.linspace(1500, 1200, 64)))
    assert aday_ara(x, geo, np.arange(0.0, 400.0, 5.0), esik=8.0) == []


def test_aday_ara_maskeli_kanallar_yok_sayilir():
    from moduller.rf.arama import aday_ara
    x, geo = _iki_darbe()
    x = x.copy()
    x[10] = 1e6  # bozuk kanal
    m = np.ones(64, bool)
    m[10] = False
    assert len(aday_ara(x, geo, np.arange(200.0, 600.0, 2.0), esik=8.0, kanal_maske=m)) == 2


def test_aday_ara_sigma_yalniz_tum_kanallarin_katkili_bolgesinden():
    """Gerileme (10. dal): dedisperse serinin kuyruğunda bazı kanallar katkı vermez → gürültü küçük → σ (MAD) küçük →
    S/N şişer. σ yalnız tüm aktif kanalların katkı verdiği bölgeden alınmalı; kuyrukta aday üretilmemeli."""
    from moduller.rf.arama import _hazirla, aday_ara, dedisperse
    from sentetik.fizik import dm_gecikme_s
    rng = np.random.default_rng(11)
    f = np.linspace(1774.5, 1150.0, 32)
    geo = RFGeometri(655.36e-6, tuple(f))
    x = rng.normal(size=(32, 6000))
    dm = 600.0
    gecerli = 6000 - int(np.rint(dm_gecikme_s(dm, f, f[0]) / geo.tsamp_s).max())  # dedisperse'in kaydırmalarıyla aynı
    kay = np.rint(dm_gecikme_s(dm, f, f[0]) / geo.tsamp_s).astype(int)
    for c in range(32):
        x[c, 1500 + kay[c]:1504 + kay[c]] += 2.0
    r, sig = _hazirla(dedisperse(x, dm, geo)[:gecerli], geo.tsamp_s)
    beklenen = float(r[1500:1504].sum() / (sig * 2.0))
    ad = [a for a in aday_ara(x, geo, [dm], genislikler=(4,), esik=5.0) if abs(a.t0_ornek - 1500) <= 2]
    assert len(ad) == 1 and ad[0].snr == pytest.approx(beklenen, rel=1e-9)
    assert all(a.t0_ornek + 4 <= gecerli for a in aday_ara(x, geo, [dm], esik=5.0))
