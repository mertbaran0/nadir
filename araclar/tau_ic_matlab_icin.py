"""48 MATLAB çapraz doğrulama girdisi: 5 sentetik seri (y, se), permütasyon indeksleri ve Python'un τ²_iç basamak sonucu
(S, c, τ², p). Neden: grup içi τ² önemli bir algoritma değişikliği; MATLAB'da bağımsız yazılıp karşılaştırılır.
Bağlı: cekirdek.zaman_degisim. Kullanım: py -I araclar/tau_ic_matlab_icin.py
"""
import os
import sys

import numpy as np

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, KOK)
from cekirdek.zaman_degisim import _basamak_coklu_ic  # noqa: E402

D = os.path.join(KOK, "data", "matlab_tau_ic")
os.makedirs(D, exist_ok=True)
sonuc = []
for i in range(5):
    rng = np.random.default_rng(63000 + i)
    y, se = rng.normal(0, 1, 20), rng.uniform(0.1, 0.6, 20)
    if i % 2:
        y[rng.integers(4, 16):] += rng.normal(0, 3)
    idx = np.argsort(np.random.default_rng(63100 + i).random((999, 20)), 1)
    S, c, t2 = (v[0] for v in _basamak_coklu_ic(y[None], se[None]))
    Sp = _basamak_coklu_ic(y[idx], se[idx])[0]
    p = (1 + (Sp >= S - 1e-12).sum()) / 1000
    np.savetxt(os.path.join(D, f"seri{i}.csv"), np.c_[y, se], fmt="%.17g", delimiter=",")
    np.savetxt(os.path.join(D, f"perm{i}.csv"), idx + 1, fmt="%d", delimiter=",")
    sonuc.append([S, c, t2, p])
np.savetxt(os.path.join(D, "python.csv"), sonuc, fmt="%.17g", delimiter=",")
print(D, np.array(sonuc).round(4))
