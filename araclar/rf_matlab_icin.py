"""RF tek darbe aramasını (DM ızgarası kaba-ince + yerel taban + kutu ızgarası) MATLAB'da bağımsız doğrulamak için küçük bir
FRB vektörünü CSV'ye yazar; Python'un bulduğu DM, t0, W ve S/N'yi döndürür / basar.
Bağlı: moduller.rf.arama, sentetik.
"""
from __future__ import annotations

import os
import sys

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np

from moduller.rf.arama import tek_darbe_ara
from moduller.rf.ayarlar import ARKA_PLAN_PENCERE_S, DM_MAX, KABA_KAT
from moduller.rf.modul import RFGeometri
from sentetik.ayar import DarbeAyari, Olcek, VektorAyari
from sentetik.uretec import uret

O = Olcek("rf_matlab", 64, 1.024e-3, 20.0)


def disa_aktar(cikti: str) -> dict:
    x = uret(VektorAyari(O, 21, darbeler=(DarbeAyari("frb", 300.0, 0.04, 30.0, ilk_varis_s=5.0),))).veri[0]
    geo = RFGeometri(O.tsamp_s, tuple(O.frekanslar_mhz))
    b = tek_darbe_ara(x, geo)
    os.makedirs(cikti, exist_ok=True)
    np.savetxt(os.path.join(cikti, "veri.csv"), x, fmt="%.17g", delimiter=",")
    np.savetxt(os.path.join(cikti, "frekans.csv"), geo.f, fmt="%.17g", delimiter=",")
    pencere = max(int(round(ARKA_PLAN_PENCERE_S / O.tsamp_s)), 3)
    np.savetxt(os.path.join(cikti, "parametre.csv"), np.array([O.tsamp_s, DM_MAX, KABA_KAT, pencere]),
               fmt="%.17g", delimiter=",")
    return {"dm": b.dm, "t0": b.t0_ornek, "w": b.w_ornek, "snr": b.snr}


if __name__ == "__main__":
    r = disa_aktar(os.path.join("data", "matlab_rf"))
    print("CSV'ler yazildi: data\\matlab_rf\\")
    print(f"py_dm = {r['dm']:.17g};\npy_t0 = {r['t0']};\npy_w = {r['w']};\npy_snr = {r['snr']:.17g};")
