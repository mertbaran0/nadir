"""30. dal testleri: alana bağımsız normal model ("doğal katil hücre"; beyin fırtınası 10) — PCA yeniden inşa, korunum
(x = x̂ + kalıntı), yenilik puanı (yeniden inşa hatası + gizil uzaklık), sıfır dünya kalibrasyonu (p, FAR), kalıntı haritası,
kaydet/yükle; ve bilinmeyen tür eklemeleri (trombon, dizi, ters süpürme, kayan ton). Bağlı: cekirdek.bilinmeyen,
gercek.bilinmeyen_tur.
"""
import numpy as np
import pytest

from cekirdek import bilinmeyen as B


def _normal(n=600, d=40, r=5, tohum=0):
    rng = np.random.default_rng(tohum)
    U = rng.normal(size=(r, d))
    return rng.normal(size=(n, r)) @ U * 3 + 0.1 * rng.normal(size=(n, d)), U


def test_pca_normal_altuzayi_yeniden_insa_eder_ve_korunum():
    X, U = _normal()
    m = B.PCANormal(aciklanan=0.95).uydur(X[:400])
    assert 1 <= m.k <= 10
    Xh = m.yeniden_insa(X[400:])
    assert np.allclose(Xh + (X[400:] - Xh), X[400:])                                     # korunum
    assert np.mean(m.hata(X[400:])) < 0.1 * np.mean(np.sum((X[400:] - X[400:].mean(0)) ** 2, 1) / X.shape[1])
    rng = np.random.default_rng(9)
    disari = rng.normal(size=(50, 40)) * 3                                                # alt uzayın dışı
    assert np.median(m.hata(disari)) > 10 * np.median(m.hata(X[400:]))


def test_gizil_uzaklik_coldeki_ornegi_ayirir():
    X, U = _normal()
    m = B.PCANormal(aciklanan=0.95).uydur(X[:400])
    icerde = m.gizil_uzaklik(X[400:])
    col = m.gizil_uzaklik(X[400:420] + 200 * U[0] / np.linalg.norm(U[0]))                 # alt uzayda ama çok uzak
    assert np.median(col) > 3 * np.median(icerde)


def test_kalibrasyon_p_degeri_ve_far():
    X, _ = _normal(n=3000)
    m = B.PCANormal(aciklanan=0.95).uydur(X[:1000])
    k = B.Kalibrasyon().uydur(m, X[1000:2000], saat=2.0)
    p = k.p(m, X[2000:])
    assert 0 < p.min() and p.max() <= 1
    assert abs(np.mean(p <= 0.1) - 0.1) < 0.04                                            # normalde p ~ düzgün
    rng = np.random.default_rng(1)
    assert np.all(k.p(m, rng.normal(size=(20, 40)) * 5) <= 0.01)
    far = k.far_saatte(m, X[2000:2010])
    assert far.shape == (10,) and np.all(far >= 0)


def test_kalinti_haritasi_ve_kaydet_yukle(tmp_path):
    X, _ = _normal(d=2 * 4 * 5)
    m = B.PCANormal(aciklanan=0.9).uydur(X[:400])
    h = m.harita(X[401], sekil=(2, 4, 5))
    assert h.shape == (2, 4, 5) and np.all(h >= 0)
    yol = str(tmp_path / "m.json")
    B.kaydet(yol, m)
    m2 = B.yukle(yol)
    assert np.allclose(m2.yeniden_insa(X[:5]), m.yeniden_insa(X[:5]))


# ---------------------------------------------------------------- bilinmeyen türler


@pytest.fixture
def geo():
    from moduller.rf.modul import RFGeometri
    return RFGeometri(6.5536e-4, 1774.53125 - 12.5 * np.arange(64))


@pytest.mark.parametrize("tur", ["trombon", "dizi", "ters", "ton"])
def test_bilinmeyen_tur_desenleri(geo, tur):
    from gercek import bilinmeyen_tur as BT
    maske = np.ones(64, bool)
    maske[53:] = False
    P = BT.desen(tur, (64, 4000), geo, maske, merkez=1500, snr=12.0, dm=565.0, tohum=3)
    assert P.shape == (64, 4000) and np.all(np.isfinite(P))
    assert np.sqrt(np.sum(P ** 2)) == pytest.approx(12.0, rel=1e-6)                     # eşleşik süzgeç S/N'si
    assert np.all(P[~maske] == 0)


def test_ters_supurme_yonu_ve_trombon_kaymasi(geo):
    from gercek import bilinmeyen_tur as BT
    maske = np.ones(64, bool)
    t = lambda P, c: int(np.argmax(P[c]))
    P = BT.desen("ters", (64, 4000), geo, maske, merkez=500, snr=10, dm=565.0, tohum=0)
    assert t(P, 0) > t(P, 50)                                                              # yüksek frekans GEÇ gelir
    Q = BT.desen("trombon", (64, 4000), geo, maske, merkez=1500, snr=10, dm=565.0, tohum=0)
    enerji = Q.sum(axis=1)
    assert np.argmax(enerji) < 50                                                           # alt darbeler bant içinde


def test_p_esigi_saatte_bir():
    from gercek.bilinmeyen_deney import p_esigi
    p = np.array([0.001, 0.002, 0.01, 0.2, 0.5, 0.9])
    e = p_esigi(p, saat=2.0)                 # izin 2 → en çok 2 örnek eşiğin altında
    assert np.sum(p <= e) == 2 and e < 0.01
    assert p_esigi(p, saat=10.0) == 1.0


# ---------------------------------------------------------------- Revizyon 1: yerel kalıntı puanı


def test_yerel_puan_kucuk_bolgedeki_tuhafligi_yakalar():
    rng = np.random.default_rng(4)
    sekil = (2, 32, 32)
    Xa = rng.normal(size=(1500, 2 * 32 * 32))
    m = B.PCANormal(aciklanan=0.5, en_cok_k=50).uydur(Xa)
    m.yerel_ayarla(Xa[:500], sekil=sekil, pencere=4)
    Xn = rng.normal(size=(300, 2 * 32 * 32))
    yama = Xn[:100].copy().reshape(100, *sekil)
    yama[:, 0, 10:14, 20:24] += 2.5                      # 16 piksellik küçük, güçlü bölge
    yama = yama.reshape(100, -1)
    # küresel ortalama hata neredeyse değişmez, yerel puan belirgin büyür
    assert np.median(m.hata(yama)) < 1.05 * np.median(m.hata(Xn[100:]))
    assert np.median(m.yerel_puan(yama)) > 1.8 * np.median(m.yerel_puan(Xn[100:]))
    k = B.Kalibrasyon().uydur(m, Xn[100:], saat=1.0)
    assert np.mean(k.p(m, yama) <= 0.02) > 0.8


def test_yerel_ayar_kaydet_yukle(tmp_path):
    rng = np.random.default_rng(5)
    X = rng.normal(size=(300, 2 * 8 * 8))
    m = B.PCANormal(aciklanan=0.5).uydur(X)
    m.yerel_ayarla(X[:100], sekil=(2, 8, 8), pencere=2)
    yol = str(tmp_path / "m.json")
    B.kaydet(yol, m)
    m2 = B.yukle(yol)
    assert np.allclose(m2.yerel_puan(X[:5]), m.yerel_puan(X[:5]))
