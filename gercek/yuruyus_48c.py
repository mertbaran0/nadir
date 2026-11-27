"""48c koşucusu (ön kayıt docs/superpowers/specs/2026-11-25-yuruyus-48c-onkayit.md): biçim yarışında kalıntı öz-ilişki
sınaması; Y1–Y4 sentetik kapılar ve MATLAB girdisi. Üreteç 47a/48 ile aynı (gercek.zaman_degisim.nesne), τ_iç.
Kullanım: py -I gercek/yuruyus_48c.py [kapilar|matlab]. Bağlı: cekirdek.zaman_degisim, gercek.zaman_degisim.
"""
import json
import os
import sys

import numpy as np

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, KOK)
import gercek.zaman_degisim as G  # noqa: E402
from cekirdek.zaman_degisim import bicim, oz_iliski_p, sina  # noqa: E402

TURLER = ["yuruyus", "seviye", "suruklenme", "gecici", "kaybolan", "beliren"]
GERCEK = ["seviye", "suruklenme", "kaybolan", "beliren"]
ALFA = 0.05


def kapilar(N: int = 300) -> dict:
    sat = []
    for k, tur in enumerate(TURLER):
        dol = tur in ("kaybolan", "beliren")
        for i in range(N):
            n = G.nesne(np.random.default_rng(88000 + 1000 * k + i), dol, tur)
            se = np.maximum(n["se"], G.SE_TABAN)
            o = sina(n["y"], se, np.random.default_rng(89000 + i), tau="ic")
            if o["p"] > 0.01:
                continue
            b0 = bicim(n["y"], se, o["tau2"], dol)
            b1 = bicim(n["y"], se, o["tau2"], dol, oz_rng=np.random.default_rng(89500 + i), oz_alfa=ALFA)
            sat.append({"tur": tur, "i": i, "once": b0["sinif"], "sonra": b1["sinif"], "oz_p": b1["oz_p"],
                        "korunum": b1["korunum"]})
    g = lambda t: [x for x in sat if x["tur"] == t]  # noqa: E731
    yy = g("yuruyus")
    y1 = float(np.mean([x["sonra"] == "bilinmiyor" for x in yy]) - np.mean([x["once"] == "bilinmiyor" for x in yy]))
    gr = [x for x in sat if x["tur"] in GERCEK]
    d_once = float(np.mean([x["once"] == x["tur"] for x in gr]))
    d_sonra = float(np.mean([x["sonra"] == x["tur"] for x in gr]))
    dogru = [x for x in gr if x["once"] == x["tur"]]
    y3 = float(np.mean([x["oz_p"] < ALFA for x in dogru]))
    kor = max(x["korunum"] for x in sat)
    o = {"n_saptanan": {t: len(g(t)) for t in TURLER},
         "Y1": {"bilinmiyor_once": float(np.mean([x["once"] == "bilinmiyor" for x in yy])),
                "bilinmiyor_sonra": float(np.mean([x["sonra"] == "bilinmiyor" for x in yy])), "artis": y1, "tuttu": y1 >= 0.15},
         "Y2": {"dogru_once": d_once, "dogru_sonra": d_sonra, "dusus": d_once - d_sonra, "tuttu": d_once - d_sonra <= 0.06},
         "Y3": {"oran": y3, "n": len(dogru), "tuttu": y3 <= 0.07},
         "Y4": {"en_buyuk": kor, "tuttu": kor <= 1e-9},
         "betimleyici": {t: {"once": {s: sum(x["once"] == s for x in g(t)) for s in {x["once"] for x in g(t)}},
                             "sonra": {s: sum(x["sonra"] == s for x in g(t)) for s in {x["sonra"] for x in g(t)}}} for t in TURLER}}
    os.makedirs(G.CIKTI, exist_ok=True)
    json.dump(sat, open(os.path.join(G.CIKTI, "yuruyus_48c_ham.json"), "w"))
    json.dump(o, open(os.path.join(G.CIKTI, "ozet_48c.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return o


def matlab():
    D = os.path.join(KOK, "data", "matlab_oz")
    os.makedirs(D, exist_ok=True)
    t = np.arange(G.E)
    sat = []
    for i in range(5):
        r = np.random.default_rng(870 + i)
        y = np.cumsum(r.normal(0, 0.2, G.E)) if i % 2 else np.where(t < 6 + i, 0.0, 1.0) + r.normal(0, 0.1, G.E)
        se = r.uniform(0.05, 0.15, G.E)
        tau2 = 0.01 * i
        X = np.c_[t < 6 + i, t >= 6 + i].astype(float) if i != 4 else np.c_[np.ones(G.E), t]
        eps = np.random.default_rng(1870 + i).normal(size=(999, G.E))
        p = oz_iliski_p(y, se, tau2, X, np.random.default_rng(1870 + i))
        np.savetxt(os.path.join(D, f"seri{i}.csv"), np.c_[y, se, X], fmt="%.17g", delimiter=",")
        np.savetxt(os.path.join(D, f"eps{i}.csv"), eps, fmt="%.17g", delimiter=",")
        sat.append([tau2, p])
    np.savetxt(os.path.join(D, "python.csv"), sat, fmt="%.17g", delimiter=",")
    print(D)


if __name__ == "__main__":
    if sys.argv[1] == "matlab":
        matlab()
    else:
        print(json.dumps({k: v for k, v in kapilar().items() if k != "betimleyici"}, ensure_ascii=False, indent=1))
