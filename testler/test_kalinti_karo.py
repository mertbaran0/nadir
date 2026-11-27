"""42. dal: RF kalıntı karoları, bölge ölçümü, dönüşümler ve yeni üreteçler. Bağlı: moduller.rf.kalinti_karo,
gercek.bilinmeyen_tur.
"""
import numpy as np
import pytest

from moduller.rf.modul import RFGeometri

GEO = RFGeometri(6.5536e-4, tuple(1774.53125 - 12.5 * np.arange(64)))
N = int(round(4.0 / GEO.tsamp_s))


def _gurultu(seed=0):
    return np.random.default_rng(seed).normal(size=(64, N))


def _ekle(tur, snr=40.0, seed=1, merkez=None):
    from gercek.bilinmeyen_tur import desen
    m = np.ones(64, bool)
    return desen(tur, (64, N), GEO, m, merkez or N // 2, snr, tohum=seed)


def test_karo_istatistikleri_sekil_ve_gurultu():
    from moduller.rf.kalinti_karo import karo_istatistikleri
    s = karo_istatistikleri(_gurultu(), np.ones(64, bool), GEO, blok_s=1.0, n_alt=8)
    assert s.shape == (4, 8, 4) and np.all(np.isfinite(s))
    assert abs(np.median(s[..., 0])) < 0.05 and abs(np.median(s[..., 1])) < 0.2     # güç fazlası ~0, basıklık ~0


def test_olu_kanallar_bozmaz():
    from moduller.rf.kalinti_karo import karo_istatistikleri
    z = _gurultu()
    m = np.ones(64, bool)
    m[56:] = False
    z[~m] = 0.0
    s = karo_istatistikleri(z, m, GEO, blok_s=1.0, n_alt=8)
    assert np.all(np.isfinite(s)) and abs(np.median(s[:, :7, 0])) < 0.05


def test_yeni_uretecler():
    P = _ekle("dar_ton")
    kanal_enerji = (P ** 2).sum(1)
    assert (kanal_enerji > 0.01 * kanal_enerji.max()).sum() <= 4                   # birkaç kanal
    assert (np.abs(P).sum(0) > 0).mean() > 0.2                                      # uzun süre
    Q = _ekle("anlik_genis")
    assert ((Q ** 2).sum(1) > 0).mean() > 0.9 and (np.abs(Q).sum(0) > 1e-6).sum() < 20


@pytest.mark.parametrize("tur,dm_isareti,yayilim,sure", [
    ("bilinen", "pozitif", "genis", "anlik"),
    ("ters", "negatif", "genis", "anlik"),
    ("anlik_genis", "sifir", "genis", "anlik"),
    ("dar_ton", None, "dar", "surekli"),
])
def test_bolge_olc_ayirt_eder(tur, dm_isareti, yayilim, sure):
    from moduller.rf.kalinti_karo import bolge_olc
    x = _gurultu(3) + _ekle(tur, 60.0)
    o = bolge_olc(x, np.ones(64, bool), GEO)
    if dm_isareti:
        assert o["dm_isareti"] == dm_isareti
    assert o["yayilim"] == yayilim and o["sure"] == sure


def test_periyodik_dizi_acf_yuksek():
    from moduller.rf.kalinti_karo import bolge_olc
    g = bolge_olc(_gurultu(4), np.ones(64, bool), GEO)
    d = bolge_olc(_gurultu(4) + _ekle("dizi", 60.0), np.ones(64, bool), GEO)
    assert d["acf"] > g["acf"] + 0.2


def test_donusumler():
    from moduller.rf.kalinti_karo import donustur
    x = np.arange(64 * 40, dtype=float).reshape(64, 40)
    rng = np.random.default_rng(0)
    assert np.array_equal(donustur(x, "R", rng), x[:, ::-1])
    assert np.array_equal(donustur(x, "F", rng), x[::-1])
    c = donustur(x, "C", rng)
    assert sorted(map(tuple, c)) == sorted(map(tuple, x)) and not np.array_equal(c, x)
    z = donustur(x, "Z", rng)
    assert np.array_equal(np.sort(z, 1), np.sort(x, 1)) and not np.array_equal(z, x)
    with pytest.raises(ValueError):
        donustur(x, "Q", rng)


def test_dagilmis_darbe_C_ile_bozulur_R_ile_korunur():
    from moduller.rf.kalinti_karo import bolge_olc, donustur
    m = np.ones(64, bool)
    x = _gurultu(5) + _ekle("bilinen", 60.0)
    y0 = bolge_olc(x, m, GEO)["Y"]
    rng = np.random.default_rng(1)
    assert bolge_olc(donustur(x, "C", rng), m, GEO)["Y"] < 0.5 * y0
    assert bolge_olc(donustur(x, "R", rng), m, GEO)["Y"] > 0.8 * y0


def test_vektorlestirilmis_tahlil_eski_dongu_ile_ayni():
    """Hız için vektörleştirilen dedispersiyon ve kutu S/N, eski tek tek döngüyle aynı sonucu vermeli."""
    from gercek.kalinti_muayene import ekle, sentetik_arka_plan, sentetik_geo
    from moduller.rf import kalinti_karo as kk
    geo = sentetik_geo()
    x, m = sentetik_arka_plan(1.5, 11, geo)
    y = ekle(x, m, geo, "bilinen", 40.0, x.shape[1] // 2, 5)
    dmler = kk._dm_izgarasi(geo, m)
    eski = kk._dedisperse_dongu(y, m, geo, dmler)
    yeni = kk._dedisperse_hepsi(y, m, geo, dmler)
    assert np.allclose(eski, yeni, rtol=1e-12, atol=1e-12)
    s_v, w_v = kk._kutu_snr_satirlar(yeni)
    for j in range(0, len(dmler), 37):
        s, w = kk._kutu_snr(yeni[j])
        assert abs(s - s_v[j]) < 1e-9 and w == w_v[j]
