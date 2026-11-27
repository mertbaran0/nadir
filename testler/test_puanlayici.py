"""Puanlayıcı testleri: BİLİNMİYOR her zaman yarışır, dağılım toplamı 1, deneme cezası (Bonferroni).
Bağlı: cekirdek.puanlayici, testler.sahte_moduller.
"""
import numpy as np

from cekirdek.puanlayici import UNKNOWN, RuleBasedScorer, bonferroni
from testler.sahte_moduller import AlwaysSignature, comp


def c():
    return comp(np.ones(4), "x")


def test_unknown_always_present_and_sums_to_one():
    d = RuleBasedScorer().score(c(), [AlwaysSignature("a", 0.7)])
    assert UNKNOWN in d and abs(sum(d.values()) - 1) < 1e-12
    assert d["a"] > d[UNKNOWN]


def test_no_match_goes_unknown():
    d = RuleBasedScorer().score(c(), [AlwaysSignature("a", 0.0), AlwaysSignature("b", 0.0)])
    assert d[UNKNOWN] == 1.0 and d["a"] == 0.0


def test_no_signatures_is_unknown():
    assert RuleBasedScorer().score(c(), []) == {UNKNOWN: 1.0}


def test_match_out_of_range_is_clipped():
    d = RuleBasedScorer().score(c(), [AlwaysSignature("a", 3.0)])
    assert d[UNKNOWN] == 0.0 and d["a"] == 1.0


def test_bonferroni():
    assert bonferroni(0.001, 50) == 0.05
    assert bonferroni(0.5, 10) == 1.0
    assert bonferroni(0.2, 0) == 0.2


# --- Öğrenen puanlayıcı (6a) ---
from cekirdek.modul_arayuzu import Component, Provenance  # noqa: E402
from cekirdek.ogrenme import LojistikRegresyon, MahalanobisAcikKume, Standartlastirici  # noqa: E402
from cekirdek.puanlayici import OgrenenPuanlayici  # noqa: E402


def _paket():
    rng = np.random.default_rng(0)
    M = np.array([[0.0, 0.0], [6.0, 0.0], [0.0, 6.0]])
    y = rng.integers(0, 3, 600)
    X = M[y] + rng.normal(0, 0.7, (600, 2))
    s = Standartlastirici().uydur(X)
    Z = s.donustur(X)
    return {"siniflar": ["a", "b", "c"], "olcek": s, "model": LojistikRegresyon(3).egit(Z, y), "sicaklik": 1.0,
            "acik_kume": MahalanobisAcikKume().uydur(Z, y, Z, y)}


def _bil(x, kaynak="herhangi"):
    return Component(params={}, provenance=Provenance(kaynak, 0, 0, None), data=np.asarray(x, float))


def _imzalar(*adlar):
    return [AlwaysSignature(a, 0.0) for a in adlar]


def test_ogrenen_toplam_bir_ve_bilinmiyor_var():
    p = OgrenenPuanlayici(lambda c: c.materialize(), _paket())
    d = p.score(_bil([6.0, 0.0]), _imzalar("a", "b", "c"))
    assert UNKNOWN in d and abs(sum(d.values()) - 1) < 1e-12
    assert max(d, key=d.get) == "b"


def test_ogrenen_provenance_bakmaz():
    p = OgrenenPuanlayici(lambda c: c.materialize(), _paket())
    assert p.score(_bil([0, 6], "x"), _imzalar("a", "b", "c")) == p.score(_bil([0, 6], "y"), _imzalar("a", "b", "c"))


def test_ogrenen_uzak_ornek_bilinmiyor():
    p = OgrenenPuanlayici(lambda c: c.materialize(), _paket())
    d = p.score(_bil([60.0, 60.0]), _imzalar("a", "b", "c"))
    assert d[UNKNOWN] == 1.0


def test_ogrenen_imzasi_olmayan_sinifin_payi_bilinmiyora_gider():
    p = OgrenenPuanlayici(lambda c: c.materialize(), _paket())
    d = p.score(_bil([6.0, 0.0]), _imzalar("a", "c"))
    assert set(d) == {"a", "c", UNKNOWN} and d[UNKNOWN] > 0.9


def test_ogrenen_bozuk_ozellik_bilinmiyor():
    p = OgrenenPuanlayici(lambda c: np.array([np.nan, 1.0]), _paket())
    assert p.score(_bil([0, 0]), _imzalar("a"))[UNKNOWN] == 1.0
