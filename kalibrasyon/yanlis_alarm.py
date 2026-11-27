"""Tek darbe aramasının yanlış alarm kalibrasyonu: saf gürültüde kör aramanın en yüksek S/N'si Gumbel dağılımına uyar
(uç değer kuramı); dosya başına yanlış alarm olasılığı p için eşik = μ − β·ln(−ln(1 − p)).
Bağlı: sentetik (üreteç), moduller.rf.arama.
"""
from __future__ import annotations

import argparse
import csv
import os
import sys
from concurrent.futures import ProcessPoolExecutor

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np

from moduller.rf.arama import tek_darbe_ara
from moduller.rf.modul import RFGeometri
from sentetik.ayar import Olcek, VektorAyari
from sentetik.uretec import uret

EULER = 0.5772156649015329


def gumbel_uydur(ornekler) -> tuple[float, float]:
    """Momentler yöntemi: β = s·√6/π, μ = ort − γ·β."""
    x = np.asarray(ornekler, float)
    beta = float(x.std(ddof=1) * np.sqrt(6) / np.pi)
    return float(x.mean() - EULER * beta), beta


def esik(mu: float, beta: float, p: float) -> float:
    return float(mu - beta * np.log(-np.log(1.0 - p)))


def _bir(args) -> float:
    sure_s, n_kanal, tohum = args
    o = Olcek("ya", n_kanal, 1.024e-3, sure_s)
    x = uret(VektorAyari(o, tohum)).veri[0]
    return float(tek_darbe_ara(x, RFGeometri(o.tsamp_s, tuple(o.frekanslar_mhz))).snr)


def max_snr_olc(sure_s: float, adet: int, n_kanal: int = 256, isci: int = 6, tohum0: int = 10_000) -> list[float]:
    isler = [(sure_s, n_kanal, tohum0 + i) for i in range(adet)]
    if isci <= 1:
        return [_bir(a) for a in isler]
    with ProcessPoolExecutor(max_workers=isci) as ex:
        return list(ex.map(_bir, isler))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--sureler", nargs="*", type=float, default=[15.0, 30.0, 60.0])
    ap.add_argument("--adet", type=int, default=60)
    ap.add_argument("--isci", type=int, default=6)
    a = ap.parse_args()
    os.makedirs(os.path.join("data", "kalibrasyon"), exist_ok=True)
    yol = os.path.join("data", "kalibrasyon", "yanlis_alarm.csv")
    with open(yol, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["sure_s", "tohum_sira", "max_snr"])
        for T in a.sureler:
            for i, v in enumerate(max_snr_olc(T, a.adet, isci=a.isci)):
                w.writerow([T, i, v])
            f.flush()
            print("bitti", T, flush=True)
    print("yazildi", yol)
