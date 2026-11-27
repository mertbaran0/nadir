"""44. dal ön kayıtlı kapılarını (F1–F5) Colab'ın bölge başına JSON çıktılarından hesaplar. Kapı tanımları ön kayıttan
birebir (docs/superpowers/specs/2026-11-20-fikir-motoru-onkayit.md). Bağlı: gercek.fikir_motoru (DOGRU, BUTCE).
Kullanım: python araclar/p44_degerlendir.py <p44 klasörü>   Çıktı: data/fikir/ozet.json
"""
import glob
import json
import os
import sys
from itertools import combinations

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np  # noqa: E402

from gercek.fikir_motoru import DOGRU, SINANABILIR  # noqa: E402

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GOKYUZU = ["ters", "ton", "trombon", "dizi"]


def _anahtar(s, p):
    return (s, tuple(sorted(p.items())))


def _dogru_mu(tur, k):
    s, p = k["fikir"]["sablon"], k["param"]
    for ds, isaret in DOGRU[tur]:
        if s == ds and (isaret is None or np.sign(p.get("a", 0)) == isaret):
            return True
    return False


def _kapilar(r):
    return {_anahtar(k["fikir"]["sablon"], k["fikir"]["param"]): k for k in r["kapilar"]}


def kural_kabul(r):
    kp = _kapilar(r)
    return [kp[_anahtar(f["sablon"], f["param"])] for f in r["oneriler"] if kp[_anahtar(f["sablon"], f["param"])]["kabul"]]


def rastgele_yeniden(r, tur):
    kp = _kapilar(r)
    secim = list(combinations([_anahtar(s, p) for s, p in SINANABILIR], 2))
    return float(np.mean([any(kp[a]["kabul"] and _dogru_mu(tur, kp[a]) for a in c) for c in secim]))


def degerlendir(k):
    d = {}
    for f in glob.glob(os.path.join(k, "*.json")):
        with open(f) as g:
            r = json.load(g)
        d.setdefault(r["tur"] or "sifir", []).append(r)
    o = {"n": {t: len(v) for t, v in d.items()}}
    S = d.get("sifir", [])
    o["F1"] = {"oran": float(np.mean([len(kural_kabul(r)) > 0 for r in S]))}
    o["F1"]["tuttu"] = o["F1"]["oran"] <= 0.10
    kural, rast, tur_oran = [], [], {}
    for t in GOKYUZU:
        v = [any(_dogru_mu(t, k) for k in kural_kabul(r)) for r in d.get(t, [])]
        tur_oran[t] = float(np.mean(v))
        kural += v
        rast += [rastgele_yeniden(r, t) for r in d.get(t, [])]
    o["F2"] = {"oran": float(np.mean(kural)), "tur": tur_oran}
    o["F2"]["tuttu"] = o["F2"]["oran"] >= 0.6
    o["F3"] = {"kural": o["F2"]["oran"], "rastgele": float(np.mean(rast))}
    o["F3"]["tuttu"] = o["F3"]["kural"] >= o["F3"]["rastgele"] + 0.15
    par = [any(k["kabul"] for k in r["kapilar"]) for t in ("anlik_genis", "dar_ton") for r in d.get(t, [])]
    o["F4"] = {"oran": float(np.mean(par))}
    o["F4"]["tuttu"] = o["F4"]["oran"] <= 0.10
    kor = max(k["korunum"] for v in d.values() for r in v for k in r["kapilar"])
    o["F5"] = {"en_buyuk": kor, "tuttu": kor <= 1e-9}
    b = d.get("bilinen", [])
    o["kontrol_bilinen"] = float(np.mean([any(_dogru_mu("bilinen", k) for k in kural_kabul(r)) for r in b])) if b else None
    o["hepsi_kabul_tur"] = {t: float(np.mean([any(k["kabul"] for k in r["kapilar"]) for r in v])) for t, v in d.items()}
    return o


if __name__ == "__main__":
    o = degerlendir(sys.argv[1])
    os.makedirs(os.path.join(KOK, "data", "fikir"), exist_ok=True)
    with open(os.path.join(KOK, "data", "fikir", "ozet.json"), "w", encoding="utf-8") as f:
        json.dump(o, f, ensure_ascii=False, indent=1, default=float)
    print(json.dumps(o, ensure_ascii=False, indent=1, default=float))
