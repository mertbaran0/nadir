"""Ayrıştırılabilirlik (kör nokta) testleri: paralel vektörler ayrıştırılamaz, dik olanlar ayrıştırılabilir; öneri edilen
ek hüzme açıyı gerçekten büyütür.
Bağlı: moduller.rf_cok.ayrisabilirlik.
"""
import numpy as np
import pytest

from moduller.rf_cok.ayrisabilirlik import ayrisabilirlik, oneri_konum


def test_parallel_not_separable():
    r = ayrisabilirlik(np.ones(3), 0.3 * np.ones(3))
    assert r["aci_derece"] == pytest.approx(0.0, abs=1e-6) and not r["ayrisabilir"]


def test_orthogonal_separable():
    r = ayrisabilirlik(np.array([1.0, 1.0, 0.0]), np.array([1.0, -1.0, 0.0]))
    assert r["aci_derece"] == pytest.approx(90.0) and r["ayrisabilir"] and r["kosul"] == pytest.approx(1.0)


def test_typical_beam_case_separable():
    r = ayrisabilirlik(np.ones(3), np.array([1.0, 0.135, 0.135]))
    assert r["ayrisabilir"] and r["aci_derece"] > 30


def test_suggestion_increases_angle():
    # Gerçek kör nokta: kaynak iki hüzmeye EŞİT uzaklıkta → G ∝ (1, 1) ∥ g. (Hüzmelerden uzak kaynak kör nokta DEĞİLDİR:
    # Gauss desende G'nin yönü korunur, yalnız büyüklüğü küçülür — bu tespit edilebilirlik sorunudur.)
    theta, sb = np.array([0.1, 0.0]), 0.1
    merk = np.array([[0.0, 0.0], [0.2, 0.0]])
    G = np.exp(-np.sum((theta - merk) ** 2, axis=1) / (2 * sb**2))
    g = np.ones(2)
    once = ayrisabilirlik(g, G)
    assert not once["ayrisabilir"] and once["aci_derece"] < 1e-6
    adaylar = np.array([[x, y] for x in np.linspace(-0.3, 0.5, 33) for y in np.linspace(-0.3, 0.3, 25)])
    konum, aci = oneri_konum(g, G, theta, sb, adaylar)
    # En iyi ek hüzme kaynağı GÖRMEYEN, yalnız paraziti gören bir "referans hüzme"dir (literatürdeki referans anten
    # yöntemi): kaynak kazancı ≈ 0 olan konum açıyı en çok büyütür.
    assert aci > 30
    assert np.exp(-np.sum((theta - konum) ** 2) / (2 * sb**2)) < 0.01
