"""SVD prizmayı MATLAB'da bağımsız doğrulamak için (12. dal): iki gerçek parça (57644 ve 57645, normalleştirilmiş,
8× seyreltilmiş) ve bir sentetik zeminli kesit CSV'ye yazılır; Python'un σ, kip sayısı k ve bileşeni de yazılır.
matlab/svd_prizma_dogrulama.m aynısını yeniden hesaplar. Bağlı: moduller.rf.zemin, gercek.tarama.
"""
from __future__ import annotations

import glob
import os
import sys

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np

from gercek.tarama import PARCA_S, SEYRELTME, normallestir, ortusme_ornek, seyrelt
from moduller.rf.modul import RFGeometri
from moduller.rf.okuyucu import FilDosyasi
from moduller.rf.zemin import ayir


def _ic(x):
    """svd_prizma'nın iç büyüklükleri (σ, k) — rapor için; bileşen ayir'dan."""
    a = np.any(x != 0, axis=1)
    X = x[a]
    d = np.diff(X, axis=1)
    sig = float(np.median(1.4826 * np.median(np.abs(d - np.median(d, axis=1, keepdims=True)), axis=1))) / np.sqrt(2)
    S = np.linalg.svd(X, compute_uv=False)
    return sig, int(np.sum(S > sig * (np.sqrt(X.shape[0]) + np.sqrt(X.shape[1]))))


def disa_aktar(cikti: str) -> list[dict]:
    os.makedirs(cikti, exist_ok=True)
    yaz = lambda ad, a: np.savetxt(os.path.join(cikti, ad), np.atleast_2d(a), fmt="%.17g", delimiter=",")
    durumlar = []
    for g, parca in (("57644", 300), ("57645", 450)):
        yol = glob.glob(os.path.join("data", "gercek", "acik", "**", f"*_{g}_*.fil"), recursive=True)[0]
        d = FilDosyasi(yol)
        geo = RFGeometri(d.geometri.tsamp_s * SEYRELTME, d.geometri.f_mhz)
        kendi = int(round(PARCA_S / geo.tsamp_s))
        x = seyrelt(d.parca(parca * kendi * SEYRELTME, (kendi + ortusme_ornek(geo)) * SEYRELTME), SEYRELTME)
        durumlar.append((f"gercek_{g}", normallestir(x)[0], geo))
    rng = np.random.default_rng(12)
    C, T = 48, 6000
    geo = RFGeometri(655.36e-6, tuple(np.linspace(1774.5, 1150.0, C)))
    t = np.arange(T) * geo.tsamp_s
    x = rng.uniform(0.5, 1.5, C)[:, None] * (2 * np.sin(2 * np.pi * 0.5 * t))[None, :] + rng.normal(size=(C, T))
    x[-4:] = 0.0
    durumlar.append(("sentetik", x, geo))
    ozet = []
    for ad, x, geo in durumlar:
        _, b = ayir("svd_prizma", x, geo)
        sig, k = _ic(x)
        yaz(f"{ad}_x.csv", x), yaz(f"{ad}_b.csv", b), yaz(f"{ad}_ic.csv", [sig, k])
        ozet.append({"ad": ad, "boyut": x.shape, "sigma": sig, "k": k})
    with open(os.path.join(cikti, "durumlar.txt"), "w", encoding="ascii") as f:
        f.write("\n".join(o["ad"] for o in ozet))
    return ozet


if __name__ == "__main__":
    for o in disa_aktar(os.path.join("data", "matlab_svd")):
        print(o)
