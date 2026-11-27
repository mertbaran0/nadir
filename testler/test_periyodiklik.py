"""43. dal: FFA periyodiklik ayrıştırıcısı ve Z (zaman blok) sıfır dünya ailesi. Bağlı: moduller.rf.periyodiklik,
moduller.rf.sifir_aileleri."""
import numpy as np


def _kayma(M, i, k):
    """FFA yinelemesinin satır i, deneme k için kayması (bağımsız tamsayı tanımı)."""
    if M == 1:
        return 0
    h = k // 2
    if i < M // 2:
        return _kayma(M // 2, i, h)
    return (k - h) + _kayma(M // 2, i - M // 2, h)


def test_ffa_kaba_kuvvet_ile_ayni():
    from moduller.rf.periyodiklik import ffa
    rng = np.random.default_rng(1)
    p, M = 11, 16
    X = rng.normal(size=(M, p))
    F = ffa(X)
    assert F.shape == (M, p)
    for k in range(M):
        b = np.zeros(p)
        for i in range(M):
            b += X[i, (np.arange(p) + _kayma(M, i, k)) % p]
        assert np.allclose(F[k], b, atol=1e-12)
    for k in range(M):          # toplam kayma ≈ i·k/(M−1)
        assert abs(_kayma(M, M - 1, k) - k) == 0


def test_profil_snr_gurultude_birim():
    from moduller.rf.periyodiklik import profil_snr
    rng = np.random.default_rng(2)
    m, p = 50, 80
    prof = rng.normal(size=(4000, p)) * np.sqrt(m)          # m satır toplamı
    s = profil_snr(prof, m, (4,))[0]
    # en büyük kutu S/N'si değil, tek pencereli S/N'nin dağılımını sına: sabit pencere
    from moduller.rf.periyodiklik import _kutu_toplam
    t = _kutu_toplam(prof, 4)[:, 0]
    z = (t - 4 * prof.mean(1)) / np.sqrt(m * 4 * (1 - 4 / p))
    assert abs(z.mean()) < 0.06 and abs(z.std() - 1) < 0.05
    assert s.shape == (4000,) and np.all(s >= z - 1e-12)


def _dizi(n, P_ornek, gen, genlik, faz=0.0):
    t = np.arange(n)
    ph = ((t - faz) / P_ornek) % 1.0
    return genlik * (ph < gen / P_ornek)


def test_ffa_ara_diziyi_bulur():
    from moduller.rf.periyodiklik import ffa_ara
    rng = np.random.default_rng(3)
    ts, n = 2e-3, 32000
    P = 1.37
    x = rng.normal(size=n) + _dizi(n, P / ts, 10, 1.2)
    r = ffa_ara(x, ts, 0.2, 12.8)
    en = max(r, key=lambda o: o["snr"])
    assert abs(en["periyot_s"] / P - 1) < 0.01 and en["snr"] > 15


def test_bir_darbe_cikar():
    from moduller.rf.periyodiklik import bir_darbe_orani
    rng = np.random.default_rng(4)
    ts, n = 2e-3, 32000
    x = rng.normal(size=n)
    y = x.copy()
    y[15000:15010] += 25.0                    # tek parlak darbe
    assert bir_darbe_orani(y, 1.0 / ts * 0.9, ts) < 0.5
    z = x + _dizi(n, 0.9 / ts, 10, 1.5)
    assert bir_darbe_orani(z, 0.9 / ts, ts) >= 0.5


def test_zaman_blok_korunum_ve_periyodikligi_bozar():
    from moduller.rf.sifir_aileleri import zaman_blok
    from moduller.rf.periyodiklik import katla_snr
    rng = np.random.default_rng(5)
    ts, n = 2e-3, 32000
    P = 0.9 / ts
    x = rng.normal(size=n) + _dizi(n, P, 10, 1.5)
    y = zaman_blok(x, 0.5 * P, P, np.random.default_rng(6))
    assert y.shape == x.shape and np.allclose(np.sort(y), np.sort(x))
    y2 = zaman_blok(x, 0.5 * P, P, np.random.default_rng(6))
    assert np.array_equal(y, y2)
    assert katla_snr(x, P) > 15 and katla_snr(y, P) < 0.5 * katla_snr(x, P)


def test_ayristirma_korunumu():
    from moduller.rf.periyodiklik import ayristir
    rng = np.random.default_rng(7)
    ts, n = 2e-3, 32000
    x = rng.normal(size=n) + 0.3 * np.sin(np.arange(n) / 9000) + _dizi(n, 2.1 / ts, 12, 1.0)
    a = ayristir(x, ts, 2.1)
    assert set(a) >= {"taban", "periyodik", "kalan"}
    assert np.max(np.abs(x - (a["taban"] + a["periyodik"] + a["kalan"]))) <= 1e-9
    assert np.abs(a["periyodik"]).max() > 0.3


def test_z_kalibrasyonu_sifirda_ve_dizide():
    from gercek.periyodiklik import sentetik_seri, muayene
    ts = 2e-3
    x = sentetik_seri(64.0, 11, ts)
    k = muayene(x, ts, 0.2, 12.8, n_z=8, tohum=1)
    assert 0 < k["genel_p"] <= 1 and len(k["oktavlar"]) == 6
    n = x.size
    y = x + _dizi(n, 3.3 / ts, 15, 2.0)
    k2 = muayene(y, ts, 0.2, 12.8, n_z=20, tohum=1)          # en küçük p 1/21 < 0.05
    assert k2["genel_p"] <= 1 / 21 + 1e-12 and k2["karar"] == "periyodik"
    assert any(abs(k2["periyot_s"] * h / 3.3 - 1) < 0.01 for h in (1, 2, 0.5, 3, 1 / 3))


def test_muayene_iki_boyutlu_dm_satiri():
    from gercek.periyodiklik import muayene
    rng = np.random.default_rng(12)
    ts, n = 2e-3, 16000
    X = rng.normal(size=(3, n))
    X[1] += _dizi(n, 0.5 / ts, 6, 3.0)
    k = muayene(X, ts, 0.2, 0.8, n_z=20, tohum=2)
    assert k["dm_i"] == 1 and k["karar"] == "periyodik" and k["korunum"] <= 1e-9


def test_43b_dm0_periyodik_parazit_ayrilir():
    """DM = 0 satırında en güçlü periyodiklik parazit sayılır (silinmez); dağılmış (DM > 0'da en güçlü) dizi seçilir."""
    from gercek.periyodiklik import muayene
    rng = np.random.default_rng(21)
    ts, n = 2e-3, 16000
    X = rng.normal(size=(3, n))
    X[0] += _dizi(n, 0.30 / ts, 6, 4.0)          # şebeke benzeri: DM 0'da en güçlü
    X[1] += _dizi(n, 0.30 / ts, 6, 2.0)          # aynı parazit, dedispersiyonla zayıflamış
    X[2] += _dizi(n, 0.47 / ts, 6, 3.0)          # gökyüzü dizisi: DM 2'de en güçlü
    k = muayene(X, ts, 0.2, 0.8, n_z=20, tohum=4)
    assert k["karar"] == "periyodik" and abs(k["periyot_s"] / 0.47 - 1) < 0.01 and k["dm_i"] == 2
    paraz = [a["periyot_s"] for o in k["oktavlar"] for a in o["parazitler"]]
    assert any(abs(P / 0.30 - 1) < 0.01 for P in paraz)


def test_43b_z_hazirlanmis_seride_kirmizi_gurultuyu_korur():
    """Hazırlanmış oktav serisinde Z, tek darbe S/N dağılımını korur (sıçrama yok)."""
    from gercek.periyodiklik import sentetik_seri
    from moduller.rf.periyodiklik import en_parlak_olay, normalle, oktav_hazirla, oktavlar
    from moduller.rf.sifir_aileleri import zaman_blok
    ts = 2e-3
    o = oktavlar(ts, 0.2, 12.8)[3]
    v, zz = [], []
    for t in range(6):
        Y = oktav_hazirla(normalle(sentetik_seri(64.0, 100 + t, ts)), ts, o)
        v.append(en_parlak_olay(Y)[2])
        zz.append(en_parlak_olay(zaman_blok(Y, 0.5 * o["p0"], o["p0"], np.random.default_rng(t)))[2])
    assert abs(np.median(zz) / np.median(v) - 1) < 0.25
