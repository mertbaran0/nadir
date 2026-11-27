"""46b: serbest iz (Viterbi), terfi önerisi (kalibre kümeleme), T5 şablonu. Bağlı: moduller.rf.iz, cekirdek.terfi,
moduller.rf.sablonlar."""
import numpy as np


def _bolge(tur, tohum=1, snr=40.0):
    from gercek.kalinti_muayene import ekle, sentetik_arka_plan, sentetik_geo
    geo = sentetik_geo()
    x, m = sentetik_arka_plan(4.5, tohum, geo)
    if tur:
        x = ekle(x, m, geo, tur, snr, x.shape[1] // 3, tohum + 1)
    return x, m, geo


def test_iz_gulumseme_bicimi():
    from moduller.rf.iz import iz, tanimlayici
    x, m, geo = _bolge("gulumseme")
    d, puan = iz(x, m)
    t = tanimlayici(d, geo.tsamp_s)
    assert t[0] > t[3] + 0.2 and t[-1] > t[4] + 0.2                             # U biçimi: kenarlar geç
    assert abs(t.sum()) < 1e-9


def test_oneri_kumeleme():
    from cekirdek.terfi import oneri
    rng = np.random.default_rng(0)
    u = np.array([0.2, 0.0, -0.1, -0.2, -0.2, -0.1, 0.0, 0.2])
    uyeler = [(f"g{i}", u + 0.01 * rng.standard_normal(8), 30.0) for i in range(6)]
    uyeler += [(f"s{i}", 0.3 * rng.standard_normal(8), 30.0) for i in range(6)]       # dağınık
    uyeler += [(f"d{i}", np.zeros(8), 40.0) for i in range(6)]                         # dağılmamış: açıklık < 0.02
    o = oneri(uyeler, s0=25.0, d0=0.05, k=5)
    assert len(o) == 1 and sorted(o[0]["uyeler"]) == [f"g{i}" for i in range(6)]
    assert np.allclose(o[0]["bicim"], u, atol=0.02)
    assert oneri(uyeler, s0=35.0, d0=0.05, k=5) == []                                  # puan eşiği
    assert oneri(uyeler[:4], s0=25.0, d0=0.05, k=5) == []                              # en az 5 gözlem


def test_d0_kalibrasyonu_muhafazakar():
    from cekirdek.terfi import d0_kalibre
    rng = np.random.default_rng(1)
    kal = [(f"n{i}", 0.05 * rng.standard_normal(8), float(rng.normal(25, 2))) for i in range(80)]
    s0, d0, tablo = d0_kalibre(kal, np.arange(0.005, 0.1001, 0.005), boy=30, n_kampanya=50, tohum0=0, hedef=0.05)
    assert s0 == float(np.percentile([u[2] for u in kal], 95))
    assert all(v <= 0.05 for k, v in tablo.items() if k <= d0)


def test_t5_sablonu_korunum_ve_kazanc():
    from moduller.rf.iz import bicim_tam, iz
    from moduller.rf.sablonlar import uydur, yok_edici
    x, m, geo = _bolge("gulumseme", tohum=3)
    bicim = bicim_tam(iz(x, m)[0], geo.tsamp_s).tolist()
    u5 = uydur("T5", x, m, geo, {"bicim": bicim})
    u1 = uydur("T1", x, m, geo, {"isaret": 1})
    assert u5["korunum"] <= 1e-9 and u5["kazanc"] > u1["kazanc"]
    assert yok_edici("T5", {"bicim": bicim}) == "C"
