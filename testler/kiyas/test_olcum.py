"""Kıyas ölçütleri: Fp ve doğru geri kazanım elle hesaplananla aynı; kalan parazit sayımı.
Bağlı: kiyas.olcum.
"""
import numpy as np

from kiyas.olcum import kalan_parazit, ozetle


def test_summary_fp_and_recovery():
    snr_ref = np.array([20.0, 20.0, 20.0, 20.0])
    snr = np.array([25.0, 15.0, 6.0, 30.0])     # oran 1.25, 0.75, 0.3, 1.5
    o = ozetle(snr, snr_ref)
    assert o["fp"] == 0.75                      # ≥ 7 olanlar: 25, 15, 30
    assert o["dogru_geri_kazanim"] == 0.25      # yalnız 1.25 (sınır dahil)
    assert o["sisme"] == 0.25 and o["yenme"] == 0.5


def test_residual_rfi_count():
    rng = np.random.default_rng(1)
    x = rng.normal(size=(64, 5000))
    assert kalan_parazit(x, 1e-3) <= 2
    x[:, [100, 2000, 3000]] += 3.0
    assert kalan_parazit(x, 1e-3) >= 3


def test_residual_rfi_excludes_windows():
    rng = np.random.default_rng(1)
    x = rng.normal(size=(64, 5000))
    x[:, 100:110] += 3.0
    assert kalan_parazit(x, 1e-3) >= 10
    assert kalan_parazit(x, 1e-3, haric=[(95, 120)]) <= 2
