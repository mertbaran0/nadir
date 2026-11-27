"""Çok hüzmeli EKK ayrıştırmasını MATLAB'da bağımsız doğrulamak için: örtüşme senaryolu 3 hüzmeli vektörde gök adayının
izindeki örnekleri (X: hüzme × örnek), kestirilen g ve G(θ)'yı CSV'ye yazar; Python'un katsayıları ve açı/koşul sayısını
döndürür. Bağlı: moduller.rf_cok, sentetik.
"""
from __future__ import annotations

import os
import sys

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np

from moduller.rf_cok.ayrisabilirlik import ayrisabilirlik
from moduller.rf_cok.gok_aday import gok_adaylari
from moduller.rf_cok.kazanc import parazit_kazanci
from moduller.rf_cok.modul import RFCokGeometri
from sentetik.ayar import DarbeAyari, HuzmeAyari, Olcek, VektorAyari
from sentetik.fizik import huzme_konumlari
from sentetik.uretec import uret

O = Olcek("cok_matlab", 64, 1.024e-3, 12.0)


def disa_aktar(cikti: str) -> dict:
    x = uret(VektorAyari(O, 31, darbeler=(DarbeAyari("frb", 300.0, 0.04, 30.0, ilk_varis_s=4.0),),
                         huzme=HuzmeAyari(n=3), ortusme=True)).veri
    geo = RFCokGeometri(O.tsamp_s, tuple(O.frekanslar_mhz), huzme_konumlari(3, 0.2), 0.1)
    g = parazit_kazanci(x)
    a = gok_adaylari(x, geo)[0]
    G = geo.G(a.theta)
    X = x[:, a.iz]
    coef = np.linalg.pinv(np.column_stack([g, G])) @ X
    r = ayrisabilirlik(g, G)
    os.makedirs(cikti, exist_ok=True)
    np.savetxt(os.path.join(cikti, "X.csv"), X, fmt="%.17g", delimiter=",")
    np.savetxt(os.path.join(cikti, "gG.csv"), np.column_stack([g, G]), fmt="%.17g", delimiter=",")
    return {"r_toplam": float(coef[0].sum()), "s_toplam": float(coef[1].sum()), "aci": r["aci_derece"],
            "kosul": r["kosul"]}


if __name__ == "__main__":
    v = disa_aktar(os.path.join("data", "matlab_cok_huzme"))
    print("CSV dosyalari yazildi: data/matlab_cok_huzme/")
    for k, val in v.items():
        print(f"py_{k} = {val:.17g};")
