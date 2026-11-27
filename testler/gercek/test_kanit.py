"""Dava dosyası kanıt testleri (14. dal): dispers darbe ν⁻² parmak izini taşır, DM 0 ve negatif DM'de zayıftır, ham veride
görünür, SVD bileşeninde değil; ν⁻¹ süpürmeli sahte darbe parmak izini taşımaz; sıfır DM'li geniş bant patlama "mazeretli";
bant sınırlı darbenin tayf merkezi ve genişliği bulunur; ses teşhisi vektörü sabit boyutlu ve normalleştirilmiş."""
import numpy as np
import pytest

from gercek.kanit import TS_SATIR, kanitlar, kaydir_topla
from gercek.kesit import EklenenDarbe, darbe_ekle
from moduller.rf.modul import RFGeometri

C, T = 48, 6000
GEO = RFGeometri(655.36e-6, tuple(np.linspace(1774.5, 1124.5, C)))
M = np.ones(C, bool)
I0 = 2000


def _gurultu(tohum=0):
    return np.random.default_rng(tohum).normal(size=(C, T))


def _darbe(snr=40.0, f_merkez=1450.0, fwhm=2000.0, w=0.004):
    return darbe_ekle(np.zeros((C, T)), GEO, M, EklenenDarbe(565.0, I0, w, f_merkez, fwhm, snr))


def _ussel_darbe(us, snr_olcek=3.0):
    """Gecikmesi ν^us ile ölçeklenen (us ≠ −2) sahte süpürme; bant boyu gecikme DM 565'inkiyle aynı."""
    f = np.asarray(GEO.f)
    toplam = 4.148808e3 * 565.0 * (f.min() ** -2 - f.max() ** -2)
    gec = toplam * (f ** us - f.max() ** us) / (f.min() ** us - f.max() ** us)
    x = np.zeros((C, T))
    t = np.arange(T)
    for c in range(C):
        x[c] = snr_olcek * np.exp(-0.5 * ((t - I0 - gec[c] / GEO.tsamp_s) / 3.0) ** 2)
    return x


def test_kaydir_topla_negatif_dm():
    x = np.zeros((C, T))
    x[:, 100] = 1.0  # dağılmamış (sıfır DM) olay
    s0, g0 = kaydir_topla(x, M, GEO, 0.0)
    assert s0[100] == C and g0 == (0, T)
    sn, (a, b) = kaydir_topla(x, M, GEO, -50.0)
    assert sn.max() < C and a > 0  # negatif DM'de toplanmaz; geçerli bölge baştan kısalır


def test_gercek_darbe_kanitlari():
    k = kanitlar(_gurultu() + _darbe(), M, GEO, 565.0, I0, 6)
    assert set(TS_SATIR) <= set(k)
    assert abs(k["alfa"] + 2) < 0.2 and k["alfa_sapma"] < 3.0
    assert k["snr_ham"] > 25 and k["bilesen_orani"] < 0.3
    assert k["dm0_orani"] < 0.4 and k["negatif_dm_snr"] < 6
    assert k["en_parlak_kanal_payi"] < 0.15
    assert k["ses"].shape == (512,) and abs(k["ses"].mean()) < 1e-9 and abs(k["ses"].std() - 1) < 1e-9


def test_sahte_supurme_parmak_izi_tasimaz():
    k = kanitlar(_gurultu(1) + _ussel_darbe(-1.0), M, GEO, 565.0, I0, 6)
    assert k["alfa_sapma"] > 5.0


def test_sifir_dm_patlama_mazeretli():
    x = _gurultu(2)
    x[:, I0:I0 + 6] += 3.0
    k = kanitlar(x, M, GEO, 565.0, I0, 6)
    assert k["dm0_orani"] > 1.0


def test_bant_sinirli_tayf():
    k = kanitlar(_gurultu(3) + _darbe(snr=60.0, f_merkez=1600.0, fwhm=200.0), M, GEO, 565.0, I0, 6)
    assert abs(k["f_merkez"] - 1600.0) < 50.0 and 130.0 < k["bant_fwhm"] < 300.0
