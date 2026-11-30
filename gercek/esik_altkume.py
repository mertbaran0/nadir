"""Eşik duyarlılığı (SONRADAN, betimleyici; hakem raporu 4 B2 ve 5 Bulgu 8c): Lovell'in 32 sıfır dünyasından (d9–d16, d21–d32,
d33–d44) rastgele 8'lik altkümelerle eşik kurulunca (saatte 1, maskeli saat) ağın ve S/N kuralının 24 sınama darbesinden
bulduğu sayının dağılımı. Ön kayıtlı sonuçların yerine geçmez. Bağlı: gercek.f4_standart, gercek.standart_72,
gercek.siniflandirici, gercek.dunya_analiz.
"""
from __future__ import annotations

import json
import os
import sys

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DUNYALAR = tuple(range(9, 17)) + tuple(range(21, 33)) + tuple(range(33, 45))     # eğitim (1–4) ve zaman tersi dışında hepsi


def bulunan(esik: float, ileri: list[dict], liste: list[dict], tol: float = 0.05) -> int:
    """Eşik üstü ileri adaylardan ±(tol + yarım kutu) içinde olanı bulunan sınama darbesi sayısı."""
    return sum(any(r["puan"] >= esik and r["dosya"] == b["dosya"] and abs(r["t_s"] - b["t_s"]) <= tol + r.get("yg", 0.0)
                   for r in ileri) for b in liste)


def altkume_esikleri(puanlar: dict, saat_dunya: float, n: int, k: int = 8, tohum: int = 7401) -> list[float]:
    """puanlar: dünya → maske dışı puanlar. Her altkümede saatte 1 eşiği (siniflandirici.puan_esigi)."""
    from gercek.siniflandirici import puan_esigi
    rng = np.random.default_rng(tohum)
    d = sorted(puanlar)
    out = []
    for _ in range(n):
        sec = rng.choice(len(d), k, replace=False)
        p = np.concatenate([puanlar[d[i]] for i in sec]) if k else np.zeros(0)
        out.append(float(puan_esigi(p, saat_dunya * k, 1.0)))
    return out


def hesapla(n: int = 20000) -> dict:
    from gercek.dunya_analiz import icinde, maskeli_sure
    from gercek.f4_standart import _ortak, maske, satirlar
    from gercek.standart_72 import satirlar_yontemler
    sureler, liste, _ = _ortak()
    tum = satirlar()
    ar = maske([r for r in tum if r["kaynak"] == "aday"], sureler)
    saat = sum(maskeli_sure(s, ar[f]) for f, s in sureler.items()) / 3600
    Y = satirlar_yontemler()
    yeni = {(r["dosya"], round(r["t_s"], 6)): r for r in Y["N"]}           # d33–d44 (72. dal)
    out = {"not": "SONRADAN, betimleyici; ön kayıtlı sonuçların yerine geçmez", "n_altkume": n, "dunya_saati": saat}
    for ad, anahtar_eski in (("N", "pA"), ("S", "snr")):
        puan = {k: [] for k in DUNYALAR}
        for r in tum:                                                      # d9–d24 (40/41. dal adayları)
            if r["kaynak"] == "aday" and r["dunya"] in puan and r["dunya"] < 33 and not icinde(r["t_s"], ar[r["dosya"]]):
                puan[r["dunya"]].append(r[anahtar_eski])
        Ymot = Y[ad]
        import numpy as _np
        Yz = _np.load(os.path.join(KOK, "data", "standart72", "yeni.npz"))
        for i in range(len(Yz["t_s"])):
            k = int(Yz["dunya"][i])
            if k >= 33 and not icinde(float(Yz["t_s"][i]), ar[str(Yz["dosya"][i])]):
                puan[k].append(float(Yz["pN"][i] if ad == "N" else Yz["snr"][i]))
        puan = {k: np.asarray(v, float) for k, v in puan.items()}
        ileri = [r for r in Ymot if r["rol"] == "ileri"]
        from gercek.siniflandirici import puan_esigi
        out[ad + "_d33_d40"] = float(puan_esigi(np.concatenate([puan[k] for k in range(33, 41)]), saat * 8, 1.0))   # 72. dal ile aynı olmalı
        es = altkume_esikleri(puan, saat, n)
        b = np.array([bulunan(e, ileri, liste["sinama"]) for e in es])
        out[ad] = {"ortanca": float(np.median(b)), "yuzde_2_5": float(np.quantile(b, 0.025)),
                   "yuzde_97_5": float(np.quantile(b, 0.975)), "dagilim": {int(x): int((b == x).sum()) for x in np.unique(b)},
                   "esik_ortanca": float(np.median(es))}
    with open(os.path.join(KOK, "data", "standart72", "esik_altkume.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    return out


if __name__ == "__main__":
    print(json.dumps(hesapla(int(sys.argv[1]) if len(sys.argv) > 1 else 20000), ensure_ascii=False, indent=1))
