"""Korunum denetçisi testleri: 6 denetimin her biri için bilerek bozulmuş bir senaryo ve sağlam senaryo.
Bağlı: cekirdek.korunum, testler.sahte_moduller.
"""
import numpy as np

from cekirdek.korunum import check_step
from cekirdek.modul_arayuzu import CheckResult
from cekirdek.zarf import LossEntry, loss_digest, payload_digest
from testler.sahte_moduller import FakeAdditive, FakePartition, comp, make_env

N = 4096


def sine_case(seed=0, noise=0.3, amp=1.0):
    rng = np.random.default_rng(seed)
    t = np.arange(N)
    s = amp * np.sin(2 * np.pi * 7.0 * t / 100.0)
    x = s + rng.normal(0.0, noise, N)
    return s, x


def run(module, env, components, before, after, new, digest=None, loss_before=None):
    return check_step(
        module,
        env,
        payload_digest(env.payload) if digest is None else digest,
        loss_digest(env.loss_record) if loss_before is None else loss_before,
        components,
        before,
        after,
        new,
    )


def additive_step(factor=1.0, seed=0):
    s, x = sine_case(seed)
    env = make_env(x)
    c = comp(factor * s, "sin")
    after = x - c.materialize()
    return env, c, x, after


def test_clean_step_passes():
    env, c, x, after = additive_step()
    rep = run(FakeAdditive(), env, [c], x, after, c)
    assert rep.passed, rep.failed_names()
    assert {ch.name for ch in rep.checks} >= {
        "hash", "shape", "recombine", "finite", "loss_record", "oversubtraction"
    }


def test_hash_detects_changed_original():
    env, c, x, after = additive_step()
    rep = run(FakeAdditive(), env, [c], x, after, c, digest="f" * 64)
    assert "hash" in rep.failed_names()


def test_shape_detects_dropped_samples():
    env, c, x, after = additive_step()
    rep = run(FakeAdditive(), env, [c], x, after[:-1], c)
    assert "shape" in rep.failed_names()


def test_recombine_detects_wrong_residual():
    env, c, x, after = additive_step()
    rep = run(FakeAdditive(), env, [c], x, after + 1e-6, c)
    assert "recombine" in rep.failed_names()


def test_recombine_tolerance_boundary():
    env, c, x, after = additive_step()
    bump = 1e-12 * np.max(np.abs(x))
    rep = run(FakeAdditive(), env, [c], x, after + bump, c)
    assert "recombine" not in rep.failed_names()


def test_finite_detects_new_nan():
    env, c, x, after = additive_step()
    bad = after.copy()
    bad[5] = np.nan
    rep = run(FakeAdditive(), env, [c], x, bad, c)
    assert "finite" in rep.failed_names()


def test_finite_ignores_preexisting_nan():
    s, x = sine_case()
    x[3] = np.nan
    env = make_env(x)
    c = comp(s, "sin")
    after = x - c.materialize()
    rep = run(FakeAdditive(), env, [c], x, after, c)
    assert rep.passed, rep.failed_names()


def test_loss_record_change_detected():
    s, x = sine_case()
    env = make_env(x, loss=(LossEntry("kirpilma", "doyma", np.zeros(N, bool)),))
    c = comp(s, "sin")
    rep = run(FakeAdditive(), env, [c], x, x - s, c, loss_before=loss_digest(()))
    assert "loss_record" in rep.failed_names()


def test_oversubtraction_detected():
    env, c, x, after = additive_step(factor=1.5)
    assert "oversubtraction" in run(FakeAdditive(), env, [c], x, after, c).failed_names()


def test_correct_subtraction_not_flagged():
    env, c, x, after = additive_step(factor=1.0)
    assert "oversubtraction" not in run(FakeAdditive(), env, [c], x, after, c).failed_names()


def test_all_zero_data():
    z = np.zeros(N)
    env = make_env(z)
    c = comp(np.zeros(N), "sifir")
    rep = run(FakeAdditive(), env, [c], z, z.copy(), c)
    assert rep.passed, rep.failed_names()


def test_float32_component_ok():
    s, x = sine_case()
    env = make_env(x)
    c = comp(s.astype(np.float32), "sin32")
    after = x - c.materialize()
    rep = run(FakeAdditive(), env, [c], x, after, c)
    assert rep.passed, rep.failed_names()


def test_partition_each_id_once():
    env = make_env({"id": np.arange(10)})
    c = comp({"id": np.array([1, 2])}, "olay")
    good = {"id": np.array([0, 3, 4, 5, 6, 7, 8, 9])}
    bad = {"id": np.array([0, 1, 3, 4, 5, 6, 7, 8, 9])}  # 1 hem bileşende hem kalıntıda
    m = FakePartition()
    assert run(m, env, [c], env.payload, good, c).passed
    assert "recombine" in run(m, env, [c], env.payload, bad, c).failed_names()


def test_extra_check_failure_propagates():
    class Picky(FakeAdditive):
        def extra_checks(self, original, components, residual):
            return [CheckResult("ozel", False, None, None, "modül itiraz etti")]

    env, c, x, after = additive_step()
    rep = run(Picky(), env, [c], x, after, c)
    assert not rep.passed and "ozel" in rep.failed_names()


def test_check_exception_becomes_failure_not_crash():
    class Crashy(FakeAdditive):
        def noise_model(self, data):
            raise RuntimeError("gurultu hesaplanamadi")

    env, c, x, after = additive_step()
    rep = run(Crashy(), env, [c], x, after, c)
    over = next(ch for ch in rep.checks if ch.name == "oversubtraction")
    assert not over.passed and "gurultu hesaplanamadi" in over.detail
