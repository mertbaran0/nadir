"""43. dal MATLAB çapraz doğrulaması için girdi: rastgele bir FFA girdisi (M × p), Python FFA profilleri ve kutu S/N'leri,
bir Z blok karıştırma örneği (girdi, blok sınırları, permütasyon, çıktı). Neden: FFA ve Z MATLAB'da bağımsız yeniden
hesaplanır. Bağlı: moduller.rf.periyodiklik, moduller.rf.sifir_aileleri. Çıktı: data/matlab_ffa/.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np  # noqa: E402

from moduller.rf.periyodiklik import ffa, profil_snr  # noqa: E402
from moduller.rf.sifir_aileleri import zaman_blok  # noqa: E402

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class _Kayit:
    """zaman_blok'un kullandığı rastgele sayıları kaydeden sarmalayıcı (sınırlar ve permütasyon MATLAB'a gider)."""

    def __init__(self, rng):
        self.rng, self.uz, self.perm = rng, [], None

    def uniform(self, a, b):
        v = self.rng.uniform(a, b)
        self.uz.append(v)
        return v

    def permutation(self, n):
        self.perm = self.rng.permutation(n)
        return self.perm


def main() -> str:
    c = os.path.join(KOK, "data", "matlab_ffa")
    os.makedirs(c, exist_ok=True)
    yaz = lambda ad, a: np.savetxt(os.path.join(c, ad), np.atleast_2d(np.asarray(a, float)), fmt="%.17g", delimiter=",")
    rng = np.random.default_rng(43)
    M, p = 32, 23
    X = rng.normal(size=(M, p))
    X[:, 5] += np.linspace(0, 3, M)
    F = ffa(X)
    s, w = profil_snr(F, 27, (1, 2, 4, 8))
    yaz("X.csv", X)
    yaz("F_py.csv", F)
    yaz("snr_py.csv", np.c_[s, w])
    x = rng.normal(size=500)
    k = _Kayit(np.random.default_rng(7))
    y = zaman_blok(x, 20, 40, k)
    yaz("z_x.csv", x)
    yaz("z_uz.csv", k.uz)
    yaz("z_perm.csv", k.perm)
    yaz("z_py.csv", y)
    return c


if __name__ == "__main__":
    print(main())
