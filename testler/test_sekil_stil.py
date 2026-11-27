"""Makale şekil biçimi: genişlik ≤ 180 mm, 300 dpi PNG + vektör PDF, Wilson aralığı, Poisson aralığı.
Bağlı: makale_sekil.stil."""
import os

import pytest

pytest.importorskip("matplotlib")


def test_genislik_ve_kayit(tmp_path):
    from makale_sekil import stil
    fig = stil.sekil(180, 60)
    w, h = fig.get_size_inches()
    assert abs(w * 25.4 - 180) < 0.01 and abs(h * 25.4 - 60) < 0.01
    with pytest.raises(ValueError):
        stil.sekil(181, 60)
    yollar = stil.kaydet(fig, "deneme", klasor=str(tmp_path))
    assert all(os.path.getsize(y) > 0 for y in yollar)
    assert {os.path.splitext(y)[1] for y in yollar} == {".pdf", ".png"}


def test_aralik():
    from makale_sekil import stil
    a, b = stil.wilson(119, 133)
    assert a < 119 / 133 < b and 0.82 < a < 0.85
    lo, hi = stil.poisson(0)
    assert lo == 0 and 3.6 < hi < 3.8
    lo, hi = stil.poisson(8)
    assert 3.4 < lo < 3.5 and 15.7 < hi < 15.8
