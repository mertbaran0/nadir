"""Kıyas yöntemleri testleri: ZDMF geniş bant olayı kaldırır; korumalı RF zinciri korunumludur; yöntem listesi.
Bağlı: kiyas.yontemler, moduller.rf, sentetik.
"""
import numpy as np

from kiyas.yontemler import YONTEMLER, rf_korumali, zdmf
from moduller.rf.modul import RFGeometri
from sentetik.ayar import DarbeAyari, ParazitK1
from sentetik.uretec import uret
from testler.rf.yardimci import O, ayar

GEO = RFGeometri(O.tsamp_s, tuple(O.frekanslar_mhz))


def test_zdmf_removes_identical_broadband_event():
    x = np.random.default_rng(0).normal(size=(16, 500))
    x[:, 100] += 10.0
    y = zdmf(x)
    assert abs(y.mean(axis=0)[100]) < 1e-9 and np.allclose(y.mean(axis=0), 0.0, atol=1e-9)


def test_rf_chain_is_conservative():
    x = uret(ayar(darbeler=(DarbeAyari("frb", 300.0, 0.04, 30.0, ilk_varis_s=5.0),),
                  k1=(ParazitK1("dar", 2.0, 0.1), ParazitK1("genis", 2.0, 0.05)))).veri[0]
    temiz, bilesenler = rf_korumali(x, GEO, bilesenleri_dondur=True)
    assert np.max(np.abs(x - (temiz + sum(bilesenler)))) <= 1e-10 * np.max(np.abs(x))
    assert len(bilesenler) >= 2


def test_method_registry():
    assert list(YONTEMLER) == ["ham", "zdmf", "iqrm", "iqrm_zdmf", "rf_korumali", "medyan_zemin", "komsu_fark", "svd_prizma",
                               "hizli_avci", "kalbur", "etiketle", "svd_zdmf"]


def test_svd_zdmf_zinciri():
    """12. dal: svd_zdmf = zdmf(svd_prizma(x)); maskeli (sıfır) kanal sıfır kalır."""
    from kiyas.yontemler import zdmf
    from moduller.rf.zemin import ayir
    rng = np.random.default_rng(5)
    x = rng.normal(size=(16, 2000)) + np.sin(np.linspace(0, 20, 2000))[None, :]
    x[-2:] = 0.0
    y = YONTEMLER["svd_zdmf"](x, GEO)
    beklenen = zdmf(ayir("svd_prizma", x, GEO)[0])
    beklenen[-2:] = 0.0
    assert np.allclose(y, beklenen) and np.all(y[-2:] == 0)
