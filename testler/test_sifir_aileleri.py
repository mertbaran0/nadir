"""41. dal Görev 3: RF sıfır dünya aileleri. R (süpürme yönünü çevirme) dağılmış darbeyi bozar, geniş bant paraziti korur;
zaman tersi ile frekans çevirme birlikte uygulanamaz; sızıntı ölçümünde "r" türü. Bağlı: moduller.rf.sifir_aileleri,
gercek.dunya_deney.
"""
import numpy as np
import pytest

from moduller.rf.modul import RFGeometri


def _veri(dm=560.0, a=1.6, rfi=False, seed=0):
    from sentetik.fizik import dm_gecikme_s
    geo = RFGeometri(7.68e-4, tuple(1732.0 - 4.0 * np.arange(96)))
    rng = np.random.default_rng(seed)
    z = rng.normal(size=(96, 6000))
    f = np.asarray(geo.f)
    kay = np.rint(dm_gecikme_s(dm, f, f[0]) / geo.tsamp_s).astype(int)
    for c in range(96):
        z[c, 1500 + kay[c]:1500 + kay[c] + 4] += a
    if rfi:
        z[:, 4000:4003] += 3.0
    return z, geo


def _en_iyi_snr(z, geo):
    from gercek.tarama import dm_listesi
    from moduller.rf.arama import aday_ara
    m = np.ones(z.shape[0], bool)
    ad = aday_ara(z, geo, dm_listesi(geo, m, (450.0, 650.0)), esik=5.0, kanal_maske=m)
    return max((a.snr for a in ad), default=0.0)


@pytest.mark.parametrize("kip", ["zaman", "frekans"])
def test_R_dagilmis_darbeyi_bozar(kip):
    from moduller.rf.sifir_aileleri import uygula_R
    z, geo = _veri()
    assert _en_iyi_snr(z, geo) > 15
    assert _en_iyi_snr(uygula_R(z, kip), geo) < 6


def test_R_genis_bant_paraziti_korur():
    from moduller.rf.sifir_aileleri import uygula_R
    z, _ = _veri(a=0.0, rfi=True)
    for kip in ("zaman", "frekans"):
        y = uygula_R(z, kip)
        assert abs(y.sum(0).max() - z.sum(0).max()) <= 0.01 * z.sum(0).max()


def test_zaman_ve_frekans_birlikte_yasak():
    from moduller.rf.sifir_aileleri import bilesik, frekans_cevir, zaman_ters
    with pytest.raises(ValueError, match="tek oy"):
        bilesik(zaman_ters, frekans_cevir)
    z, _ = _veri(a=0.0)
    assert np.array_equal(bilesik(zaman_ters)(z), z[:, ::-1])


def test_aileler_etiketli():
    from moduller.rf.sifir_aileleri import AILELER
    assert AILELER["C"] == ("dagilmis_darbe",) and AILELER["R"] == ("dagilmis_darbe",)
    assert "Z" not in AILELER


def test_sizinti_donusumu_r_turu():
    from gercek.dunya_deney import _dunya_donustur
    z, geo = _veri(a=0.0)
    m = np.ones(96, bool)
    m[90:] = False
    y, my = _dunya_donustur(z, m, geo.f, 3, "r")
    assert np.array_equal(y, z[:, ::-1]) and np.array_equal(my, m)
    y2, _ = _dunya_donustur(z, m, geo.f, 3, "tn")          # eski davranış: ters + kanal permütasyonu
    assert not np.array_equal(y2, z[:, ::-1])
