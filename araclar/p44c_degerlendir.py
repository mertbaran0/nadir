"""44c ön kayıtlı kapıları (G1–G4) bölge başına JSON'lardan (docs/superpowers/specs/2026-11-21-fikir-motoru-44c-onkayit.md).
Kullanım: python araclar/p44c_degerlendir.py <p44c klasörü>   Çıktı: data/fikir/ozet_44c.json. Bağlı: araclar.p44_degerlendir.
"""
import glob
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np  # noqa: E402

from araclar.p44_degerlendir import GOKYUZU, _dogru_mu  # noqa: E402

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _karar_dogru(r, tur):
    k = r["karar"]
    return k is not None and _dogru_mu(tur, {"fikir": {"sablon": k["sablon"]}, "param": k["param"]})


def degerlendir(k):
    d = {}
    for f in glob.glob(os.path.join(k, "*.json")):
        with open(f) as g:
            r = json.load(g)
        d.setdefault(r["tur"] or "sifir", []).append(r)
    o = {"n": {t: len(v) for t, v in d.items()}}
    o["G1"] = {"oran": float(np.mean([r["karar"] is not None for r in d["sifir"]]))}
    o["G1"]["tuttu"] = o["G1"]["oran"] <= 0.10
    tur = {t: float(np.mean([_karar_dogru(r, t) for r in d[t]])) for t in GOKYUZU}
    o["G2"] = {"oran": float(np.mean([_karar_dogru(r, t) for t in GOKYUZU for r in d[t]])), "tur": tur}
    o["G2"]["tuttu"] = o["G2"]["oran"] >= 0.8
    o["G3"] = {"oran": float(np.mean([r["karar"] is not None for t in ("anlik_genis", "dar_ton") for r in d[t]]))}
    o["G3"]["tuttu"] = o["G3"]["oran"] <= 0.10
    kor = max(x["korunum"] for v in d.values() for r in v for x in r["kapilar"])
    o["G4"] = {"en_buyuk": kor, "tuttu": kor <= 1e-9}
    o["kontrol_bilinen"] = float(np.mean([_karar_dogru(r, "bilinen") for r in d["bilinen"]]))
    o["karar_dagilimi"] = {t: {s: sum((r["karar"] or {}).get("sablon") == s for r in v) for s in ("T1", "T2", "T3", None)}
                           for t, v in d.items()}
    return o


if __name__ == "__main__":
    o = degerlendir(sys.argv[1])
    with open(os.path.join(KOK, "data", "fikir", "ozet_44c.json"), "w", encoding="utf-8") as f:
        json.dump(o, f, ensure_ascii=False, indent=1, default=str)
    print(json.dumps(o, ensure_ascii=False, indent=1, default=str))
