"""Hızlı (vektörel; GPU'ya taşınabilir) tek darbe araması testleri: donmuş hattın aday_ara'sıyla BİREBİR aynı adayları
(aynı S/N, DM, başlangıç, genişlik) vermeli — hız değişir, sonuç değişmez. Gürültü, dispers darbe, maskeli kanallar, geniş
DM aralığı ve gerçek bir Arecibo parçası. Bağlı: moduller.rf.arama, moduller.rf.hizli.
"""
import numpy as np
import pytest

from moduller.rf.arama import aday_ara
from moduller.rf.hizli import aday_ara_hizli


def _geo(n_k=64, ts=6.5536e-4, fch1=1774.53125, foff=-12.5):
    from moduller.rf.modul import RFGeometri
    return RFGeometri(ts, fch1 + foff * np.arange(n_k))


def _ayni(a, b):
    assert len(a) == len(b)
    for x, y in zip(a, b):
        assert (x.t0_ornek, x.w_ornek) == (y.t0_ornek, y.w_ornek)
        assert x.dm == y.dm and x.snr == pytest.approx(y.snr, rel=0, abs=1e-12)


@pytest.mark.parametrize("tohum", [0, 1, 2])
def test_gurultu_ve_darbe_birebir(tohum):
    from sentetik.fizik import dm_gecikme_s
    geo = _geo()
    rng = np.random.default_rng(tohum)
    x = rng.normal(size=(64, 6000))
    gec = dm_gecikme_s(560.0, geo.f, geo.f[0])
    for c in range(53):
        b = int(1500 + gec[c] / geo.tsamp_s)
        x[c, b:b + 4] += 2.0
    m = np.ones(64, bool)
    m[53:] = False
    from gercek.tarama import dm_listesi
    dms = dm_listesi(geo, m)
    _ayni(aday_ara(x, geo, dms, esik=5.0, kanal_maske=m), aday_ara_hizli(x, geo, dms, esik=5.0, kanal_maske=m))


def test_maskesiz_ve_genis_dm():
    geo = _geo(n_k=32, foff=-25.0)
    x = np.random.default_rng(7).normal(size=(32, 4000))
    dms = np.linspace(0, 900, 120)
    _ayni(aday_ara(x, geo, dms, esik=4.0), aday_ara_hizli(x, geo, dms, esik=4.0))


def test_cok_kanalli_lovell_benzeri():
    geo = _geo(n_k=200, ts=7.68e-4, fch1=1732.0, foff=-1.5)
    x = np.random.default_rng(3).normal(size=(200, 3000))
    m = np.ones(200, bool)
    m[::17] = False
    dms = np.linspace(450, 650, 40)
    _ayni(aday_ara(x, geo, dms, esik=4.5, kanal_maske=m), aday_ara_hizli(x, geo, dms, esik=4.5, kanal_maske=m))


def test_gercek_arecibo_parcasi():
    import os
    from gercek.dunya_deney import _yollar
    yollar = _yollar()
    if "57645" not in yollar or not os.path.isfile(yollar["57645"]):
        pytest.skip("gerçek veri yok")
    from gercek.tarama import PARCA_S, SEYRELTME, dm_listesi, normallestir, ortusme_ornek, seyrelt
    from moduller.rf.modul import RFGeometri
    from moduller.rf.okuyucu import FilDosyasi
    from moduller.rf.zemin import ayir
    d = FilDosyasi(yollar["57645"])
    geo = RFGeometri(d.geometri.tsamp_s * SEYRELTME, d.geometri.f_mhz)
    kendi = int(round(PARCA_S / geo.tsamp_s))
    i = 535
    x = seyrelt(d.parca(i * kendi * SEYRELTME, (kendi + ortusme_ornek(geo)) * SEYRELTME), SEYRELTME)
    z, m = normallestir(x)
    z, _ = ayir("svd_prizma", z, geo)
    z = np.where(m[:, None], z, 0.0)
    dms = dm_listesi(geo, m)
    _ayni(aday_ara(z, geo, dms, esik=6.0, kanal_maske=m), aday_ara_hizli(z, geo, dms, esik=6.0, kanal_maske=m))
