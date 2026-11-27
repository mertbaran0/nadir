"""B4: SVD prizmanın Gram yolunu (33. dal, gercek.hizli_pencere.svd_prizma_gram; NADİR çekirdeği ve GPU dışa aktarımı bunu
kullanır) MATLAB'da bağımsız doğrulamak için girdiler: bir Lovell parçası (kanal ve zamanda alt örneklenmiş; 160 × 2500),
bir Arecibo parçası ve bir sentetik zeminli kesit. Python Gram bileşeni, σ ve k yazılır. matlab/gram_svd_dogrulama.m hem
Gram yolunu hem tam SVD'yi yeniden hesaplar. Bağlı: gercek.hizli_pencere, gercek.tarama, moduller.rf.
"""
from __future__ import annotations

import glob
import os
import sys

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np

from gercek.hizli_pencere import svd_prizma_gram
from gercek.tarama import PARCA_S, SEYRELTME, normallestir, seyrelt
from moduller.rf.modul import RFGeometri
from moduller.rf.okuyucu import FilDosyasi


def _sigma(x):
    X = x[np.any(x != 0, axis=1)]
    d = np.diff(X, axis=1)
    return float(np.median(1.4826 * np.median(np.abs(d - np.median(d, axis=1, keepdims=True)), axis=1))) / np.sqrt(2)


def disa_aktar(cikti: str) -> list[dict]:
    os.makedirs(cikti, exist_ok=True)
    yaz = lambda ad, a: np.savetxt(os.path.join(cikti, ad), np.atleast_2d(a), fmt="%.17g", delimiter=",")
    durumlar = []
    d = FilDosyasi(os.path.join("data", "lovell", "acik", "lovell_000.fil"))
    geo = RFGeometri(d.geometri.tsamp_s * SEYRELTME, d.geometri.f_mhz)
    kendi = int(round(PARCA_S / geo.tsamp_s))
    z = normallestir(seyrelt(d.parca(6 * kendi * SEYRELTME, kendi * SEYRELTME), SEYRELTME))[0]
    durumlar.append(("lovell", z[::5, :2500], geo))                     # CSV boyutu için alt örnek (yöntem aynı)
    yol = glob.glob(os.path.join("data", "gercek", "acik", "**", "*_57644_*.fil"), recursive=True)[0]
    d = FilDosyasi(yol)
    geo = RFGeometri(d.geometri.tsamp_s * SEYRELTME, d.geometri.f_mhz)
    kendi = int(round(PARCA_S / geo.tsamp_s))
    durumlar.append(("arecibo", normallestir(seyrelt(d.parca(300 * kendi * SEYRELTME, kendi * SEYRELTME), SEYRELTME))[0], geo))
    rng = np.random.default_rng(38)
    C, T = 60, 4000
    t = np.arange(T)
    x = 3 * np.outer(rng.normal(size=C), np.sin(t / 150)) + 2 * np.outer(rng.normal(size=C), np.cos(t / 37)) + rng.normal(size=(C, T))
    x[[5, 40]] = 0.0
    durumlar.append(("sentetik", x, None))
    ozet = []
    for ad, x, geo in durumlar:
        b, k = svd_prizma_gram(x, geo, kip_say=True)
        yaz(f"{ad}_x.csv", x), yaz(f"{ad}_b.csv", b), yaz(f"{ad}_ic.csv", [_sigma(x), k])
        ozet.append({"ad": ad, "boyut": x.shape, "k": k})
    with open(os.path.join(cikti, "durumlar.txt"), "w", encoding="ascii") as f:
        f.write("\n".join(o["ad"] for o in ozet))
    return ozet


if __name__ == "__main__":
    for o in disa_aktar(os.path.join("data", "matlab_gram")):
        print(o)
