"""Parazit katmanı testleri: K1 (dar, geniş, periyodik) ve K2 (şebeke, radar, uydu); hüzmeler arası aynı desen,
sıfır oran/şiddette boş sonuç, belirleyicilik.
Bağlı: sentetik.katmanlar.parazit_k1, sentetik.katmanlar.parazit_k2.
"""
import numpy as np
import pytest

from sentetik.ayar import HuzmeAyari, Olcek, ParazitK1, ParazitK2, VektorAyari
from sentetik.katmanlar.parazit_k1 import k1
from sentetik.katmanlar.parazit_k2 import k2

O = Olcek("t", 64, 1.024e-3, 10.0)


def run1(*p, n=1):
    a = VektorAyari(O, 5, k1=tuple(p), huzme=HuzmeAyari(n=n))
    return k1(np.zeros((n, O.n_kanal, O.n_ornek)), a)


def run2(*p, n=1):
    a = VektorAyari(O, 5, k2=tuple(p), huzme=HuzmeAyari(n=n, parazit_kazanc_sapma=0.0))
    return k2(np.zeros((n, O.n_kanal, O.n_ornek)), a)


def test_narrowband_channels_and_fraction():
    d, g = run1(ParazitK1("dar", 2.0, 0.1))
    kan = g["k1"][0]["kanallar"]
    assert len(kan) == round(0.1 * 64)
    m = g["maske_k1"]
    assert m[kan].all() and m.sum() == len(kan) * O.n_ornek
    f = d[0][m] / d[0][m].mean()
    assert np.allclose(f, 1.0)


def test_broadband_all_channels():
    d, g = run1(ParazitK1("genis", 1.0, 0.05))
    orn = g["k1"][0]["ornekler"]
    assert len(orn) == round(0.05 * O.n_ornek)
    assert g["maske_k1"][:, orn].all() and g["maske_k1"].sum() == 64 * len(orn)


def test_periodic_fraction():
    d, g = run1(ParazitK1("periyodik", 0.5, 0.1, periyot_s=1.0))
    frac = g["maske_k1"][0].mean()
    assert frac == pytest.approx(0.1, abs=0.01)
    assert g["maske_k1"].all(axis=0).sum() == g["maske_k1"][0].sum()  # geniş bant


def test_rfi_same_pattern_all_beams():
    d, g = run1(ParazitK1("dar", 2.0, 0.1), ParazitK1("genis", 1.0, 0.05), n=3)
    m = g["maske_k1"]
    for k in (1, 2):
        r = d[k][m] / d[0][m]
        assert np.allclose(r, r[0]) and abs(r[0] - 1.0) < 0.25


def test_zero_fraction_or_strength_is_empty():
    for p in (ParazitK1("dar", 2.0, 0.0), ParazitK1("genis", 0.0, 0.1), ParazitK1("periyodik", 1.0, 0.0)):
        d, g = run1(p)
        assert not d.any() and not g["maske_k1"].any()
    d, g = run2(ParazitK2("sebeke", 1.0, 0.0))
    assert not d.any() and not g["maske_k2"].any()


def test_powerline_has_50hz_peak():
    d, g = run2(ParazitK2("sebeke", 1.0, 0.25))
    seri = d[0][g["maske_k2"].any(axis=1)].mean(axis=0)
    p = np.abs(np.fft.rfft(seri - seri.mean()))
    fr = np.fft.rfftfreq(seri.size, O.tsamp_s)
    assert fr[np.argmax(p)] == pytest.approx(50.0, abs=0.2)


def test_radar_pulses_periodic():
    d, g = run2(ParazitK2("radar", 3.0, parametreler={"pri_s": 0.5}))
    t = np.flatnonzero(g["maske_k2"].any(axis=0))
    assert np.allclose(np.diff(t) * O.tsamp_s, 0.5, atol=O.tsamp_s)


def test_satellite_drifts():
    d, g = run2(ParazitK2("uydu", 2.0, parametreler={"f0_mhz": 1500.0, "hiz_mhz_s": 5.0, "genislik_kanal": 3}))
    m = g["maske_k2"]
    t = np.flatnonzero(m.any(axis=0))
    merkez = np.array([np.flatnonzero(m[:, i]).mean() for i in t])
    egim = np.polyfit(t * O.tsamp_s, merkez, 1)[0]
    assert egim == pytest.approx(-5.0 / abs(O.foff_mhz), rel=0.1)  # frekans artınca kanal indisi azalır


def test_deterministic():
    p = (ParazitK1("dar", 2.0, 0.1), ParazitK1("periyodik", 1.0, 0.1))
    assert np.array_equal(run1(*p)[0], run1(*p)[0])
