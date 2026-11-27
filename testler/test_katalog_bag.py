"""45. dal: köken kayıtlı katalog bağlama (eşleşme / uyuşmazlık / yeni / kaçırılan / çelişkili) ve rastlantı oranı.
Bağlı: cekirdek.katalog_bag."""
import hashlib

import pytest


def _k(kimlik, konum, nitelik=None, hata=None):
    from cekirdek.katalog_bag import Kayit
    return Kayit(kimlik, dict(konum), dict(nitelik or {}), dict(hata or {}))


def _kaynak():
    from cekirdek.katalog_bag import Kaynak
    return Kaynak("deneme", "1", "yok", "belgelenmis", "0" * 64)


def test_durumlar_ve_bire_bir():
    from cekirdek.katalog_bag import bagla
    kat = [_k("A", {"t": 10.0}, {"dm": 560.0}, {"t": 0.0, "dm": 2.0}),
           _k("B", {"t": 20.0}, {"dm": 560.0}, {"t": 0.0, "dm": 2.0}),
           _k("C", {"t": 30.0}, {"dm": 560.0}, {"t": 0.0, "dm": 2.0})]
    ad = [_k("a1", {"t": 10.01}, {"dm": 561.0}, {"t": 0.025, "dm": 2.0}),     # eşleşme
          _k("a2", {"t": 10.04}, {"dm": 561.0}, {"t": 0.025, "dm": 2.0}),     # A'ya ikinci aday: bire bir → yeni
          _k("b1", {"t": 19.97}, {"dm": 600.0}, {"t": 0.025, "dm": 2.0}),     # konum tutar, DM tutmaz → uyuşmazlık
          _k("x", {"t": 50.0}, {"dm": 560.0}, {"t": 0.025, "dm": 2.0})]       # yeni
    s = bagla(ad, kat, _kaynak(), konum_k=2.0, nitelik_k=3.0)
    d = {r["aday"]: r for r in s["adaylar"]}
    assert d["a1"]["durum"] == "eslesme" and d["a1"]["katalog"] == "A"
    assert d["a2"]["durum"] == "yeni"
    assert d["b1"]["durum"] == "uyusmazlik" and d["b1"]["uyusmayan"] == ["dm"]
    assert d["x"]["durum"] == "yeni"
    assert s["kacirilan"] == ["C"]
    assert len(s["adaylar"]) == 4                                               # hiçbir aday silinmez
    assert s["kaynak"]["sha256"] == "0" * 64


def test_en_yakin_once():
    from cekirdek.katalog_bag import bagla
    kat = [_k("A", {"t": 10.0}, hata={"t": 0.0}), _k("B", {"t": 10.06}, hata={"t": 0.0})]
    ad = [_k("a", {"t": 10.04}, hata={"t": 0.025}), _k("b", {"t": 10.05}, hata={"t": 0.025})]
    d = {r["aday"]: r["katalog"] for r in bagla(ad, kat, _kaynak(), 2.0)["adaylar"]}
    assert d == {"b": "B", "a": "A"}                                            # b–B (0.01) önce, sonra a–A (0.04)


def test_rastlanti_orani():
    import numpy as np
    from cekirdek.katalog_bag import rastlanti
    rng = np.random.default_rng(0)
    kat = [_k(f"K{i}", {"t": float(t)}, hata={"t": 0.0}) for i, t in enumerate(rng.uniform(0, 1000, 20))]
    ad = [_k(f"a{i}", {"t": float(t)}, hata={"t": 0.025}) for i, t in enumerate(rng.uniform(0, 1000, 500))]
    r = rastlanti(ad, kat, 2.0, eksen="t", aralik=(0.0, 1000.0), kaydirmalar=np.linspace(1, 100, 50))
    beklenen = 500 * 20 * 0.1 / 1000                                            # yoğunluk × pencere
    assert abs(r["E0"] - beklenen) < 0.6 and len(r["sayilar"]) == 50


def test_celiski():
    from cekirdek.katalog_bag import bagla, celiski
    ad = [_k("a", {"t": 10.0}, {"dm": 560.0}, {"t": 0.025, "dm": 2.0})]
    s1 = bagla(ad, [_k("A", {"t": 10.0}, {"dm": 560.0}, {"t": 0.0, "dm": 1.0})], _kaynak(), 2.0, 3.0)
    s2 = bagla(ad, [_k("Z", {"t": 10.0}, {"dm": 700.0}, {"t": 0.0, "dm": 1.0})], _kaynak(), 2.0, 3.0)
    c = celiski([s1, s2])
    assert c == {"a": ["eslesme", "uyusmazlik"]}
    assert celiski([s1, s1]) == {}


def test_kaynak_dosya_ozeti(tmp_path):
    from cekirdek.katalog_bag import kaynak_dosyadan, kaynak_tablodan
    y = tmp_path / "k.csv"
    y.write_bytes(b"a,b\n1,2\n")
    k = kaynak_dosyadan(y, "k", "1", "adres", "belgelenmis")
    assert k.sha256 == hashlib.sha256(b"a,b\n1,2\n").hexdigest()
    t1 = kaynak_tablodan({"x": 1.0, "y": 2.0}, "t", "1", "kod", "belgelenmis")
    t2 = kaynak_tablodan({"y": 2.0, "x": 1.0}, "t", "1", "kod", "belgelenmis")
    assert t1.sha256 == t2.sha256                                               # kanonik JSON
    with pytest.raises(ValueError):
        kaynak_tablodan({}, "t", "1", "kod", "uydurma_guven")
