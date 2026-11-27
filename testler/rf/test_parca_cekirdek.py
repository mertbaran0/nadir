"""B1 (tek hat) testleri: gerçek veri zinciri (SVD prizma + çok adaylı arama) çekirdek döngüsünün ayrıştırıcıları olarak.
Aynı parçada çekirdek yolu, NADİR'in eski yoluyla (svd_prizma + aday_ara) AYNI adayları bulmalı; her aday ve zemin bir
bileşen olarak kovaya girmeli; korunum (ham = bileşenler + kalıntı) tutmalı; adaysız parçada yalnız zemin kalmalı.
Bağlı: moduller.rf.parca_cekirdek, cekirdek.dongu.
"""
import numpy as np
import pytest

from moduller.rf.modul import RFGeometri


@pytest.fixture
def parca():
    return sentetik_parca()


def sentetik_parca(zemin: float = 3.0):
    from sentetik.fizik import dm_gecikme_s
    rng = np.random.default_rng(7)
    C, n = 96, 6000
    geo = RFGeometri(7.68e-4, tuple(1732.0 - 4.0 * np.arange(C)))
    z = rng.normal(size=(C, n))
    z += zemin * np.outer(rng.normal(size=C), np.sin(np.arange(n) / 200))     # ortak zemin
    f = np.asarray(geo.f)
    for t0, dm, a in ((1500, 520.0, 1.6), (4200, 600.0, 1.2)):                    # iki dispers darbe
        kay = np.rint(dm_gecikme_s(dm, f, f[0]) / geo.tsamp_s).astype(int)
        for c in range(C):
            z[c, t0 + kay[c]:t0 + kay[c] + 4] += a
    m = np.ones(C, bool)
    m[[10, 50]] = False
    z[~m] = 0.0
    return z, m, geo


def _eski(z, m, geo, esik):
    from gercek.tarama import dm_listesi
    from moduller.rf.arama import aday_ara
    from moduller.rf.zemin import ayir
    temiz, _ = ayir("svd_prizma", z, geo)
    temiz = np.where(m[:, None], temiz, 0.0)
    return sorted((b.t0_ornek, b.dm, b.w_ornek, round(b.snr, 6))
                  for b in aday_ara(temiz, geo, dm_listesi(geo, m, (450.0, 650.0)), esik=esik, kanal_maske=m))


def test_cekirdek_yolu_eski_yolla_ayni_adaylar(parca):
    from moduller.rf.parca_cekirdek import parca_cekirdek
    z, m, geo = parca
    s = parca_cekirdek(z, m, geo, esik=6.0)
    eski = _eski(z, m, geo, 6.0)
    assert len(eski) >= 2
    yeni = sorted((a["t0_ornek"], a["dm"], a["w_ornek"], round(a["snr"], 6)) for a in s["adaylar"])
    assert yeni == eski
    assert s["korunum"]["gecti"] and s["korunum"]["en_buyuk_hata"] < 1e-9
    kovalar = [a["kova"] for a in s["adaylar"]]
    assert all(k is not None for k in kovalar) and all("BILINMIYOR" in a["dagilim"] for a in s["adaylar"])
    assert s["zemin_kip"] >= 1


def test_adaysiz_parcada_yalniz_zemin(parca):
    from moduller.rf.parca_cekirdek import parca_cekirdek
    z, m, geo = parca
    rng = np.random.default_rng(1)
    g = rng.normal(size=z.shape) + 3 * np.outer(rng.normal(size=z.shape[0]), np.sin(np.arange(z.shape[1]) / 200))
    g[~m] = 0
    s = parca_cekirdek(g, m, geo, esik=8.0)
    assert s["adaylar"] == [] and s["zemin_kip"] >= 1 and s["korunum"]["gecti"]
    assert s["durma"] == "residual_is_noise"
