"""47c koşucusu (ön kayıt docs/superpowers/specs/2026-11-24-isik-egrisi-47c-onkayit.md): KIC 8462852'nin 18 Kepler çeyreğinden
sönüm ve merkez doluluğu serileri, 47a çekirdeğiyle sınama, C1–C4 kapıları; MATLAB için ara CSV. Bağlı: moduller.isik.donem,
cekirdek.zaman_degisim. Kullanım: py -I gercek/isik_egrisi.py   (proje kökünde)
"""
import glob
import json
import os
import sys

import numpy as np

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, KOK)
from cekirdek.zaman_degisim import bicim, sina  # noqa: E402
from moduller.isik.donem import ceyrek_oku, ceyrek_ozellik, normalize  # noqa: E402

GIRDI = os.path.join(KOK, "data", "kepler", "indirilen")
CIKTI = os.path.join(KOK, "data", "isik")
MAT = os.path.join(KOK, "data", "matlab_isik")
BILINEN = {8, 16, 17}


def calis():
    os.makedirs(CIKTI, exist_ok=True)
    os.makedirs(MAT, exist_ok=True)
    oz = []
    for yol in sorted(glob.glob(os.path.join(GIRDI, "*_llc.fits"))):
        c = ceyrek_oku(yol)
        oz.append(ceyrek_ozellik(c))
        np.savetxt(os.path.join(MAT, f"q{c['ceyrek']:02d}.csv"), normalize(c["PDCSAP_FLUX"])[0], fmt="%.17g")
    oz.sort(key=lambda r: r["ceyrek"])
    np.savetxt(os.path.join(MAT, "python_sonum.csv"), [[r["sonum"], r["sonum_se"]] for r in oz], fmt="%.17g",
               delimiter=",")
    y, se = np.array([r["sonum"] for r in oz]), np.array([r["sonum_se"] for r in oz])
    ym, sem = np.array([r["merkez"] for r in oz]), np.array([r["merkez_se"] for r in oz])
    s = sina(y, np.maximum(se, 1e-6), np.random.default_rng(55000))
    m = sina(ym, np.maximum(sem, 1e-6), np.random.default_rng(55001))
    q = [r["ceyrek"] for r in oz]
    ust2 = [q[i] for i in np.argsort(-y)[:2]]
    b = bicim(y, np.maximum(se, 1e-6), s["tau2"], True) if s["p"] <= 0.05 else None
    kor = max([r["korunum"] for r in oz] + ([b["korunum"]] if b else []))
    o = {
        "ceyrekler": oz,
        "sonum_sina": s, "merkez_sina": m,
        "C1": {"en_yuksek_iki": ust2, "tuttu": set(ust2) <= BILINEN},
        "C2": {"p": s["p"], "tuttu": s["p"] <= 0.05},
        "C3": {"merkez_p": m["p"], "merkez_tepe": q[int(np.argmax(ym))], "sonum_tepe": q[int(np.argmax(y))],
               "tuttu": m["p"] > 0.05 and int(np.argmax(ym)) != int(np.argmax(y))},
        "C4": {"en_buyuk": kor, "tuttu": kor <= 1e-9},
        "bicim": None if b is None else {k: b[k] for k in ("sinif", "model", "uyum_p", "bic_farki")} |
        {k: b[k] for k in ("donem", "aralik") if k in b},
    }
    with open(os.path.join(CIKTI, "ozet.json"), "w", encoding="utf-8") as f:
        json.dump(o, f, ensure_ascii=False, indent=1, default=lambda v: v.tolist() if hasattr(v, "tolist") else float(v))
    return o


if __name__ == "__main__":
    o = calis()
    for r in o["ceyrekler"]:
        print(f"Q{r['ceyrek']:02d} mod {r['modul']:2d} n {r['n']:4d} sonum {r['sonum']:.5f}±{r['sonum_se']:.5f} "
              f"merkez {r['merkez']:.5f} log_sap {r['log_sap']:.4f}")
    for k in ("C1", "C2", "C3", "C4", "bicim"):
        print(k, o[k])
