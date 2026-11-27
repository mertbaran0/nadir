"""Sıfır dünya dönüşümünü MATLAB'da bağımsız doğrulamak için (15. dal): küçük bir kanal × zaman matrisi, frekanslar,
maske ve dört dünya için blok sırası ile Python'un dönüştürülmüş matrisi/maskesi CSV'ye yazılır.
matlab/dunya_dogrulama.m aynı dönüşümü kendi başına kurar ve karşılaştırır. Bağlı: gercek.dunya.
"""
from __future__ import annotations

import os
import sys

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np

from gercek.dunya import SIRALAR, uygula

DUNYALAR = (1, 5, 12, 24)


def disa_aktar(cikti: str) -> dict:
    os.makedirs(cikti, exist_ok=True)
    yaz = lambda ad, a: np.savetxt(os.path.join(cikti, ad), np.atleast_2d(a), fmt="%.17g", delimiter=",")
    rng = np.random.default_rng(15)
    f = 1774.53125 - 12.5 * np.arange(64)
    maske = f >= 1124.53125 - 1e-6
    maske[[7, 30]] = False                      # bant içinde iki ölü kanal (gerçek veride olduğu gibi)
    x = rng.normal(size=(64, 40)) * maske[:, None]
    yaz("f.csv", f), yaz("x.csv", x), yaz("maske.csv", maske.astype(int)), yaz("dunyalar.csv", DUNYALAR)
    for k in DUNYALAR:
        y, my = uygula(x, maske, f, k)
        yaz(f"sira_{k}.csv", np.array(SIRALAR[k - 1]) + 1)   # MATLAB: 1 tabanlı blok numaraları
        yaz(f"y_{k}.csv", y), yaz(f"maske_{k}.csv", my.astype(int))
    return {"dunyalar": DUNYALAR, "siralar": {k: SIRALAR[k - 1] for k in DUNYALAR}}


if __name__ == "__main__":
    print(disa_aktar(os.path.join("data", "matlab_dunya")))
