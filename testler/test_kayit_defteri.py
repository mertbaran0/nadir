"""Kayıt defteri testleri: sözleşmeye uymayan modülün reddi ve tanı yarışması (eşik, beraberlik, hata).
Bağlı: cekirdek.kayit_defteri, testler.sahte_moduller.
"""
import pytest

from cekirdek.kayit_defteri import ModuleContractError, Registry
from testler.sahte_moduller import BrokenRecognize, FakeAdditive, FakePartition


def reg(*mods):
    r = Registry()
    for m in mods:
        r.register(m)
    return r


def test_rejects_non_module_object():
    with pytest.raises(ModuleContractError):
        Registry().register(object())


def test_rejects_bad_version_and_kind():
    m = FakeAdditive("a")
    m.version = "1.0"
    with pytest.raises(ModuleContractError):
        Registry().register(m)
    m2 = FakeAdditive("b")
    m2.kind = "x"
    with pytest.raises(ModuleContractError):
        Registry().register(m2)
    m3 = FakeAdditive("")
    with pytest.raises(ModuleContractError):
        Registry().register(m3)


def test_rejects_additive_without_as_array():
    class NoArray(FakeAdditive):
        as_array = FakeAdditive.__mro__[1].as_array  # Module'ün varsayılanı

    with pytest.raises(ModuleContractError):
        Registry().register(NoArray("n"))


def test_rejects_partition_without_item_ids():
    class NoIds(FakePartition):
        item_ids = FakePartition.__mro__[1].item_ids

    with pytest.raises(ModuleContractError):
        Registry().register(NoIds("n"))


def test_rejects_duplicate_name():
    with pytest.raises(ModuleContractError):
        reg(FakeAdditive("a"), FakeAdditive("a"))


def test_accepts_highest_score():
    out = reg(FakeAdditive("a", 0.9), FakeAdditive("b", 0.6)).recognize("x")
    assert out.status == "accepted" and out.module.name == "a"
    assert set(out.scores) == {"a", "b"}


def test_low_score_is_unknown():
    out = reg(FakeAdditive("a", 0.4)).recognize("x")
    assert out.status == "unknown_low" and out.module is None


def test_tie_is_unknown():
    out = reg(FakeAdditive("a", 0.80), FakeAdditive("b", 0.75)).recognize("x")
    assert out.status == "unknown_tie" and out.module is None


def test_recognize_exception_does_not_crash():
    out = reg(BrokenRecognize(), FakeAdditive("a", 0.9)).recognize("x")
    assert out.module.name == "a"
    assert out.scores["broken"].score == 0.0 and "hata" in out.scores["broken"].reason


def test_no_modules():
    assert Registry().recognize("x").status == "no_modules"
