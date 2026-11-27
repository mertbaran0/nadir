"""40. dal testleri: genel aday resmi (64 kanalda 18. dal tanımıyla BİREBİR; 800 kanalda 64 satıra gruplama), parça
adaylarının donmuş yolla aynı olması, eklenen darbenin aramayla bulunup resminin ortalanması. Bağlı: gercek.lovell_ag.
"""
import os

import numpy as np
import pytest

from moduller.rf.modul import RFGeometri

LOVELL_VAR = pytest.mark.skipif(
    not os.path.exists(os.path.join(os.path.dirname(__file__), "..", "data", "lovell", "acik", "eslesme.json")),
    reason="Lovell eşleşme dosyası yok (data/ git dışında)")


def _darbe(C, n, geo, t0, dm, a, rng):
    from sentetik.fizik import dm_gecikme_s
    z = rng.normal(size=(C, n))
    f = np.asarray(geo.f)
    kay = np.rint(dm_gecikme_s(dm, f, f[0]) / geo.tsamp_s).astype(int)
    for c in range(C):
        z[c, t0 + kay[c]:t0 + kay[c] + 4] += a
    return z


def test_64_kanalda_eski_tanimla_birebir():
    from gercek.goruntu import goruntu
    from gercek.lovell_ag import goruntu_genel
    geo = RFGeometri(6.5536e-4, tuple(1774.53125 - 12.5 * np.arange(64)))
    rng = np.random.default_rng(0)
    z = _darbe(64, 6000, geo, 2000, 565.0, 1.0, rng)
    m = np.ones(64, bool)
    m[60:] = False
    z[~m] = 0
    assert np.array_equal(goruntu_genel(z, m, geo, 565.0, 2002, 4), goruntu(z, m, geo, 565.0, 2002, 4))


def test_800_kanal_64_satira_ve_darbe_ortada():
    from gercek.lovell_ag import goruntu_genel
    geo = RFGeometri(7.68e-4, tuple(1732.0 - 0.5 * np.arange(800)))
    rng = np.random.default_rng(1)
    z = _darbe(800, 6000, geo, 2000, 565.0, 0.6, rng)
    m = np.ones(800, bool)
    m[700:] = False
    z[~m] = 0
    r = goruntu_genel(z, m, geo, 565.0, 2002, 4)
    assert r.shape == (2, 64, 64) and np.all(np.isfinite(r))
    ft = r[0][:56]                                   # aktif gruplar
    assert ft[:, 31:34].max(1).mean() > 2.0 > np.abs(ft[:, :20]).mean() + 1.0
    assert np.all(r[0][58:] == 0)                    # tamamen ölü gruplar sıfır


def test_parca_adaylari_donmus_yolla_ayni():
    from gercek.lovell_ag import parca_adaylari
    from gercek.tarama import dm_listesi
    from moduller.rf.arama import aday_ara
    from moduller.rf.zemin import ayir
    geo = RFGeometri(7.68e-4, tuple(1732.0 - 4.0 * np.arange(96)))
    rng = np.random.default_rng(2)
    z = _darbe(96, 6000, geo, 1500, 520.0, 1.6, rng)
    m = np.ones(96, bool)
    t, _ = ayir("svd_prizma", z, geo)
    eski = sorted((a.t0_ornek, a.dm, a.w_ornek) for a in aday_ara(np.where(m[:, None], t, 0), geo, dm_listesi(geo, m, (450.0, 650.0)),
                                                                 esik=6.0, kanal_maske=m))
    yeni = parca_adaylari(z, m, geo, 6.0)
    assert sorted((a.t0_ornek, a.dm, a.w_ornek) for a, _ in yeni) == eski and len(eski) >= 1
    assert all(r.shape == (2, 64, 64) for _, r in yeni)


def test_eklenen_darbe_bulunur():
    from gercek.lovell_ag import ekle_ve_bul
    geo = RFGeometri(7.68e-4, tuple(1732.0 - 4.0 * np.arange(96)))
    rng = np.random.default_rng(3)
    z = rng.normal(size=(96, 10000))
    m = np.ones(96, bool)
    r = ekle_ve_bul(z, m, geo, merkez=5000, dm=560.0, snr=25.0, tohum=1)
    assert r is not None and r.shape == (2, 64, 64)
    assert r[1][:, 30:34].max() > 5.0                  # DM–zaman resminde darbe ortada


