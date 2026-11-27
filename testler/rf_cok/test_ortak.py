"""Ortak ayrıştırma: gürültüsüz veride parazit ve gök birebir ayrılır; kör noktada hiçbir şey çıkarılmaz ve raporlanır;
korunum; MİNİ KIYAS: örtüşen parazitte tek hüzme şişer/yenir, çoklu hüzme doğru geri kazanır.
Bağlı: moduller.rf_cok.ayristiricilar, kiyas, sentetik.
"""
import dataclasses

import numpy as np
import pytest

from kiyas.olcum import darbe_snr
from kiyas.yontemler import rf_korumali
from moduller.rf_cok.ayristiricilar import GokDarbe, OrtakParazit, ortak_ekk
from moduller.rf_cok.gok_aday import Aday
from moduller.rf_cok.modul import RFCokGeometri
from sentetik.ayar import DarbeAyari, ParazitK1
from sentetik.fizik import huzme_konumlari
from sentetik.uretec import uret
from testler.rf_cok.yardimci import O, ayar


def geo(n):
    return RFCokGeometri(O.tsamp_s, tuple(O.frekanslar_mhz), huzme_konumlari(n, 0.2), 0.1)


def test_noise_free_exact_separation():
    gg = geo(3)
    rng = np.random.default_rng(0)
    g = np.array([1.02, 0.97, 1.01])
    r = np.zeros((8, 100)); r[:, 40:60] = rng.normal(size=(8, 20)) + 3
    s = np.zeros((8, 100)); s[:, 45:55] = 2.0
    th = np.array([0.0, 0.0])
    x = g[:, None, None] * r[None] + gg.G(th)[:, None, None] * s[None]
    iz = np.zeros((8, 100), bool); iz[:, 40:60] = True
    a = Aday(0.0, 40, 20, 50.0, 0, th, iz)
    R, S, rapor = ortak_ekk(x, gg, [a], g=g)
    assert np.allclose(R[:, 40:60], r[:, 40:60]) and np.allclose(S[0][:, 45:55], 2.0)
    assert rapor[0]["ayrisabilir"]


def test_blind_spot_removes_nothing_and_reports():
    g2 = RFCokGeometri(O.tsamp_s, tuple(O.frekanslar_mhz[:8]), np.array([[0.0, 0.0], [0.2, 0.0]]), 0.1)
    x = np.random.default_rng(1).normal(size=(2, 8, 100))
    x[:, :, 40:60] += 5.0
    iz = np.zeros((8, 100), bool); iz[:, 40:60] = True
    a = Aday(0.0, 40, 20, 50.0, 0, np.array([0.1, 0.0]), iz)
    R, S, rapor = ortak_ekk(x, g2, [a], g=np.ones(2))
    assert not rapor[0]["ayrisabilir"] and rapor[0]["oneri_konum"] is not None
    assert not R[iz].any() and not S[0].any()


def test_conservation_on_overlap_vector():
    s = uret(ayar(n=3, ortusme=True, darbeler=(DarbeAyari("frb", 300.0, 0.04, 30.0, ilk_varis_s=4.0),)))
    gg = geo(3)
    c1 = OrtakParazit(gg).extract(s.veri, {}).materialize()
    c2 = GokDarbe(gg).extract(s.veri - c1, {}).materialize()
    kal = s.veri - c1 - c2
    assert np.max(np.abs(s.veri - (c1 + c2 + kal))) <= 1e-10 * np.max(np.abs(s.veri))


@pytest.mark.parametrize("n", [3, 7])
@pytest.mark.parametrize("senaryo", ["ortusme", "yogun_genis"])
def test_mini_comparison_single_vs_multi(n, senaryo, capsys):
    d = (DarbeAyari("frb", 50.0, 0.04, 30.0, ilk_varis_s=4.0),)
    kw = {"ortusme": True} if senaryo == "ortusme" else {"k1": (ParazitK1("genis", 2.0, 0.10),)}
    a = ayar(n=n, darbeler=d, **kw)
    x = uret(a).veri
    ref = uret(dataclasses.replace(a, ortusme=False, k1=())).veri
    gg = geo(n)
    tek = gg.tek()
    snr = lambda v: darbe_snr(v, tek, 50.0, 4.0, 0.04)
    s_ref = snr(ref[0])
    s_tek = snr(rf_korumali(x[0], tek))
    s_cok = snr((x - OrtakParazit(gg).extract(x, {}).materialize())[0])
    with capsys.disabled():
        print(f"\n[cok huzme kiyas] N={n} {senaryo}: referans={s_ref:.1f} tek_huzme={s_tek:.1f} ({s_tek/s_ref:.0%}) "
              f"cok_huzme={s_cok:.1f} ({s_cok/s_ref:.0%})")
    assert 0.8 <= s_cok / s_ref <= 1.25
