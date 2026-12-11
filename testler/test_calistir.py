"""Tek komutluk giriş noktası testleri: dosya toplama, reddedilen dosyanın rapora girmesi, tek son etiket, kör kol seçimi,
çekirdek taramasından parlak maske. Ağır adımlar (çekirdek taraması, A5) sahte işlevlerle değiştirilir.
Bağlı: gercek.calistir."""
import os
import sys

import numpy as np
import pytest

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, KOK)

from gercek import calistir as C  # noqa: E402


def test_dosya_topla(tmp_path):
    (tmp_path / "a.fil").write_bytes(b"x")
    (tmp_path / "b.txt").write_bytes(b"x")
    (tmp_path / "alt").mkdir()
    (tmp_path / "alt" / "c.fil").write_bytes(b"x")
    D = C.dosya_topla([str(tmp_path)])
    assert sorted(os.path.basename(y) for y in D.values()) == ["a.fil", "c.fil"]
    assert set(D) == {"a", "c"}


def test_parlak_maske():
    ar = C.parlak_maske({"f": [{"t_s": 10.0, "snr": 20.0}, {"t_s": 30.0, "snr": 9.0}]}, {"f": 60.0})
    assert ar["f"] == [[8.0, 12.0]] or ar["f"] == [(8.0, 12.0)]


def _sahte(monkeypatch, pencere):
    def kabul(yol):
        if yol.endswith("kotu.fil"):
            return {"kabul": False, "neden": "bilinmiyor (test)", "modul": None}
        return {"kabul": True, "neden": "rf", "modul": "rf", "sha256": "abc"}

    def bagla(yol):
        return {"durum": "eslesme" if pencere else "yeni", "kaynak": "X" if pencere else None,
                "pencere": list(pencere) if pencere else None}

    def tara(a):
        _, yol, ad, k = a
        T = {"testler": {"kimlik": "evet", "sifir_dm": "hayir", "kenar": "hayir", "tek_kanal": "hayir"}}
        if k is None:
            kayit = [{"t_s": 5.0, "dm": 565.0, "snr": 9.0, "kova": "K1_gercek", **T},
                     {"t_s": 20.0, "dm": 100.0, "snr": 5.9, "kova": "K4_bilinmiyor", **T},
                     {"t_s": 40.0, "dm": 565.0, "snr": 30.0, "kova": "K1_gercek", **T}]
        else:
            kayit = [{"t_s": 3.0 + k, "dm": 300.0, "snr": 6.5, "kova": "K2_parazit", **T}]
        return {"kayit": [{**c, "X": np.zeros((2, 64, 64))} for c in kayit], "korunum": [1e-14]}

    monkeypatch.setattr(C, "_kabul", kabul)
    monkeypatch.setattr(C, "_bagla", bagla)
    monkeypatch.setattr(C, "_tara_is", tara)
    monkeypatch.setattr(C, "_sure", lambda yol: 60.0)
    monkeypatch.setattr(C, "_karar", lambda testler, L, kimlikli: "H1")
    monkeypatch.setattr(C, "_fikir", lambda bolgeler, D, cikti, isci: {})


@pytest.mark.parametrize("pencere", [(550.0, 582.0), None])
def test_calistir_sahte(tmp_path, monkeypatch, pencere):
    _sahte(monkeypatch, pencere)
    v = tmp_path / "veri"
    v.mkdir()
    for n in ("iyi", "kotu"):
        (v / f"{n}.fil").write_bytes(b"x")
    R = C.calistir([str(v)], str(tmp_path / "out"), isci=0)
    # reddedilen dosya sessizce düşmez
    assert R["dosyalar"]["kotu"]["kabul"] is False and "bilinmiyor" in R["dosyalar"]["kotu"]["neden"]
    A = R["dosyalar"]["iyi"]["adaylar"]
    assert len(A) == 3 and all(a["etiket"] in ("tespit", "K1", "K2", "K3", "K4") for a in A)
    assert R["dosyalar"]["iyi"]["kol"] == ("Y_E" if pencere else "Y_S")
    # parlak aday (S/N 30) maskelenir, maske raporda
    assert any(a <= 40.0 <= b for a, b in R["dosyalar"]["iyi"]["maske"])
    assert R["korunum_en_buyuk"] <= 1e-10
    assert os.path.isfile(tmp_path / "out" / "rapor.json") and os.path.isfile(tmp_path / "out" / "rapor.md")
    assert R["k4"] == 1
