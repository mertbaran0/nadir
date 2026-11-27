"""Katman 4 — Parazit K2 ("gerçekçi" yersel): 50 Hz şebeke ve harmonikleri, radar darbeleri, frekansta doğrusal
kayan uydu benzeri dar bant. Gerçek uydu yörüngesi değildir (bilinen sınır). Birleşik maske kaydedilir.
Bağlı: sentetik.tohum, sentetik.katmanlar._ortak.
"""
from __future__ import annotations

import numpy as np

from sentetik.ayar import VektorAyari
from sentetik.katmanlar._ortak import huzmelere_yay
from sentetik.tohum import katman_rng

KATMAN = "parazit_k2"


def k2(onceki: np.ndarray, ayar: VektorAyari) -> tuple[np.ndarray, dict]:
    _, n_c, n_s = onceki.shape
    o = ayar.olcek
    t = np.arange(n_s) * o.tsamp_s
    rng = katman_rng(ayar.ana_tohum, KATMAN, 0)
    desen = np.zeros((n_c, n_s))
    maske = np.zeros((n_c, n_s), dtype=bool)
    kayit = []
    for p in ayar.k2:
        prm = dict(p.parametreler)
        katki = np.zeros((n_c, n_s))
        if p.tur == "sebeke":
            harm = prm.get("harmonikler", [100.0, 150.0])
            agir = prm.get("agirliklar", [0.5, 0.25])
            mod = (1 + np.cos(2 * np.pi * 50.0 * t + rng.uniform(0, 2 * np.pi))) / 2
            for h, w in zip(harm, agir):
                mod = mod + w * (1 + np.cos(2 * np.pi * h * t + rng.uniform(0, 2 * np.pi))) / 2
            mod = mod / (1 + sum(agir))
            kan = np.sort(rng.choice(n_c, size=int(round(p.oran * n_c)), replace=False))
            katki[kan, :] = p.siddet * mod
            prm.update({"harmonikler": harm, "agirliklar": agir, "kanallar": kan.tolist()})
        elif p.tur == "radar":
            pri = float(prm.get("pri_s", 0.5))
            c0, c1 = prm.get("kanal_araligi", [0, n_c])
            P = max(int(round(pri / o.tsamp_s)), 1)
            faz = int(rng.integers(P))
            orn = np.arange(faz, n_s, P)
            katki[c0:c1, orn] = p.siddet
            prm.update({"pri_s": pri, "kanal_araligi": [int(c0), int(c1)], "ornekler": orn.tolist()})
        elif p.tur == "uydu":
            f0 = float(prm.get("f0_mhz", 1600.0))
            hiz = float(prm.get("hiz_mhz_s", 0.5))
            gk = int(prm.get("genislik_kanal", 3))
            merkez = np.rint((o.fch1_mhz - (f0 + hiz * t)) / abs(o.foff_mhz)).astype(int)
            for c_off in range(-(gk // 2), gk - gk // 2):
                c = merkez + c_off
                ok = (c >= 0) & (c < n_c)
                katki[c[ok], np.flatnonzero(ok)] = p.siddet
            prm.update({"f0_mhz": f0, "hiz_mhz_s": hiz, "genislik_kanal": gk})
        else:
            raise ValueError(f"bilinmeyen K2 parazit türü: {p.tur}")
        desen += katki
        maske |= katki != 0
        kayit.append({"tur": p.tur, "siddet": p.siddet, "oran": p.oran, "parametreler": prm})
    delta, kazanc = huzmelere_yay(desen, ayar, KATMAN)
    return delta, {"k2": kayit, "k2_huzme_kazanclari": kazanc, "maske_k2": maske}
