"""RF MATLAB dışa aktarıcı testi: CSV'ler doğru şekilde, sonuç makul.
Bağlı: araclar.rf_matlab_icin.
"""
import numpy as np
import pytest

from araclar.rf_matlab_icin import disa_aktar


def test_export(tmp_path):
    r = disa_aktar(str(tmp_path))
    assert np.loadtxt(tmp_path / "veri.csv", delimiter=",").shape == (64, 19531)
    assert np.loadtxt(tmp_path / "parametre.csv", delimiter=",").shape == (4,)
    assert r["dm"] == pytest.approx(300.0, rel=0.05) and r["snr"] > 20
