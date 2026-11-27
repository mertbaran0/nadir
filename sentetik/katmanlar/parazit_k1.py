"""Katman 3 — Parazit K1 ("Hombal uyumlu"): dar bant (seçilen kanallar, tüm zaman), geniş bant (seçilen örnekler,
tüm kanallar) ve periyodik geniş bant. Şiddet σ = 1 gürültüye göre (kσ → genlik k). Birleşik maske kaydedilir.
Bağlı: sentetik.tohum, sentetik.katmanlar._ortak.
"""
from __future__ import annotations

import numpy as np

from sentetik.ayar import VektorAyari
from sentetik.katmanlar._ortak import huzmelere_yay
from sentetik.tohum import katman_rng

KATMAN = "parazit_k1"


def k1(onceki: np.ndarray, ayar: VektorAyari) -> tuple[np.ndarray, dict]:
    _, n_c, n_s = onceki.shape
    o = ayar.olcek
    rng = katman_rng(ayar.ana_tohum, KATMAN, 0)
    desen = np.zeros((n_c, n_s))
    maske = np.zeros((n_c, n_s), dtype=bool)
    kayit = []
    for p in ayar.k1:
        m = np.zeros((n_c, n_s), dtype=bool)
        k = {"tur": p.tur, "siddet": p.siddet, "oran": p.oran, "kanallar": None, "ornekler": None}
        if p.tur == "dar":
            kan = np.sort(rng.choice(n_c, size=int(round(p.oran * n_c)), replace=False))
            m[kan, :] = True
            k["kanallar"] = kan.tolist()
        elif p.tur == "genis":
            orn = np.sort(rng.choice(n_s, size=int(round(p.oran * n_s)), replace=False))
            m[:, orn] = True
            k["ornekler"] = orn.tolist()
        elif p.tur == "periyodik":
            P = max(int(round(p.periyot_s / o.tsamp_s)), 1)
            acik = int(round(p.oran * P))
            faz = int(rng.integers(P))
            zaman = ((np.arange(n_s) - faz) % P) < acik
            m[:, zaman] = True
            k.update({"periyot_s": p.periyot_s, "faz_ornek": faz, "acik_ornek": acik})
        else:
            raise ValueError(f"bilinmeyen K1 parazit türü: {p.tur}")
        if p.siddet == 0.0:
            m[:] = False
        desen[m] += p.siddet
        maske |= m
        kayit.append(k)
    delta, kazanc = huzmelere_yay(desen, ayar, KATMAN)
    return delta, {"k1": kayit, "k1_huzme_kazanclari": kazanc, "maske_k1": maske}
