"""İmza tarayıcıyı MATLAB'da bağımsız doğrulamak için: eğitilmiş paketin ağırlıkları, sınav + açık küme özellikleri ve
Python'un olasılık/BİLİNMİYOR/ECE sonuçları CSV'ye yazılır; matlab/imza_dogrulama.m aynısını yeniden hesaplar.
Bağlı: cekirdek.ogrenme, yapay_zeka.
"""
from __future__ import annotations

import os
import sys

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np

from cekirdek.ogrenme import ece, model_yukle
from yapay_zeka.egit import MODEL_YOLU


def disa_aktar(veri: dict, paket: dict, cikti: str) -> dict:
    s = paket["siniflar"]
    sec = (veri["kume"] == "sinav") | (veri["kume"] == "acik")
    X = veri["X"][sec]
    y = np.array([s.index(c) + 1 if c in s else 0 for c in veri["sinif"][sec]])  # MATLAB: 1 tabanlı, 0 = açık küme
    Z = paket["olcek"].donustur(X)
    P = paket["model"].olasilik(Z, paket["sicaklik"])
    U = paket["acik_kume"].bilinmiyor(Z)
    ic = y > 0
    e = ece(P[ic], y[ic] - 1)
    os.makedirs(cikti, exist_ok=True)
    yaz = lambda ad, a: np.savetxt(os.path.join(cikti, ad), np.atleast_2d(a), fmt="%.17g", delimiter=",")
    m = paket["model"]
    if m.tur == "mlp":
        yaz("model_tur.csv", [2])
        yaz("W1.csv", m.W1), yaz("b1.csv", m.b1), yaz("W2.csv", m.W2), yaz("b2.csv", m.b2)
    else:
        yaz("model_tur.csv", [1])
        yaz("W1.csv", m.W), yaz("b1.csv", m.b)
    a = paket["acik_kume"]
    yaz("X.csv", X), yaz("y.csv", y), yaz("ort.csv", paket["olcek"].ort), yaz("sap.csv", paket["olcek"].sap)
    yaz("T.csv", [paket["sicaklik"]]), yaz("merkez.csv", a.merkez), yaz("Sinv.csv", a.Sinv), yaz("q.csv", [a.q_alt, a.q_ust])
    yaz("beklenen_P.csv", P), yaz("beklenen_U.csv", U), yaz("beklenen_ece.csv", [e])
    return {"n": int(len(y)), "ece": e, "model": m.tur}


if __name__ == "__main__":
    from yapay_zeka.veri_kumesi import kume_oku
    print(disa_aktar(kume_oku(os.path.join("data", "yapay_zeka", "ornekler.csv")), model_yukle(MODEL_YOLU),
                     os.path.join("data", "matlab_imza")))
