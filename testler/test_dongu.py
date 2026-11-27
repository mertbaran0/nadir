"""Döngü testleri: durma kuralları, bütçe, başarısız denemenin tekrarlanmaması, geri alma, korunum,
paralel = sıralı, yeniden çalıştırma aynılığı ve olay listesi modülü.
Bağlı: cekirdek.dongu ve önceki tüm çekirdek parçaları, testler.sahte_moduller.
"""
import numpy as np
import pytest

from cekirdek.dongu import LoopConfig, residual_is_noise, run
from cekirdek.puanlayici import RuleBasedScorer
from cekirdek.zarf import payload_digest
from testler.sahte_moduller import (
    AlwaysSignature,
    EvenIdPicker,
    FakeAdditive,
    FakePartition,
    FixedDecomposer,
    FractionDecomposer,
    MutatingDecomposer,
    RaisingDecomposer,
    make_env,
)

N = 4096


def signal(seed=0, amp=100.0):
    rng = np.random.default_rng(seed)
    # Yavaş sinüs (N boyunca 5 tur): farklara dayalı gürültü tahminini şişirmez.
    s = amp * np.sin(2 * np.pi * 5.0 * np.arange(N) / N)
    return s, s + rng.normal(0.0, 0.3, N)


def go(module, x, **cfg):
    return run(module, make_env(x), RuleBasedScorer(), LoopConfig(**cfg))


def test_residual_is_noise_on_noise_and_signal():
    m = FakeAdditive()
    rng = np.random.default_rng(1)
    assert residual_is_noise(m, rng.normal(size=N))
    assert not residual_is_noise(m, signal()[1])


def test_pure_noise_produces_no_candidates():
    rng = np.random.default_rng(3)
    m = FakeAdditive(decomps=[FractionDecomposer()])
    res = go(m, rng.normal(size=N))
    assert res.store.all() == []
    assert res.log.stop_reasons["global"] == "residual_is_noise"


def test_budget_never_exceeded():
    m = FakeAdditive(decomps=[FractionDecomposer(scope="local"), FractionDecomposer("g", scope="global")])
    res = go(m, signal()[1], budget=3, block_size=1024)
    n_loops = 4 + 1
    assert res.log.total_trials <= 3 * n_loops
    assert res.log.stop_reasons["global"] == "budget"
    assert all(res.log.stop_reasons[f"block:{i}"] == "budget" for i in range(4))


def test_failed_params_not_retried():
    m = FakeAdditive(decomps=[RaisingDecomposer()])
    res = go(m, signal()[1])
    hits = [s for s in res.log.steps if s.decomposer == "patlak"]
    assert len(hits) == 1 and hits[0].outcome == "error"


def test_exception_logged_not_swallowed():
    res = go(FakeAdditive(decomps=[RaisingDecomposer()]), signal()[1])
    assert "ayristirici coktu" in res.log.steps[0].error


def test_mutating_decomposer_cannot_change_residual():
    _, x = signal()
    res = go(FakeAdditive(decomps=[MutatingDecomposer()]), x)
    assert res.log.steps[0].outcome == "error"
    assert np.array_equal(res.residual, x)


def test_rolled_back_step_leaves_residual_unchanged():
    s, x = signal(amp=3.0)
    m = FakeAdditive(decomps=[FixedDecomposer("fazla", 1.5 * s)])
    res = go(m, x)
    assert res.log.steps[0].outcome == "rolled_back"
    assert "oversubtraction" in res.log.steps[0].conservation["failed"]
    assert np.array_equal(res.residual, x) and res.components == []


def test_below_noise_component_rejected():
    _, x = signal()
    m = FakeAdditive(decomps=[FixedDecomposer("minik", np.full(N, 1e-6))])
    assert go(m, x).log.steps[0].outcome == "below_noise"


def test_original_untouched_after_run():
    _, x = signal()
    env = make_env(x)
    before = payload_digest(env.payload)
    run(FakeAdditive(decomps=[FractionDecomposer()]), env, RuleBasedScorer(), LoopConfig(budget=5))
    assert payload_digest(env.payload) == before


def test_final_conservation_holds():
    _, x = signal()
    m = FakeAdditive(decomps=[FractionDecomposer(scope="local"), FractionDecomposer("g")])
    res = go(m, x, budget=4, block_size=1000, overlap=50)
    recon = m.combine(res.components, res.residual)
    assert np.max(np.abs(recon - x)) <= 1e-10 * np.max(np.abs(x))


def test_candidates_scored_and_stored():
    m = FakeAdditive(decomps=[FractionDecomposer()], sigs=[AlwaysSignature("a", 0.9)])
    res = go(m, signal()[1], budget=2)
    assert len(res.store.all()) == 2 == len(res.components)
    assert all(c.distribution["a"] > 0.5 for c in res.store.all())
    accepted = [s for s in res.log.steps if s.outcome == "accepted"]
    assert [s.bucket_moves[0]["id"] for s in accepted] == [c.id for c in res.store.all()]


def _cfg_parallel(par):
    return dict(budget=3, block_size=1024, overlap=64, parallel=par)


def test_parallel_and_sequential_same_log():
    _, x = signal()
    m = FakeAdditive(decomps=[FractionDecomposer(scope="local"), FractionDecomposer("g")])
    a = go(m, x, **_cfg_parallel(True))
    b = go(m, x, **_cfg_parallel(False))
    assert a.log.reproducible_view() == b.log.reproducible_view()
    assert np.array_equal(a.residual, b.residual)


def test_rerun_is_identical():
    _, x = signal()
    m = FakeAdditive(decomps=[FractionDecomposer(scope="local"), FractionDecomposer("g")])
    a, b = go(m, x, **_cfg_parallel(False)), go(m, x, **_cfg_parallel(False))
    assert a.log.reproducible_view() == b.log.reproducible_view()
    assert np.array_equal(a.residual, b.residual)


def test_partition_module_runs_single_block():
    env = make_env({"id": np.arange(10)})
    res = run(FakePartition(decomps=[EvenIdPicker()]), env, RuleBasedScorer(), LoopConfig(block_size=3))
    ids = np.sort(np.concatenate([c.materialize()["id"] for c in res.components] + [res.residual["id"]]))
    assert np.array_equal(ids, np.arange(10))
    assert list(res.residual["id"]) == [1, 3, 5, 7, 9]


def test_module_noise_hook_overrides_default():
    class Kanca(FakeAdditive):
        def kalinti_gurultu_mu(self, residual):
            return True

    res = go(Kanca(decomps=[FractionDecomposer()]), signal()[1])
    assert res.log.stop_reasons["global"] == "residual_is_noise" and res.components == []


def test_component_importance_hook():
    class Onemli(FakeAdditive):
        def bilesen_onemi(self, c, r):
            return 50.0

    _, x = signal()
    m = Onemli(decomps=[FixedDecomposer("minik", np.full(N, 1e-6))])
    assert go(m, x).log.steps[0].outcome != "below_noise"
