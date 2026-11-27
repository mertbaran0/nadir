"""Yan bant (kimlik ekseni) testleri: bölge sınıflaması, taşıma oranı, beklenen yanlış, q değeri ve Poisson sınırları;
sentetik durumda yanlışların gerçek sayısı yan bantlardan doğru kestirilir."""
import numpy as np
import pytest

from gercek.yan_bant import K, Y, bolge, poisson_sinir, tasima_orani, yan_bant_q


def test_bolge():
    assert bolge(565.0) == "K" and bolge(540.0) == "K" and bolge(600.0) == "K"
    assert bolge(500.0) == "Y" and bolge(620.0) == "Y" and bolge(455.0) == "Y" and bolge(645.0) == "Y"
    assert bolge(535.0) == "pay" and bolge(605.0) == "pay" and bolge(450.0) == "dis"
    assert K == (540.0, 600.0) and Y == ((455.0, 530.0), (610.0, 645.0))


def test_tasima_orani_duz_dagilim():
    dm = np.linspace(455, 645, 1901)
    r = tasima_orani(dm)
    assert r == pytest.approx(60 / 110, rel=0.02)    # K genişliği 60, Y genişliği 75 + 35 = 110


def test_poisson_sinir():
    a, b = poisson_sinir(0)
    assert a == 0.0 and b == pytest.approx(2.996, abs=0.01)
    a, b = poisson_sinir(10)
    assert a == pytest.approx(5.43, abs=0.05) and b == pytest.approx(16.96, abs=0.05)


def test_yan_bant_q_sentetik():
    rng = np.random.default_rng(0)
    # yanlışlar DM'de düz, puanları düşük–orta; gerçekler K'de, puanları yüksek
    yanlis_dm, yanlis_p = rng.uniform(455, 645, 400), rng.uniform(0.5, 0.8, 400)
    gercek_dm, gercek_p = rng.normal(567, 5, 60), rng.uniform(0.85, 1.0, 60)
    dm = np.r_[yanlis_dm, gercek_dm]; p = np.r_[yanlis_p, gercek_p]
    r = tasima_orani(rng.uniform(455, 645, 5000))
    q, mu = yan_bant_q(dm, p, r)
    k = np.array([bolge(d) == "K" for d in dm])
    gercek_k = np.r_[np.zeros(400, bool), np.ones(60, bool)] & k
    assert mu == pytest.approx(np.sum(k[:400]), rel=0.3)          # K'deki yanlış sayısı yan banttan kestirilir
    assert np.all(q[gercek_k] <= 0.05) and np.median(q[k & ~gercek_k]) > 0.3
