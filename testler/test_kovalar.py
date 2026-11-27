"""Kova testleri: iki eksenli eşleme tablosu, güven bantları, silme yasağı, hareket geçmişi, yeniden puanlama.
Bağlı: cekirdek.kovalar, cekirdek.puanlayici, testler.sahte_moduller.
"""
import numpy as np
import pytest

from cekirdek.kovalar import (
    Band,
    Bucket,
    BucketStore,
    Candidate,
    TestStatus,
    assign_bucket,
    band_of,
)
from cekirdek.puanlayici import UNKNOWN, RuleBasedScorer
from testler.sahte_moduller import AlwaysSignature, comp

H, M, L = Band.HIGH, Band.MEDIUM, Band.LOW
U, P, F = TestStatus.UNTESTED, TestStatus.PASSED, TestStatus.FAILED


@pytest.mark.parametrize(
    "band,status,bucket,conflict",
    [
        (H, U, Bucket.K3, False), (H, P, Bucket.K1, False), (H, F, Bucket.K4, True),
        (M, U, Bucket.K3, False), (M, P, Bucket.K2, False), (M, F, Bucket.K4, False),
        (L, U, Bucket.K4, False), (L, P, Bucket.K2, False), (L, F, Bucket.K4, False),
    ],
)
def test_assign_bucket_table(band, status, bucket, conflict):
    assert assign_bucket(band, status) == (bucket, conflict)


def test_band_unknown_dominant_is_low():
    assert band_of({"a": 0.3, UNKNOWN: 0.7}) == L


def test_band_thresholds():
    assert band_of({"a": 0.80, UNKNOWN: 0.20}) == H
    assert band_of({"a": 0.79, UNKNOWN: 0.21}) == M
    assert band_of({"a": 0.50, "b": 0.30, UNKNOWN: 0.20}) == M
    assert band_of({"a": 0.49, "b": 0.30, UNKNOWN: 0.21}) == L


def high_candidate(cid="c1"):
    return Candidate(id=cid, component_index=0, distribution={"a": 0.9, UNKNOWN: 0.1})


def test_store_has_no_delete():
    s = BucketStore()
    assert not any(hasattr(s, n) for n in ("remove", "delete", "pop", "discard", "__delitem__", "clear"))


def test_failed_test_moves_to_k4_and_keeps_history():
    s = BucketStore()
    s.add(high_candidate(), "eklendi", "1", tick=0)
    assert s.all()[0].bucket == Bucket.K3
    s.set_test_status("c1", P, "sınav geçti", "1", tick=1)
    assert s.all()[0].bucket == Bucket.K1
    s.set_test_status("c1", F, "ikinci sınav kaldı", "1", tick=2)
    c = s.all()[0]
    assert c.bucket == Bucket.K4 and c.conflict
    assert [h.old for h in c.history] == [None, Bucket.K3, Bucket.K1]
    assert [h.new for h in c.history] == [Bucket.K3, Bucket.K1, Bucket.K4]
    assert [h.tick for h in c.history] == [0, 1, 2]


def test_rescore_keeps_old_entries():
    s = BucketStore()
    s.add(high_candidate(), "eklendi", "1", tick=0)
    comps = [comp(np.ones(3), "x")]
    s.rescore(RuleBasedScorer(), comps, [AlwaysSignature("a", 0.0)], "2", tick=1)
    c = s.all()[0]
    assert len(s.all()) == 1
    assert [h.library_version for h in c.history] == ["1", "2"]
    assert c.distribution[UNKNOWN] == 1.0 and c.bucket == Bucket.K4


def test_by_bucket_and_duplicate_id():
    s = BucketStore()
    s.add(high_candidate("a"), "e", "1", tick=0)
    assert [c.id for c in s.by_bucket(Bucket.K3)] == ["a"]
    with pytest.raises(ValueError):
        s.add(high_candidate("a"), "e", "1", tick=1)


def test_new_candidates_are_uncalibrated():
    s = BucketStore()
    s.add(high_candidate(), "e", "1", tick=0)
    assert all(not c.calibrated for c in s.all())
