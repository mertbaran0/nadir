"""Oyuncak modül uçtan uca testi: tanı → oku → ayrıştır → korunum → kova → günlük → yeniden çalıştırma.
Çekirdeğin RF'ye özgü hiçbir varsayım yapmadığını, en basit bir modülle tüm akışın çalıştığını kanıtlar.
Bağlı: moduller.oyuncak, araclar.oyuncak_veri_uret, cekirdek.
"""
import numpy as np

from araclar.oyuncak_veri_uret import make_toy
from cekirdek.dongu import LoopConfig, residual_is_noise, run
from cekirdek.gunluk import RunLog
from cekirdek.kayit_defteri import Registry
from cekirdek.puanlayici import RuleBasedScorer
from cekirdek.zarf import FieldStatus
from moduller.oyuncak import ToyModule

CFG = LoopConfig(block_size=2048, overlap=128)


def toy(tmp_path, **kw):
    p = str(tmp_path / "oyuncak.npz")
    make_toy(p, seed=0, **kw)
    return p


def go(path):
    m = ToyModule()
    return m, run(m, m.read(path), RuleBasedScorer(), CFG)


def test_registry_picks_toy(tmp_path):
    r = Registry()
    r.register(ToyModule())
    out = r.recognize(toy(tmp_path))
    assert out.status == "accepted" and out.module.name == "oyuncak"
    assert r.recognize(str(tmp_path / "yok.txt")).status == "unknown_low"


def test_end_to_end_finds_offset_and_sine(tmp_path):
    m, res = go(toy(tmp_path))
    names = {max(c.distribution, key=c.distribution.get) for c in res.store.all()}
    assert {"sabit_kayma", "sinus"} <= names
    assert residual_is_noise(m, res.residual)


def test_sine_params_recovered(tmp_path):
    _, res = go(toy(tmp_path))
    sines = [c for c in res.components if "freq" in c.params]
    assert len(sines) == 1
    assert abs(sines[0].params["freq"] - 7.0) < 0.05
    assert abs(sines[0].params["amp"] - 1.0) < 0.05


def test_pure_noise_toy_no_candidates(tmp_path):
    _, res = go(toy(tmp_path, offset=0.0, amp=0.0))
    assert res.store.all() == []


def test_log_save_load_rerun_identical(tmp_path):
    path = toy(tmp_path)
    _, first = go(path)
    lp = str(tmp_path / "kayit.json")
    first.log.save(lp)
    _, second = go(path)
    assert RunLog.load(lp).reproducible_view() == second.log.reproducible_view()
    assert np.array_equal(first.residual, second.residual)


def test_units_unknown_not_guessed(tmp_path):
    env = ToyModule().read(toy(tmp_path))
    assert env.meta["units"].status == FieldStatus.UNKNOWN and env.meta["units"].value is None
    assert env.meta["sample_rate"].status == FieldStatus.DOCUMENTED
    assert env.meta["sample_rate"].value == 100.0