def test_analiz_sentetik():
    """Eşik dünyalarında saatte 1; denetim dünyaları uyumlu; liste darbeleri yüksek puanla bulunur."""
    from gercek.lovell_ag_analiz import degerlendir
    rng = np.random.default_rng(5)
    satir = []
    for f in range(4):
        ad = f"f{f}"
        for d in list(range(9, 17)) + [21, 22, 23, 24]:
            for _ in range(3):
                satir.append({"dosya": ad, "dunya": d, "rol": "esik" if d < 20 else "denetim", "kaynak": "aday",
                              "t_s": float(rng.uniform(5, 55)), "dm": 500.0, "snr": 7.0, "grup": "sinama", "p": float(rng.uniform(0, 0.5))})
        satir.append({"dosya": ad, "dunya": -1, "rol": "ileri", "kaynak": "aday", "t_s": 20.0, "dm": 565.0, "snr": 7.0,
                      "grup": "sinama", "p": 0.99})
    liste = [{"dosya": f"f{f}", "t_s": 20.0} for f in range(4)]
    k = degerlendir(satir, liste, {f"f{f}": 60.0 for f in range(4)}, snr_esigi=8.58, anahtar="p")
    assert k["K1"]["bulunan"] == 4 and k["K1"]["n"] == 4
    assert k["K2"]["p"] >= 0.01 and k["onuc"]["bulunan"] == 0


@LOVELL_VAR
def test_liste_on_kayittaki_24_darbe():
    """Ön kayıt: sınama grubunda 24 liste darbesi; kenar penceresi filtresi uygulanmaz (tarama tüm dosyayı kapsar)."""
    from gercek.lovell_ag_analiz import liste_grubu
    from gercek.lovell_deney import bolustur, dosyalar
    on, sin = bolustur(dosyalar())
    assert len(liste_grubu(sin)) == 24


def test_41_dal_s2_ve_R_isleri():
    from gercek import lovell_ag as LA
    assert [d for d, r in LA.ROL.items() if r == "s2"] == list(range(25, 33)) and LA.ROL["R"] == "R"
    if not os.path.isdir(os.path.join(LA.KOK, "data", "lovell", "acik")):
        pytest.skip("Lovell verisi yok")
    isler = LA.isler()
    assert sum(1 for a in isler if a[0] == "tara" and a[3] == "R") == 31
    assert sum(1 for a in isler if a[0] == "tara" and a[3] in range(25, 33)) == 31 * 8
    assert sum(1 for a in isler if a[0] == "ekle") == 31 * 4          # eklemeler yalnız eğitim dünyalarında


def test_R_zamani_ileriye_cevrilir():
    """R ailesinde aday zamanı ters çevrilmiş parçanın içinden yazılır; maske için ileri zamana çevrilmeli
    (41. dal genel denetimi). Parça: kendi = 100, örtüşme = 20, toplam 350 örnek, tsamp = 0.01 s."""
    from gercek.lovell_ag import R_zamani_ileriye
    ts, kendi, ovl, n_top = 0.01, 100, 20, 350
    # 2. parça (bas = 100, n = 120): ters parçada mrk = 30 → ileri bas + (120 − 30) = 190
    assert abs(R_zamani_ileriye((100 + 30) * ts, 0.0, ts, kendi, ovl, n_top) - 190 * ts) < 1e-9
    # son parça (bas = 300, n = 50): ters mrk = 10 → ileri 300 + 40 = 340
    assert abs(R_zamani_ileriye((300 + 10) * ts, 0.0, ts, kendi, ovl, n_top) - 340 * ts) < 1e-9
    # genişlik hesaba katılır: t0 = 98, w = 4 → mrk = 100 (kendi sınırında); parça yine 0. parça (bas 0, n 120)
    assert abs(R_zamani_ileriye(100 * ts, 4 * ts, ts, kendi, ovl, n_top) - 20 * ts) < 1e-9
