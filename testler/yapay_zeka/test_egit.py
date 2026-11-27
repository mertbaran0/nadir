"""Eğitim testleri: oyuncak kümede seçim yalnız doğrulamayla, sıcaklık ve açık küme eşikleri kurulur, makro-F1 doğru."""
import numpy as np
import pytest

from yapay_zeka.egit import bolumle, egit, karisiklik, makro_f1


def _veri(n=600, tohum=0):
    rng = np.random.default_rng(tohum)
    M = np.array([[0, 0, 0], [5, 0, 0], [0, 5, 0]], float)
    y = rng.integers(0, 3, n)
    X = M[y] + rng.normal(0, 1, (n, 3))
    kume = np.array(["egitim", "egitim", "egitim", "dogrulama", "sinav"])[np.arange(n) % 5]
    Xa = rng.normal(0, 1, (50, 3)) + np.array([30, 30, 30])
    return {"X": np.vstack([X, Xa]), "kume": np.concatenate([kume, ["acik"] * 50]),
            "sinif": np.concatenate([np.array(["a", "b", "c"])[y], ["z"] * 50])}


def test_makro_f1_ve_karisiklik():
    y = np.array([0, 0, 1, 1])
    assert makro_f1(y, y, 2) == 1.0
    assert makro_f1(y, np.array([0, 0, 0, 1]), 2) == pytest.approx((0.8 + 2 / 3) / 2)
    assert karisiklik(y, np.array([0, 1, 1, 1]), 2).tolist() == [[1, 1], [0, 2]]


def test_egit_oyuncakta_iyi_ve_acik_kumeyi_tanir():
    v = _veri()
    paket, adaylar = egit(v, ["a", "b", "c"], adim=500)
    b = bolumle(v, ["a", "b", "c"])
    Zs = paket["olcek"].donustur(b["sinav"][0])
    assert makro_f1(b["sinav"][1], paket["model"].logit(Zs).argmax(1), 3) > 0.9
    assert paket["sicaklik"] > 0 and set(adaylar) == {"lojistik", "mlp"}
    assert paket["acik_kume"].bilinmiyor(paket["olcek"].donustur(b["acik"][0])).min() == 1.0


def test_ablation_sutun_secimi():
    paket, _ = egit(_veri(), ["a", "b", "c"], sutun=[0], adim=200)
    assert paket["olcek"].ort.shape == (1,) and paket["bilgi"]["ozellik_sutunlari"] == [0]
