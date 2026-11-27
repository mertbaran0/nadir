"""MATLAB dışa aktarıcı testi: CSV'ler doğru boyutta yazılıyor ve Python'un iki doğrulama değeri makul.
Bağlı: araclar.matlab_icin_disa_aktar, araclar.oyuncak_veri_uret.
"""
import numpy as np

from araclar.matlab_icin_disa_aktar import export
from araclar.oyuncak_veri_uret import make_toy


def test_export_writes_csvs_and_values(tmp_path):
    src = str(tmp_path / "o.npz")
    make_toy(src, seed=0)
    out = tmp_path / "matlab"
    err, corr = export(src, str(out))
    orig = np.loadtxt(out / "orijinal.csv", delimiter=",")
    comps = np.loadtxt(out / "bilesenler.csv", delimiter=",")
    res = np.loadtxt(out / "kalinti.csv", delimiter=",")
    assert orig.shape == res.shape == (8192,) and comps.shape[0] == 8192 and comps.shape[1] >= 2
    assert np.max(np.abs(orig - (comps.sum(axis=1) + res))) <= 1e-10 * np.max(np.abs(orig))
    assert err <= 1e-10 and abs(corr) < 0.3
