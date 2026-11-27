"""Çok hüzmeli MATLAB dışa aktarıcı: CSV şekilleri ve değerler makul.
Bağlı: araclar.cok_huzme_matlab_icin.
"""
import numpy as np

from araclar.cok_huzme_matlab_icin import disa_aktar


def test_export(tmp_path):
    r = disa_aktar(str(tmp_path))
    X = np.loadtxt(tmp_path / "X.csv", delimiter=",")
    gG = np.loadtxt(tmp_path / "gG.csv", delimiter=",")
    assert X.shape[0] == 3 and gG.shape == (3, 2) and 10 < r["aci"] < 90 and r["s_toplam"] > 0
