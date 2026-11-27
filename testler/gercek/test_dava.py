"""Dava dosyası birleştirme testleri (14. dal): KDE olabilirlik oranı yönü ve kırpma, eksik kanıt nötr, kNN oranı, birbirinin
kopyası kanıt tek sayılır, karar eşikleri, LOO kesinliği."""
import numpy as np

from gercek.dava import (LOG_KIRP, Kalibrasyon, bagimsiz_sec, karar, kde_log_lr, knn_log_lr, loo, spearman)


def test_kde_lr_yonu_ve_kirpma():
    rng = np.random.default_rng(0)
    g, y = rng.normal(3, 1, 200), rng.normal(0, 1, 200)
    assert kde_log_lr(4.0, g, y) > 0 > kde_log_lr(-1.0, g, y)
    assert abs(kde_log_lr(100.0, g, y)) <= LOG_KIRP + 1e-12
    assert kde_log_lr(float("nan"), g, y) == 0.0


def test_knn_lr():
    rng = np.random.default_rng(1)
    G = rng.normal(size=(30, 16)) + np.r_[np.ones(8), np.zeros(8)] * 3
    Y = rng.normal(size=(30, 16))
    v = np.r_[np.ones(8), np.zeros(8)] * 3
    assert knn_log_lr(v, G, Y) > 0 > knn_log_lr(-v + rng.normal(size=16) * 0.1, G, Y) or knn_log_lr(v, G, Y) > 1.0


def test_spearman_ve_bagimsiz_sec():
    a = np.arange(50.0)
    assert abs(spearman(a, a ** 3) - 1.0) < 1e-12
    rng = np.random.default_rng(2)
    etiket = np.r_[np.ones(50), np.zeros(50)].astype(bool)
    k1 = etiket * 2.0 + rng.normal(size=100)          # güçlü
    k1_kopya = k1 * 2 + 0.01 * rng.normal(size=100)   # aynı tanık
    k2 = etiket * 1.0 + rng.normal(size=100)          # bağımsız, daha zayıf
    sec = bagimsiz_sec({"k1": k1, "k1_kopya": k1_kopya, "k2": k2}, etiket)
    assert len(sec) == 2 and "k2" in sec and ("k1" in sec) != ("k1_kopya" in sec)
    # iki bağımsız ama güçlü kanıt (birleşik kümede etiket yüzünden ilişkili) ikisi de seçilmeli
    k3 = etiket * 2.0 + rng.normal(size=100)
    assert set(bagimsiz_sec({"k1": k1, "k3": k3}, etiket)) == {"k1", "k3"}


def test_karar():
    assert karar(np.log(0.96 / 0.04)) == "gerçek"
    assert karar(np.log(0.04 / 0.96)) == "yanlış"
    assert karar(0.0) == "bilinmiyor"


def test_loo_ayrilabilir_gruplarda_kesin():
    rng = np.random.default_rng(3)
    n = 60
    tablo = {"a": np.r_[rng.normal(4, 1, n), rng.normal(0, 1, n)], "b": np.r_[rng.normal(3, 1, n), rng.normal(0, 1, n)]}
    etiket = np.r_[np.ones(n), np.zeros(n)].astype(bool)
    ses = np.vstack([rng.normal(size=(n, 8)) + 2, rng.normal(size=(n, 8))])
    s = loo(tablo, ses, etiket)
    assert s["kesinlik"] >= 0.95 and s["g_gercek_orani"] >= 0.3
    k = Kalibrasyon(tablo, ses, etiket)
    assert k.puan({"a": 5.0, "b": 4.0}, ses[0])["karar"] == "gerçek"


def test_lojistik_l2_dengeli():
    from gercek.dava import lojistik_egit
    rng = np.random.default_rng(5)
    X = np.vstack([rng.normal(2, 1, (40, 2)), rng.normal(0, 1, (160, 2))])
    y = np.r_[np.ones(40), np.zeros(160)].astype(bool)
    w, b = lojistik_egit(X, y, lam=1.0)
    assert w[0] > 0 and w[1] > 0
    # dengeli ağırlık: iki sınıfın merkezlerinin ortası ≈ karar sınırı (önsel 0.5)
    assert abs(float(np.array([1.0, 1.0]) @ w + b)) < 0.5


def test_v2_zayif_kaniti_eler_ve_olcekler():
    from gercek.dava import KalibrasyonV2
    rng = np.random.default_rng(6)
    n = 60
    e = np.r_[np.ones(n), np.zeros(2 * n)].astype(bool)
    guclu = np.r_[rng.normal(3, 1, n), rng.normal(0, 1, 2 * n)]
    zayif = rng.normal(0, 1, 3 * n)  # bilgisiz
    ses = np.vstack([rng.normal(size=(n, 8)) + 1.5, rng.normal(size=(2 * n, 8))])
    K = KalibrasyonV2({"guclu": guclu, "zayif": zayif}, ses, e)
    assert "zayif" not in K.secilen and "guclu" in K.secilen
    p = K.puan({"guclu": 5.0, "zayif": 0.0}, ses[0])
    assert p["karar"] == "gerçek" and 0.0 < p["sonsal"] < 1.0
    assert K.puan({"guclu": -2.0, "zayif": 0.0}, ses[-1])["karar"] in ("yanlış", "bilinmiyor")


def test_dengeli_kesinlik():
    from gercek.dava import dengeli_kesinlik
    assert dengeli_kesinlik(0.6, 0.02) == 0.6 / 0.62
    assert np.isnan(dengeli_kesinlik(0.0, 0.0))
