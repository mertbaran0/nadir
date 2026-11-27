"""47a MATLAB çapraz doğrulama girdisi: 20 sentetik dönem serisi (aralık dışı tohum 59000+), ortak permütasyon dizisi ve
Python sonuçları (τ² DL, S, değişim dönemi, p) → data/matlab_zaman/*.csv. MATLAB: matlab/zaman_degisim_capraz.m.
Bağlı: cekirdek.zaman_degisim, gercek.zaman_degisim.
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from cekirdek.zaman_degisim import _basamak_coklu, basamak, dl_tau2  # noqa: E402
from gercek.zaman_degisim import nesne, TURLER  # noqa: E402

K = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "matlab_zaman")
os.makedirs(K, exist_ok=True)
Y, SE, R = [], [], []
idx = np.argsort(np.random.default_rng(59999).random((999, 20)), 1)
for i in range(20):
    n = nesne(np.random.default_rng(59000 + i), i % 2 == 0, (TURLER + [None])[i % 6])
    y, se = n["y"], np.maximum(n["se"], 1e-6)
    t2 = dl_tau2(y, se)
    S, c = basamak(y, se, t2)
    Sp, _ = _basamak_coklu(y[idx], se[idx], t2)
    p = (1 + (Sp >= S - 1e-12).sum()) / 1000
    Y.append(y); SE.append(se); R.append([t2, S, c, p])
np.savetxt(os.path.join(K, "Y.csv"), np.array(Y), delimiter=",", fmt="%.17g")
np.savetxt(os.path.join(K, "SE.csv"), np.array(SE), delimiter=",", fmt="%.17g")
np.savetxt(os.path.join(K, "P.csv"), idx + 1, delimiter=",", fmt="%d")
np.savetxt(os.path.join(K, "sonuc_py.csv"), np.array(R), delimiter=",", fmt="%.17g")
print("yazildi:", K)
