"""Çok hüzmeli modül iskeleti: okuma, tek hüzmeyi tanımama, zaman ekseni yardımcıları, tanı yarışması.
Bağlı: moduller.rf_cok, moduller.rf, cekirdek.
"""
import numpy as np
import pytest

from cekirdek.kayit_defteri import Registry
from moduller.rf import RFModule
from moduller.rf_cok.modul import RFCokHuzmeModule
from testler.rf_cok.yardimci import O, ayar, diske


def test_read_multibeam(tmp_path):
    d, s = diske(tmp_path, ayar(n=3))
    m = RFCokHuzmeModule()
    assert m.recognize(d).score == pytest.approx(0.95)
    env = m.read(d)
    assert env.payload.shape == (3, O.n_kanal, O.n_ornek) and np.array_equal(env.payload, s.veri)
    assert m.geometri.konumlar.shape == (3, 2) and m.geometri.sigma_b == 0.1
    assert env.meta["huzme_sayisi"].value == 3


def test_single_beam_not_recognized(tmp_path):
    d, _ = diske(tmp_path, ayar(n=1))
    assert RFCokHuzmeModule().recognize(d).score == 0.0


def test_time_axis_helpers():
    m = RFCokHuzmeModule()
    x = np.arange(48.0).reshape(2, 3, 8)
    assert np.array_equal(m.concat([m.take(x, slice(0, 5)), m.take(x, slice(5, 8))]), x) and m.length(x) == 8
    p = m.place(m.take(x, slice(2, 4)), slice(2, 4), 8)
    assert p.shape == (2, 3, 8) and np.array_equal(p[..., 2:4], x[..., 2:4]) and not p[..., :2].any()


def test_registry_prefers_multibeam(tmp_path):
    d, _ = diske(tmp_path, ayar(n=3))
    r = Registry()
    r.register(RFModule())
    r.register(RFCokHuzmeModule())
    assert r.recognize(d).module.name == "rf_cok"
