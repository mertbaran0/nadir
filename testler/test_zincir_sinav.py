"""81. dal testleri: son etiket kuralı, taze iş listesi, Fisher tek yönlü ve iki terimli kalibrasyon. Bağlı: gercek.zincir_sinav."""
import os
import sys

import pytest

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, KOK)

from gercek import zincir_sinav as Z  # noqa: E402


def test_son_etiket():
    assert Z.son_etiket(True, "K4_bilinmiyor") == "tespit"
    assert Z.son_etiket(False, "K4_bilinmiyor") == "K4"
    assert Z.son_etiket(False, "K2_parazit") == "K2"


def test_isler():
    I = Z.isler([("y1", "a"), ("y2", "b")])
    assert sum(1 for a in I if a[0] == "tara" and a[3] is None) == 2
    assert sum(1 for a in I if a[0] == "tara" and a[3] is not None) == 16
    assert sum(1 for a in I if a[0] == "ekle") == 8
    assert {a[3] for a in I if a[0] == "ekle"} == {5, 6, 7, 8}
    assert {a[3] for a in I if a[0] == "tara" and a[3]} == {5, 6, 7, 8, 17, 18, 19, 20}


def test_fisher_alt():
    # aynı oranlar → P büyük; belirgin düşüş → P küçük
    assert Z.fisher_alt(93, 100, 93, 100) > 0.5
    assert Z.fisher_alt(50, 100, 93, 100) < 1e-6
    # küçük örnekte elle: 2x2 [[0,3],[3,0]] → P = 1/20
    assert Z.fisher_alt(0, 3, 3, 3) == pytest.approx(1 / 20)


def test_kalibrasyon():
    assert Z.kalibrasyon(3, 3) == pytest.approx(1.0)
    assert Z.kalibrasyon(3, 15) < 0.01
