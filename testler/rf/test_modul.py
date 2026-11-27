"""RF modül iskeleti testleri: okuyucular (.fil ve sentetik klasör), meta ve kayıp kaydı, kayıt defteri, zaman
ekseni yardımcıları, gürültü modeli.
Bağlı: moduller.rf, testler.rf.yardimci, cekirdek.
"""
import os

import numpy as np
import pytest

from cekirdek.kayit_defteri import Registry
from cekirdek.zarf import FieldStatus
from moduller.rf import RFModule
from sentetik.ayar import KirmiziAyari, ParazitK1
from testler.rf.yardimci import O, ayar, diske


def test_read_synthetic_folder(tmp_path):
    d, s = diske(tmp_path, ayar())
    m = RFModule()
    assert m.recognize(d).score == pytest.approx(0.95)
    env = m.read(d)
    assert env.payload.shape == (O.n_kanal, O.n_ornek)
    assert np.array_equal(env.payload, s.veri[0])
    assert env.meta["tsamp"].status == FieldStatus.DOCUMENTED and env.meta["birim"].status == FieldStatus.UNKNOWN
    assert m.geometri.n_kanal == 64 and m.geometri.tsamp_s == O.tsamp_s


def test_read_fil_with_loss_record(tmp_path):
    d, s = diske(tmp_path, ayar(k1=(ParazitK1("genis", 20.0, 0.01),)))  # güçlü parazit 255'te doyar
    f = os.path.join(d, "huzme_0.fil")
    m = RFModule()
    assert m.recognize(f).score == pytest.approx(0.9)
    env = m.read(f)
    turler = [e.kind for e in env.loss_record]
    assert "nicemleme" in turler and "doyma" in turler
    doyma = next(e for e in env.loss_record if e.kind == "doyma").mask
    assert doyma.any() and doyma.shape == env.payload.shape
    assert np.isfinite(env.payload[doyma]).all()  # doymuş örnekler veride kalır
    assert np.allclose(env.payload, np.clip(np.rint(128 + 16 * s.veri[0]), 0, 255) / 16 - 8)


def test_registry_and_recognition(tmp_path):
    d, _ = diske(tmp_path, ayar())
    r = Registry()
    r.register(RFModule())
    assert r.recognize(d).module.name == "rf"
    assert RFModule().recognize(str(tmp_path / "yok.txt")).score == 0.0


def test_time_axis_helpers():
    m = RFModule()
    x = np.arange(24.0).reshape(3, 8)
    parts = [m.take(x, slice(0, 5)), m.take(x, slice(5, 8))]
    assert np.array_equal(m.concat(parts), x) and m.length(x) == 8
    p = m.place(m.take(x, slice(2, 4)), slice(2, 4), 8)
    assert p.shape == (3, 8) and np.array_equal(p[:, 2:4], x[:, 2:4]) and not p[:, :2].any()


def test_noise_model(tmp_path):
    _, s = diske(tmp_path, ayar())
    assert RFModule().noise_model(s.veri[0]).level == pytest.approx(1.0, abs=0.05)
    _, s2 = diske(tmp_path, ayar(kirmizi=KirmiziAyari(1.5, 0.3)), "k")
    assert RFModule().noise_model(s2.veri[0]).level == pytest.approx(1.0, abs=0.15)


def test_decomposers_need_geometry():
    with pytest.raises(RuntimeError):
        RFModule().decomposers()
