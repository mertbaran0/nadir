"""cekirdek.ogrenme testleri: oyuncak verilerde sınıflandırıcılar, sıcaklık, ECE, açık küme, kaydet/yükle."""
import numpy as np
import pytest

from cekirdek.ogrenme import (MLP, LojistikRegresyon, MahalanobisAcikKume, Standartlastirici, ece, model_kaydet,
                              model_yukle, sicaklik_bul, softmax)


def _uc_kume(n=300, tohum=0):
    rng = np.random.default_rng(tohum)
    merkez = np.array([[0, 0], [5, 0], [0, 5]], dtype=float)
    y = rng.integers(0, 3, n)
    X = merkez[y] + rng.normal(0, 0.7, (n, 2))
    return X, y


def test_standartlastirici_sifir_ortalama_birim_sapma():
    X = np.random.default_rng(1).normal(3, 5, (500, 4))
    s = Standartlastirici().uydur(X)
    Z = s.donustur(X)
    assert np.allclose(Z.mean(0), 0, atol=1e-10) and np.allclose(Z.std(0), 1, atol=1e-10)


def test_standartlastirici_sabit_sutun_bolme_hatasi_vermez():
    X = np.ones((10, 2))
    assert np.all(np.isfinite(Standartlastirici().uydur(X).donustur(X)))


def test_lojistik_ayrilabilir_kumede_dogru():
    X, y = _uc_kume()
    m = LojistikRegresyon(3).egit(X, y)
    assert (m.olasilik(X).argmax(1) == y).mean() > 0.95
    assert np.allclose(m.olasilik(X).sum(1), 1)


def test_mlp_xor_cozer():
    rng = np.random.default_rng(2)
    X = rng.uniform(-1, 1, (400, 2))
    y = ((X[:, 0] > 0) ^ (X[:, 1] > 0)).astype(int)
    assert (LojistikRegresyon(2).egit(X, y).olasilik(X).argmax(1) == y).mean() < 0.7  # doğrusal çözemez
    m = MLP(2, gizli=16, tohum=0).egit(X, y, adim=3000)
    assert (m.olasilik(X).argmax(1) == y).mean() > 0.9


def test_sicaklik_asiri_guvenli_modeli_yumusatir():
    rng = np.random.default_rng(3)
    n = 2000
    y = rng.integers(0, 2, n)
    dogru_logit = np.where(y == 1, 1.0, -1.0) + rng.normal(0, 1.5, n)  # gürültülü ayrım
    logit = np.stack([-dogru_logit, dogru_logit], 1) * 4.0  # 4 kat aşırı güvenli
    T = sicaklik_bul(logit, y)
    assert T > 2.0
    assert ece(softmax(logit / T), y) < ece(softmax(logit), y)


def test_ece_mukemmel_kalibrede_kucuk():
    rng = np.random.default_rng(4)
    p1 = rng.uniform(0, 1, 20000)
    y = (rng.uniform(0, 1, 20000) < p1).astype(int)
    P = np.stack([1 - p1, p1], 1)
    assert ece(P, y) < 0.02


def test_ece_her_zaman_yanilan_tam_guvende_bir():
    P = np.tile([1.0, 0.0], (100, 1))
    y = np.ones(100, int)
    assert ece(P, y) == pytest.approx(1.0)


def test_mahalanobis_uzak_bir_merkez_sifir():
    X, y = _uc_kume(n=900)
    a = MahalanobisAcikKume().uydur(X, y, X, y)
    U = a.bilinmiyor(np.array([[0.0, 0.0], [50.0, -50.0]]))
    assert U[0] == 0.0 and U[1] == 1.0
    assert 0.0 <= a.bilinmiyor(X).mean() < 0.05


def test_kaydet_yukle_ayni_olasilik(tmp_path):
    X, y = _uc_kume()
    s = Standartlastirici().uydur(X)
    m = MLP(3, gizli=8, tohum=1).egit(s.donustur(X), y, adim=300)
    a = MahalanobisAcikKume().uydur(s.donustur(X), y, s.donustur(X), y)
    yol = tmp_path / "m.json"
    model_kaydet(str(yol), {"siniflar": ["a", "b", "c"], "olcek": s, "model": m, "sicaklik": 1.7, "acik_kume": a})
    d = model_yukle(str(yol))
    Z = d["olcek"].donustur(X)
    assert np.allclose(d["model"].logit(Z), m.logit(s.donustur(X)))
    assert np.allclose(d["acik_kume"].bilinmiyor(Z), a.bilinmiyor(s.donustur(X)))
    assert d["sicaklik"] == 1.7 and d["siniflar"] == ["a", "b", "c"]
