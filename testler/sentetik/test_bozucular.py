"""Bozucu katman testleri: kırmızı gürültü (eğim, std, ortak kısım), çarpımsal kazanç, kırpılma maskesi.
Bağlı: sentetik.katmanlar.kirmizi, sentetik.katmanlar.kazanc, sentetik.katmanlar.kirpma, sentetik.olcum.
"""
import numpy as np
import pytest

from sentetik.ayar import KazancAyari, KirmiziAyari, KirpmaAyari, Olcek, VektorAyari
from sentetik.katmanlar.kazanc import kazanc
from sentetik.katmanlar.kirmizi import kirmizi
from sentetik.katmanlar.kirpma import kirp
from sentetik.olcum import tayf_egimi

O = Olcek("t", 32, 1.024e-3, 60.0)


def z():
    return np.zeros((1, O.n_kanal, O.n_ornek))


def test_red_noise_slope():
    d, _ = kirmizi(z(), VektorAyari(O, 2, kirmizi=KirmiziAyari(2.0, 1.0, 0.0)))
    egimler = [tayf_egimi(d[0, c], O.tsamp_s, 0.05, 5.0) for c in range(O.n_kanal)]
    assert -np.mean(egimler) == pytest.approx(2.0, abs=0.2)


def test_red_noise_std_and_common():
    d, g = kirmizi(z(), VektorAyari(O, 2, kirmizi=KirmiziAyari(1.5, 0.7, 0.5)))
    assert np.std(d[0], axis=1) == pytest.approx(np.full(O.n_kanal, 0.7), rel=1e-9)
    d1, _ = kirmizi(z(), VektorAyari(O, 2, kirmizi=KirmiziAyari(1.5, 0.7, 1.0)))
    assert np.allclose(d1[0], d1[0, :1])
    assert g["alfa"] == 1.5


def test_gain_multiplicative():
    a = VektorAyari(O, 4, kazanc=KazancAyari())
    bir = np.ones((1, O.n_kanal, O.n_ornek))
    d1, g = kazanc(bir, a)
    gain = d1 + 1.0
    assert gain.min() > 0.5 and gain.max() < 1.5 and g["nonlinear"] is True
    d2, _ = kazanc(3.0 * bir, a)
    assert np.allclose(d2, 3.0 * d1)
    d0, _ = kazanc(z(), a)
    assert not d0.any()


def test_clip_mask_matches():
    x = np.random.default_rng(0).normal(size=(1, O.n_kanal, 1000)) * 3
    a = VektorAyari(Olcek("t", 32, 1.024e-3, 1.024), 1, kirpma=KirpmaAyari(-2.0, 2.0))
    d, g = kirp(x, a)
    m = g["maske_kirpma"]  # şekil (n_huzme, n_kanal, n_ornek): kırpılma hüzme başına farklıdır
    assert np.array_equal(m, (x > 2) | (x < -2))
    y = x + d
    assert y.max() <= 2.0 and y.min() >= -2.0 and g["kirpma_orani"] == pytest.approx(m.mean())


def test_clip_none_hit_empty_mask():
    x = np.random.default_rng(0).normal(size=(1, O.n_kanal, 1000))
    d, g = kirp(x, VektorAyari(Olcek("t", 32, 1.024e-3, 1.024), 1, kirpma=KirpmaAyari(-100.0, 100.0)))
    assert not d.any() and not g["maske_kirpma"].any()
