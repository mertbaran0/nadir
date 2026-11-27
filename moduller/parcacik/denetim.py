"""45. dal: parçacık (iki-müon CSV) üst veri alanlarının veriyle denetimi (A0 tür profili): bildirilen M sütunu = (E, p)'den
hesaplanan değişmez kütle; yükler ±1; E ≥ |p| (yuvarlama payıyla). Neden: alanlar okunduğu gibi "belgelenmiş" kalmasın,
veriyle sınanabiliyorsa "doğrulanmış" ya da "çelişkili" olsun. Bağlı: moduller.parcacik.tumsek.kutle.
"""
from __future__ import annotations

import numpy as np

from moduller.parcacik.tumsek import kutle

ORAN, GORELI, M2_PAY = 0.99, 0.01, 0.01     # satırların ≥ %99'u; göreli fark ≤ 0.01; m² ≥ −0.01 GeV² (yuvarlama)


def parcacik_denetimleri(d: dict) -> dict:
    out = {}
    m = kutle(d["E1"], d["px1"], d["py1"], d["pz1"], d["E2"], d["px2"], d["py2"], d["pz2"])
    M = np.asarray(d["M"], float)
    rel = np.abs(m - M) / np.maximum(np.abs(M), 1e-12)
    pay = float(np.mean(rel <= GORELI))
    out["M"] = (pay >= ORAN, f"satırların {pay:.4f}'ünde |M_hesap − M| / M ≤ {GORELI}")
    q = np.concatenate([d["Q1"], d["Q2"]])
    ok_q = bool(np.all(np.isin(q, (-1, 1))))
    out["Q"] = (ok_q, "yükler ±1" if ok_q else f"±1 dışı yük: {int(np.sum(~np.isin(q, (-1, 1))))} değer")
    m2 = np.concatenate([d[f"E{k}"] ** 2 - d[f"px{k}"] ** 2 - d[f"py{k}"] ** 2 - d[f"pz{k}"] ** 2 for k in ("1", "2")])
    pay_e = float(np.mean(m2 >= -M2_PAY))
    out["E"] = (pay_e >= ORAN, f"müonların {pay_e:.4f}'ünde E² − p² ≥ −{M2_PAY} GeV²")
    return out
