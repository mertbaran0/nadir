"""Fizik formülü testleri: dispersiyon gecikmesi, kanal içi yayılma, S/N → genlik, hüzme düzeni ve kazancı.
Bağlı: sentetik.fizik.
"""
import numpy as np
import pytest

from sentetik.fizik import (
    dm_gecikme_s,
    huzme_kazanci,
    huzme_konumlari,
    kanal_ici_yayilma_s,
    snr_genlik,
)


def test_dm_delay_known_value():
    d = dm_gecikme_s(100.0, np.array([1350.0]), 1670.0)[0]
    assert d == pytest.approx(4.148808e3 * 100 * (1350.0**-2 - 1670.0**-2), rel=1e-12)
    assert d == pytest.approx(0.0789, abs=1e-4)
    assert dm_gecikme_s(0.0, np.array([1350.0]), 1670.0)[0] == 0.0
    assert dm_gecikme_s(100.0, np.array([1670.0]), 1670.0)[0] == 0.0


def test_smearing_known_value():
    s = kanal_ici_yayilma_s(3000.0, 1.25, np.array([1350.0]))[0]
    assert s == pytest.approx(8.3e-6 * 3000 * 1.25 * 1.35**-3, rel=1e-12)
    assert kanal_ici_yayilma_s(100.0, -1.25, np.array([1350.0]))[0] > 0  # foff negatif olsa da pozitif


def test_snr_amplitude():
    assert snr_genlik(42.4, 1.0, 256, 39) == pytest.approx(42.4 / np.sqrt(256 * 39))


def test_beam_layout_and_gain():
    assert huzme_konumlari(1, 0.2).tolist() == [[0.0, 0.0]]
    assert huzme_konumlari(7, 0.2).shape == (7, 2)
    with pytest.raises(ValueError):
        huzme_konumlari(4, 0.2)
    m = huzme_konumlari(3, 0.2)
    assert np.allclose(np.hypot(*m[1:].T), 0.2)
    assert huzme_kazanci((0, 0), m[0], 0.1) == 1.0
    assert huzme_kazanci((0, 0), m[1], 0.1) == pytest.approx(np.exp(-0.04 / 0.02))
