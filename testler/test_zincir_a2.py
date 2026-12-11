"""78. dal testleri: blok riski (yalnız maske dışı dünya adayları), sınıf ataması, yönetici değerlendirmesinin küresel
karşılığının standart_72.yontem ile aynı olması, C kalibrasyonu ve ayrı tutulan eklemelerde McNemar yönü.
Bağlı: gercek.zincir_a2."""
import os
import sys

import numpy as np

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, KOK)

from gercek import zincir_a2 as Z  # noqa: E402


def test_blok_riski_maske_disi():
    sure = {"a": 20.0}
    ar = {"a": [(0.0, 2.0)]}
    adaylar = [("a", 1.0), ("a", 3.0), ("a", 9.0), ("a", 17.0), ("a", 17.5)]
    r = Z.blok_riski(adaylar, sure, ar)
    assert r == {("a", 0): 1, ("a", 1): 1, ("a", 2): 2}


def test_sinif_atama_havuzlu():
    risk = {("a", i): float(i) for i in range(20)}
    s = Z.siniflar(risk)
    assert s[("a", 19)] == 2 and s[("a", 18)] == 1 and s[("a", 0)] == 0
    assert sum(v == 2 for v in s.values()) == 1 and sum(v == 1 for v in s.values()) == 3


def _rows():
    rng = np.random.default_rng(0)
    rows = []
    for rol, n in (("T", 400), ("C", 200)):
        for i in range(n):
            rows.append({"dosya": "a", "rol": rol, "t_s": float(rng.uniform(0, 3600)), "puan": float(rng.normal(5, 1))})
    rows.append({"dosya": "a", "rol": "ileri", "t_s": 100.0, "puan": 9.0})
    rows.append({"dosya": "a", "rol": "ileri", "t_s": 200.0, "puan": 5.0})
    return rows


def test_tek_sinifta_kuresel_ile_ayni():
    from gercek.standart_72 import yontem
    rows = _rows()
    sureler, ar = {"a": 3600.0}, {"a": []}
    liste = [{"dosya": "a", "t_s": 100.0}, {"dosya": "a", "t_s": 200.0}]
    sinif = {("a", b): 0 for b in range(451)}
    o = Z.yonetici_kol(rows, sinif, [np.array([8.0, 9.5])], liste, sureler, ar)
    y = yontem(rows, liste, sureler, ar)
    assert o["kuresel_esik"] == y["esik"]
    assert o["bulunan_kuresel"] == y["bulunan"]
    assert o["kullan"] == "kuresel"


def test_mcnemar_yonu():
    k = np.array([True, False, False, False, False, False])
    y = np.array([True, True, True, True, True, True])
    assert Z.mcnemar(k, y) < 0.05
    assert Z.mcnemar(y, k) > 0.5
