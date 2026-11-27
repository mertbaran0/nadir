"""MATLAB dışa aktarıcı testi: CSV'ler doğru şekilde yazılır, Python S/N'si ve gecikme makul.
Bağlı: araclar.sentetik_matlab_icin.
"""
import numpy as np
import pytest

from araclar.sentetik_matlab_icin import disa_aktar


def test_export(tmp_path):
    r = disa_aktar(str(tmp_path))
    v = np.loadtxt(tmp_path / "veri.csv", delimiter=",")
    f = np.loadtxt(tmp_path / "frekans.csv", delimiter=",")
    prm = np.loadtxt(tmp_path / "parametre.csv", delimiter=",")
    assert v.shape == (64, 9766) and f.shape == (64,) and prm.shape == (4,)
    assert r["snr"] == pytest.approx(42.4, rel=0.10)
    assert r["gecikme_alt_s"] == pytest.approx(4.148808e3 * 300 * (f[-1] ** -2 - f[0] ** -2), rel=1e-12)
