"""Parazit hüzme kazancı kestirimi: üretilen kazançlar (sapma 0.05) ±0.01 içinde; parazitsiz veride 1'ler.
Bağlı: moduller.rf_cok.kazanc, sentetik.
"""
import numpy as np

from moduller.rf_cok.kazanc import parazit_kazanci
from sentetik.ayar import DarbeAyari, ParazitK1
from sentetik.uretec import uret
from testler.rf_cok.yardimci import ayar


def test_gains_recovered():
    for n in (3, 7):
        s = uret(ayar(n=n, k1=(ParazitK1("genis", 2.0, 0.05),),
                      darbeler=(DarbeAyari("frb", 300.0, 0.04, 30.0, ilk_varis_s=4.0),)))
        g = parazit_kazanci(s.veri)
        gercek = np.array(s.gercek["parazit_k1"]["k1_huzme_kazanclari"])
        assert np.allclose(g, gercek / gercek.mean(), atol=0.01), (g, gercek)


def test_no_rfi_gives_ones():
    assert np.allclose(parazit_kazanci(uret(ayar(n=3)).veri), 1.0)
