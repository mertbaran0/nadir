"""Uçtan uca: çekirdek döngüsü + RF modülü. Parazitli FRB vektörü doğru aday türlerine ayrışır, son korunum geçer;
saf gürültüde aday yok; blok sınırındaki FRB bir kez bulunur; .fil girdisi aynı türleri verir.
Bağlı: cekirdek, moduller.rf, sentetik, testler.rf.yardimci.
"""
import os

import pytest

from cekirdek.dongu import LoopConfig, run
from cekirdek.puanlayici import UNKNOWN, RuleBasedScorer
from moduller.rf import RFModule
from sentetik.ayar import DarbeAyari, ParazitK1
from testler.rf.yardimci import O, ayar, diske

CFG = LoopConfig(block_size=int(round(10 / O.tsamp_s)), overlap=int(round(2 / O.tsamp_s)), budget=20)
PARAZIT = (ParazitK1("dar", 2.0, 0.1), ParazitK1("genis", 2.0, 0.05))


def calistir(kaynak):
    m = RFModule()
    env = m.read(kaynak)
    return m, run(m, env, RuleBasedScorer(), CFG)


def turler(res):
    return [max(c.distribution, key=c.distribution.get) for c in res.store.all()]


def test_rfi_and_frb_decomposed(tmp_path):
    d, _ = diske(tmp_path, ayar(darbeler=(DarbeAyari("frb", 300.0, 0.04, 30.0, ilk_varis_s=5.0),), k1=PARAZIT))
    m, res = calistir(d)
    t = turler(res)
    assert {"rfi_dar", "rfi_genis", "frb_tek_darbe"} <= set(t), t
    frb = [c for c in res.components if c.provenance.decomposer == "tek_darbe"]
    assert len(frb) == 1 and frb[0].params["dm"] == pytest.approx(300.0, rel=0.05)
    assert m.kalinti_gurultu_mu(res.residual)
    assert UNKNOWN not in t


def test_pure_noise_no_candidates(tmp_path):
    d, _ = diske(tmp_path, ayar())
    _, res = calistir(d)
    assert res.store.all() == []


def test_frb_on_block_boundary_found_once(tmp_path):
    d, _ = diske(tmp_path, ayar(darbeler=(DarbeAyari("frb", 300.0, 0.04, 30.0, ilk_varis_s=10.0),)))
    _, res = calistir(d)
    assert turler(res).count("frb_tek_darbe") == 1


def test_fil_input_same_types(tmp_path):
    d, _ = diske(tmp_path, ayar(darbeler=(DarbeAyari("frb", 300.0, 0.04, 30.0, ilk_varis_s=5.0),), k1=PARAZIT))
    m, res = calistir(os.path.join(d, "huzme_0.fil"))
    assert {"rfi_dar", "rfi_genis", "frb_tek_darbe"} <= set(turler(res))
    assert any(e.kind == "nicemleme" for e in m.read(os.path.join(d, "huzme_0.fil")).loss_record)
