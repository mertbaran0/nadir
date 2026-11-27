"""48b çapraz doğrulama girdisi: 5 sabit 8 bitlik dizi (64 kanal) ve dosya_ozellik(niceleme=True) çıktısı → data/matlab_nicem/.
Neden: seviye se'sinin nicemleme tabanı MATLAB'da bağımsız hesaplansın. Bağlı: moduller.rf.donem.
"""
import os
import sys

import numpy as np

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, KOK)
from moduller.rf.donem import dosya_ozellik  # noqa: E402

if __name__ == "__main__":
    D = os.path.join(KOK, "data", "matlab_nicem")
    os.makedirs(D, exist_ok=True)
    for i in range(5):
        rng = np.random.default_rng(880 + i)
        x = np.clip(np.round(rng.normal(60 + 30 * i, 1 + 3 * i, (64, 16 * 64 * 2))), 0, 255).astype(np.uint8)
        x[16:32, 500:700] += np.uint8(5 * i)                       # bir alt bantta kısa yükselme
        o = dosya_ozellik(x, alt=16, n_parca=16, kutu=64, niceleme=True)
        np.savetxt(os.path.join(D, f"x{i}.csv"), x, fmt="%d", delimiter=",")
        np.savetxt(os.path.join(D, f"py{i}.csv"), np.c_[o["seviye"], o["seviye_se"]], fmt="%.17g", delimiter=",")
    print(D)
