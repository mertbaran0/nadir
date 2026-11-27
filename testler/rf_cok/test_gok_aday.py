"""Gök adayı bulma: merkezdeki FRB bulunur ve θ merkeze yakın; iki hüzme arasındaki kaynak ara konuma oturur; saf
gürültüde aday yok.
Bağlı: moduller.rf_cok.gok_aday, moduller.rf_cok.modul, sentetik.
"""
import numpy as np
import pytest

from moduller.rf_cok.gok_aday import gok_adaylari
from moduller.rf_cok.modul import RFCokGeometri
from sentetik.ayar import DarbeAyari
from sentetik.fizik import huzme_konumlari
from sentetik.uretec import uret
from testler.rf_cok.yardimci import O, ayar


def geo(n):
    return RFCokGeometri(O.tsamp_s, tuple(O.frekanslar_mhz), huzme_konumlari(n, 0.2), 0.1)


@pytest.mark.parametrize("konum", [(0.0, 0.0), (0.1, 0.0)])
def test_candidate_position(konum):
    s = uret(ayar(n=3, darbeler=(DarbeAyari("frb", 300.0, 0.04, 40.0, ilk_varis_s=4.0, konum_derece=konum),)))
    a = gok_adaylari(s.veri, geo(3))
    assert len(a) >= 1
    assert a[0].dm == pytest.approx(300.0, rel=0.05)
    assert np.linalg.norm(a[0].theta - np.array(konum)) < 0.05
    assert a[0].iz.shape == (O.n_kanal, O.n_ornek) and a[0].iz.any()


def test_no_candidate_in_noise():
    assert gok_adaylari(uret(ayar(n=3)).veri, geo(3)) == []
