"""Aday resimleri testleri (18. dal): 2×64×64, sonlu; dispers darbe frekans–zaman resminde ortada dikey çizgi, DM–zaman
resminde ortada tepe ("papyon" merkezi); saf gürültüde merkez öne çıkmaz; ekleme resmi, aramanın bulduğu konuma ortalanır."""
import numpy as np
import pytest

from gercek.goruntu import BIN, DM_YARI, KANAL, goruntu
from gercek.kesit import EklenenDarbe, darbe_ekle
from moduller.rf.modul import RFGeometri

F = tuple(1774.53125 - 12.5 * np.arange(64))
GEO = RFGeometri(655.36e-6, F)
M = np.r_[np.ones(53, bool), np.zeros(11, bool)]


def _x(darbe=True, tohum=0):
    rng = np.random.default_rng(tohum)
    z = rng.normal(size=(64, 7600)) * M[:, None]
    if darbe:
        z = z + darbe_ekle(z, GEO, M, EklenenDarbe(565.0, 3000, 0.004, 1450.0, 2000.0, 40.0))
    return z


def test_boyut_ve_sonluluk():
    g = goruntu(_x(), M, GEO, 565.0, 3003, 6)
    assert g.shape == (2, KANAL, BIN) and g.dtype == np.float32 and np.all(np.isfinite(g))
    assert DM_YARI == 50.0


def test_darbe_ortada():
    g = goruntu(_x(), M, GEO, 565.0, 3003, 6)
    ft, dt = g[0], g[1]
    orta = slice(BIN // 2 - 2, BIN // 2 + 2)
    assert ft[:53, orta].mean() > 1.0 and abs(ft[:53, :20].mean()) < 0.5
    tepe = np.unravel_index(int(np.argmax(dt)), dt.shape)
    assert abs(tepe[0] - KANAL // 2) <= 3 and abs(tepe[1] - BIN // 2) <= 2


def test_gurultude_merkez_one_cikmaz():
    g = goruntu(_x(darbe=False, tohum=3), M, GEO, 565.0, 3003, 6)
    orta = slice(BIN // 2 - 2, BIN // 2 + 2)
    assert abs(g[0][:53, orta].mean()) < 0.5 and g[1].max() < 6.0
