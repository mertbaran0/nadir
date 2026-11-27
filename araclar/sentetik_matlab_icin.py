"""Sentetik üretecin DM gecikmesi ve S/N ölçümünü MATLAB'da bağımsız doğrulamak için küçük bir vektörü CSV'ye yazar.
Python'un hesapladığı iki değeri (en alt kanal gecikmesi, gerçekleşen S/N) MATLAB betiğine yapıştırılmak üzere basar.
Bağlı: sentetik.uretec, sentetik.fizik, sentetik.olcum.
"""
from __future__ import annotations

import os
import sys

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np

from sentetik.ayar import DarbeAyari, Olcek, VektorAyari
from sentetik.fizik import dm_gecikme_s, kanal_ici_yayilma_s
from sentetik.olcum import dedisperse, kutu_snr
from sentetik.uretec import uret

O = Olcek("matlab", 64, 1.024e-3, 10.0)
DM, W, SNR, VARIS = 300.0, 0.04, 42.4, 4.0


def disa_aktar(cikti: str) -> dict:
    s = uret(VektorAyari(O, 11, darbeler=(DarbeAyari("frb", DM, W, SNR, ilk_varis_s=VARIS),)))
    f = O.frekanslar_mhz
    w_eff = W / O.tsamp_s + kanal_ici_yayilma_s(DM, O.foff_mhz, f).mean() / O.tsamp_s
    w = max(int(round(w_eff)), 1)
    seri = dedisperse(s.veri[0], DM, f, O.tsamp_s)
    snr = kutu_snr(seri, int(round(VARIS / O.tsamp_s)) + w // 2, w)
    os.makedirs(cikti, exist_ok=True)
    np.savetxt(os.path.join(cikti, "veri.csv"), s.veri[0], fmt="%.17g", delimiter=",")
    np.savetxt(os.path.join(cikti, "frekans.csv"), f, fmt="%.17g", delimiter=",")
    np.savetxt(os.path.join(cikti, "parametre.csv"), np.array([O.tsamp_s, DM, VARIS, w]), fmt="%.17g", delimiter=",")
    return {"snr": float(snr), "gecikme_alt_s": float(dm_gecikme_s(DM, f[-1:], f[0])[0])}


if __name__ == "__main__":
    r = disa_aktar(os.path.join("data", "matlab_sentetik"))
    print("CSV'ler yazildi: data\\matlab_sentetik\\")
    print("MATLAB betiginin basina yapistirilacak iki satir:")
    print(f"py_gecikme_alt_s = {r['gecikme_alt_s']:.17g};")
    print(f"py_snr = {r['snr']:.17g};")
