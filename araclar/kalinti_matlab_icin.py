"""42. dal MATLAB çapraz doğrulaması için girdi: küçük bir sentetik alet verisi (64 kanal, 4 s) ve Python'un karo
istatistikleri, Fisher ve BH sonuçları. Neden: kalıntı muayenesinin sayısal çekirdeği MATLAB'da bağımsız yeniden hesaplanır.
Bağlı: gercek.kalinti_muayene, moduller.rf.kalinti_karo, cekirdek.kalinti_muayene. Çıktı: data/matlab_kalinti/.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np  # noqa: E402

from cekirdek.kalinti_muayene import bh, fisher_p  # noqa: E402
from gercek.kalinti_muayene import KOK, sentetik_arka_plan, sentetik_geo  # noqa: E402
from moduller.rf.kalinti_karo import karo_istatistikleri  # noqa: E402


def main() -> str:
    cikti = os.path.join(KOK, "data", "matlab_kalinti")
    os.makedirs(cikti, exist_ok=True)
    yaz = lambda ad, a: np.savetxt(os.path.join(cikti, ad), np.atleast_2d(np.asarray(a, float)), fmt="%.17g", delimiter=",")
    geo = sentetik_geo()
    x, m = sentetik_arka_plan(4.0, 7, geo)
    s = karo_istatistikleri(x, m, geo, 1.0, 8)
    yaz("x.csv", x)
    yaz("m.csv", m.astype(float))
    yaz("ic.csv", [geo.tsamp_s, 1.0, 8])
    yaz("karo_py.csv", s.reshape(s.shape[0] * s.shape[1], 4))
    rng = np.random.default_rng(3)
    P = rng.uniform(1e-4, 1, (25, 4))
    P[:3] = rng.uniform(1e-6, 1e-3, (3, 4))
    yaz("fisher_girdi.csv", P)
    f = np.array([fisher_p(r) for r in P])
    yaz("fisher_py.csv", f)
    yaz("bh_py.csv", bh(f, 0.05).astype(float))
    return cikti


if __name__ == "__main__":
    print(main())
