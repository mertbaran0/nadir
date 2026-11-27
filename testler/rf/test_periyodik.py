"""Periyodik parazit ve pulsar ayrıştırıcıları: 50 Hz şebeke bulunur ve çıkarılır, pulsara dokunulmaz; pulsar periyodu ve
DM'i bulunur; saf gürültüde ikisi de uygulanmaz.
Bağlı: moduller.rf.ayristiricilar.periyodik_parazit, moduller.rf.ayristiricilar.pulsar, sentetik.
"""
import numpy as np
import pytest

from moduller.rf.arama import dedisperse, katlanmis_snr
from moduller.rf.ayristiricilar.periyodik_parazit import PeriyodikParazit
from moduller.rf.ayristiricilar.pulsar import Pulsar
from moduller.rf.modul import RFGeometri
from sentetik.ayar import DarbeAyari, ParazitK2
from sentetik.uretec import uret
from testler.rf.yardimci import O, ayar

GEO = RFGeometri(O.tsamp_s, tuple(O.frekanslar_mhz))
PSR = (DarbeAyari("pulsar", 50.0, 0.02, 8.0, periyot_s=0.7, ilk_varis_s=0.5),)
SEBEKE = (ParazitK2("sebeke", 1.0, 0.1),)


def test_powerline_removed_pulsar_untouched():
    x = uret(ayar(darbeler=PSR, k2=SEBEKE)).veri[0]
    d = PeriyodikParazit(GEO)
    assert d.applicable(x)[0]
    c = d.extract(x, {})
    assert 1.0 / c.params["periyot_s"] == pytest.approx(50.0, abs=0.2)
    r = x - c.materialize()
    once, sonra = (katlanmis_snr(dedisperse(v, 50.0, GEO), 0.7, GEO.tsamp_s) for v in (x, r))
    assert sonra >= 0.9 * once
    z0, z1 = x.mean(axis=0), r.mean(axis=0)
    f = np.fft.rfftfreq(z0.size, GEO.tsamp_s)
    k = int(np.argmin(np.abs(f - 50.0)))
    g0 = np.abs(np.fft.rfft(z0 - z0.mean()))[k - 2:k + 3].max()
    g1 = np.abs(np.fft.rfft(z1 - z1.mean()))[k - 2:k + 3].max()
    assert g1 < 0.3 * g0


def test_periodic_rfi_ignores_pure_pulsar():
    assert not PeriyodikParazit(GEO).applicable(uret(ayar(darbeler=PSR)).veri[0])[0]


def test_pulsar_found():
    x = uret(ayar(darbeler=PSR)).veri[0]
    d = Pulsar(GEO)
    assert d.applicable(x)[0]
    c = d.extract(x, {})
    assert c.params["periyot_s"] == pytest.approx(0.7, rel=0.005)
    assert c.params["dm"] == pytest.approx(50.0, abs=0.05 * 50 + 1.5)
    r = x - c.materialize()
    assert katlanmis_snr(dedisperse(r, 50.0, GEO), 0.7, GEO.tsamp_s) < 0.3 * katlanmis_snr(dedisperse(x, 50.0, GEO), 0.7, GEO.tsamp_s)


def test_pure_noise_not_applicable():
    x = uret(ayar()).veri[0]
    assert not PeriyodikParazit(GEO).applicable(x)[0]
    assert not Pulsar(GEO).applicable(x)[0]
