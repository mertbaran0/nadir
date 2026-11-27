"""46b değerlendirici (docs/superpowers/specs/2026-11-23-terfi-onkayit.md).
  python araclar/p46b_degerlendir.py oneri  → kalibrasyon (s0, d0), A kampanyasının önerisi → data/terfi/oneri.json
  python araclar/p46b_degerlendir.py son    → P1–P5 → data/terfi/ozet.json
Bağlı: cekirdek.terfi, araclar.p44b_degerlendir.yukle.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np  # noqa: E402

from araclar.p44b_degerlendir import yukle  # noqa: E402
from cekirdek.terfi import d0_kalibre, oneri  # noqa: E402

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
T = os.path.join(KOK, "data", "terfi")
IZGARA = np.round(np.arange(0.005, 0.1001, 0.005), 3)


def _uye(r):
    return (f"{r['tur'] or 'sifir'}_{r['tohum']}", r["tanimlayici"], r["iz_puan"], r["bicim"])


def kalibre():
    kal = [_uye(r) for r in yukle(os.path.join(T, "kal"))]
    return d0_kalibre(kal, IZGARA, boy=30, n_kampanya=200, tohum0=49800, hedef=0.05)


def oneri_asamasi():
    s0, d0, tablo = kalibre()
    a = yukle(os.path.join(T, "a"))
    k4 = [r for r in a if r["K4"]]
    on = oneri([_uye(r) for r in k4], s0, d0)
    o = {"s0": s0, "d0": d0, "kalibrasyon_tablosu": tablo, "n_a": len(a), "n_k4": len(k4),
         "k4_gulumseme": sum(r["tur"] == "gulumseme" for r in k4),
         "a_gulumseme": sum(r["tur"] == "gulumseme" for r in a),
         "oneriler": [{"uyeler": x["uyeler"], "bicim": x["bicim"].tolist()} for x in on],
         "bicim": on[0]["bicim"].tolist() if on else None,
         "insan_onayi": "deney geregi otomatik (on kayit); gercek kullanimda insan onayi gerekir"}
    with open(os.path.join(T, "oneri.json"), "w", encoding="utf-8") as f:
        json.dump(o, f, ensure_ascii=False, indent=1)
    return o


def son():
    with open(os.path.join(T, "oneri.json"), encoding="utf-8") as f:
        on = json.load(f)
    s0, d0 = on["s0"], on["d0"]
    o = {"s0": s0, "d0": d0}
    p1 = yukle(os.path.join(T, "p1"))
    uyeler = [_uye(r) for r in p1 if r["K4"]]
    kimlik = [f"sifir_{r['tohum']}" for r in p1]
    oneri_var = []
    for b in range(200):
        sec = set(np.random.default_rng(49900 + b).choice(kimlik, 30, replace=False))
        oneri_var.append(bool(oneri([u for u in uyeler if u[0] in sec], s0, d0)))
    o["P1"] = {"oran": float(np.mean(oneri_var)), "tuttu": float(np.mean(oneri_var)) <= 0.10}
    tutar = False
    for x in on["oneriler"]:
        g = sum(u.startswith("gulumseme") for u in x["uyeler"])
        if g / len(x["uyeler"]) >= 0.8 and g >= 0.5 * max(on["k4_gulumseme"], 1):
            tutar = True
    o["P2"] = {"oneriler": [{"n": len(x["uyeler"]), "gulumseme": sum(u.startswith("gulumseme") for u in x["uyeler"])}
                            for x in on["oneriler"]], "k4_gulumseme": on["k4_gulumseme"],
               "a_gulumseme": on["a_gulumseme"], "tuttu": tutar}
    bd = os.path.join(T, "b")
    if on["bicim"] is None or not os.path.isdir(bd):
        o["P3"] = o["P4"] = {"durum": "kosulmadi (oneri yok)"}
        kor = []
    else:
        b = yukle(bd)
        kab = {t: float(np.mean([r["T5"]["kabul"] for r in b if (r["tur"] or "sifir") == t]))
               for t in ("gulumseme", "sifir", "bilinen", "ters")}
        o["P3"] = {"gulumseme": kab["gulumseme"], "sifir": kab["sifir"],
                   "tuttu": kab["gulumseme"] >= 0.8 and kab["sifir"] <= 0.10}
        kor_ = [r["T5"]["kazanc"] < max(r["T1_kazanc"].values()) for r in b if r["tur"] in ("bilinen", "ters")]
        o["P4"] = {"oran": float(np.mean(kor_)), "tuttu": float(np.mean(kor_)) >= 0.9,
                   "t5_kabul_bilinen": kab["bilinen"], "t5_kabul_ters": kab["ters"]}
        kor = [r["korunum"] for r in b]
    kor += [k["korunum"] for d in ("a", "p1") for r in yukle(os.path.join(T, d)) for k in r["kapilar"]]
    o["P5"] = {"en_buyuk": max(kor), "tuttu": max(kor) <= 1e-9}
    with open(os.path.join(T, "ozet.json"), "w", encoding="utf-8") as f:
        json.dump(o, f, ensure_ascii=False, indent=1)
    return o


if __name__ == "__main__":
    o = oneri_asamasi() if sys.argv[1] == "oneri" else son()
    print(json.dumps({k: v for k, v in o.items() if k not in ("kalibrasyon_tablosu",)}, ensure_ascii=False, indent=1,
                     default=str)[:4000])
