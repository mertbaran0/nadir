"""Yanlış alarm kalibrasyonu: Gumbel uydurma bilinen parametreleri geri bulur; eşik formülü doğru; küçük ölçekte ölçüm çalışır.
Bağlı: kalibrasyon.yanlis_alarm.
"""
import numpy as np
import pytest

from kalibrasyon.yanlis_alarm import esik, gumbel_uydur, max_snr_olc


def test_gumbel_fit_recovers_parameters():
    s = np.random.default_rng(0).gumbel(6.0, 0.4, size=20000)
    mu, beta = gumbel_uydur(s)
    assert mu == pytest.approx(6.0, rel=0.05) and beta == pytest.approx(0.4, rel=0.05)


def test_threshold_formula():
    # P(max > esik) = p  →  Gumbel CDF(esik) = 1 − p
    mu, beta, p = 6.0, 0.4, 0.01
    e = esik(mu, beta, p)
    assert np.exp(-np.exp(-(e - mu) / beta)) == pytest.approx(1 - p)


def test_measure_small():
    r = max_snr_olc(sure_s=2.0, adet=3, n_kanal=16, isci=1)
    assert len(r) == 3 and all(3.0 < v < 8.0 for v in r)
