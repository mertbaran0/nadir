"""74. dal merdiveni, SONRADAN (betimleyici; hakem raporu 5, Bulgu 8b): sınıflandırıcısız bakış. Her basamakta ileri verideki
Heimdall adaylarından herhangi biri ±(0.05 s + yarım kutu) içinde olan sınama darbesi sayısı, listedeki zamanlar dosya içinde
rastgele kaydırılınca beklenen sayı, ileri ve tüm dünya aday sayıları. Bağlı: data/merdiven74/s74_H.csv, gercek.f4_standart.
"""
from __future__ import annotations

import csv
import json
import os
import sys

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TS = 768e-6


def adayli(liste, adaylar: dict) -> int:
    """adaylar: dosya → [(t, yarım pencere)]; liste: [(dosya, t)]."""
    return sum(any(abs(a - t) <= w for a, w in adaylar.get(d, [])) for d, t in liste)


def hesapla(n: int = 2000, tohum: int = 1) -> dict:
    from gercek.f4_standart import _ortak
    sureler, liste, _ = _ortak()
    L = [(b["dosya"], b["t_s"]) for b in liste["sinama"]]
    rows = list(csv.DictReader(open(os.path.join(KOK, "data", "merdiven74", "s74_H.csv"), encoding="utf-8")))
    out = {"not": "SONRADAN, betimleyici"}
    for b in ("L0", "L1", "L2", "L3"):
        ad = {}
        for r in rows:
            if r["basamak"] == b and int(r["dunya"]) == -1:
                ad.setdefault(r["dosya"], []).append((float(r["t_s"]), 0.05 + int(r["genislik"]) * TS / 2))
        rng = np.random.default_rng(tohum)
        sans = [adayli([(d, (t + rng.uniform(1, sureler[d] - 1)) % sureler[d]) for d, t in L], ad) for _ in range(n)]
        out[b] = {"adayli": adayli(L, ad), "sans_ort": float(np.mean(sans)), "sans_en_cok": int(max(sans)),
                  "ileri_aday": sum(len(v) for v in ad.values()), "tum_aday": sum(1 for r in rows if r["basamak"] == b)}
    with open(os.path.join(KOK, "data", "merdiven74", "sonradan.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    return out


if __name__ == "__main__":
    print(json.dumps(hesapla(), ensure_ascii=False, indent=1))
