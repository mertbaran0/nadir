"""Zemin yöntemleri testleri (11. dal): korunum, maskeli kanal, ortak kip bastırma, dispers darbe koruma; kalbur geniş
tümseği tutar, dar darbeyi geçirir. Sentetik zemin: kanal kazançlı yavaş + hızlı ortak dalgalanma + beyaz gürültü."""
import numpy as np
import pytest

from gercek.kesit import EklenenDarbe, darbe_ekle
from moduller.rf.arama import _hazirla, dedisperse
from moduller.rf.modul import RFGeometri
from moduller.rf.zemin import YONTEMLER, ayir

C, T = 48, 8000
GEO = RFGeometri(655.36e-6, tuple(np.linspace(1774.5, 1150.0, C)))
MASKE = np.r_[np.ones(C - 4, bool), np.zeros(4, bool)]
DARBE = EklenenDarbe(565.0, 2000, 0.005, 1450.0, 2000.0, 20.0)


def _zemin(rng):
    t = np.arange(T) * GEO.tsamp_s
    g = rng.uniform(0.5, 1.5, C)
    hizli = np.convolve(rng.normal(size=T), np.ones(20) / np.sqrt(20), mode="same") * 0.5
    return g[:, None] * (2.0 * np.sin(2 * np.pi * 0.5 * t) + hizli)[None, :]


@pytest.fixture(scope="module")
def veri():
    rng = np.random.default_rng(1)
    gurultu = rng.normal(size=(C, T))
    darbe = darbe_ekle(np.zeros((C, T)), GEO, MASKE, DARBE)
    x = (_zemin(rng) + gurultu + darbe) * MASKE[:, None]
    temiz_ref = (gurultu + darbe) * MASKE[:, None]
    return x, temiz_ref


def _snr(z, d=DARBE):
    s = dedisperse(z, d.dm, GEO)
    r, sig = _hazirla(s, GEO.tsamp_s)
    w = 8
    return max(r[a:a + w].sum() / (sig * np.sqrt(w)) for a in range(d.merkez_ornek - 12, d.merkez_ornek + 5))


@pytest.mark.parametrize("ad", sorted(YONTEMLER))
def test_korunum_ve_maske(veri, ad):
    x, _ = veri
    temiz, bilesen = ayir(ad, x, GEO)
    assert np.allclose(temiz + bilesen, x, atol=1e-10)
    assert np.all(temiz[~MASKE] == 0) and np.all(bilesen[~MASKE] == 0)


@pytest.mark.parametrize("ad", sorted(set(YONTEMLER) - {"etiketle"}))
def test_ortak_kip_bastirilir(veri, ad):
    x, _ = veri
    temiz, _ = ayir(ad, x, GEO)
    assert temiz[MASKE].mean(0).std() < 0.5 * x[MASKE].mean(0).std()


def test_etiketle_guclu_olaylari_maskeler_darbeyi_silmez():
    """Etiketle sürekli zemini temizlemez (tasarım gereği); güçlü geniş bant olayları işaretler, darbeye dokunmaz."""
    rng = np.random.default_rng(3)
    x = rng.normal(size=(C, T))
    for a in (1000, 4000, 7000):
        x[:, a:a + 30] += 4.0  # güçlü geniş bant parazit olayları
    x = (x + darbe_ekle(np.zeros((C, T)), GEO, MASKE, DARBE)) * MASKE[:, None]
    temiz, _ = ayir("etiketle", x, GEO)
    maskeli = np.all(temiz[MASKE] == 0, axis=0)
    assert all(maskeli[a:a + 30].mean() > 0.9 for a in (1000, 4000, 7000)) and maskeli.mean() < 0.05
    assert _snr(temiz) > 0.8 * _snr(x)


@pytest.mark.parametrize("ad", sorted(set(YONTEMLER) - {"etiketle"}))
def test_dispers_darbe_korunur(veri, ad):
    x, ref = veri
    temiz, _ = ayir(ad, x, GEO)
    assert _snr(temiz) > 0.5 * _snr(ref)


def test_kalbur_genis_tumsegi_tutar_dar_darbeyi_gecirir():
    rng = np.random.default_rng(2)
    x = rng.normal(size=(C, T))
    x[:, 3000:3458] += 3.0                       # 0.3 s genişlikli geniş bant tümsek
    x[:, 6000:6008] += 3.0                       # 5 ms dar olay
    x *= MASKE[:, None]
    temiz, _ = ayir("kalbur", x, GEO)
    tum = temiz[MASKE].mean(0)
    taban = np.median(tum)
    assert tum[3100:3350].mean() - taban < 0.3 and tum[6000:6008].mean() - taban > 2.0
