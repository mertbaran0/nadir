"""F6 (63. dal; ön kayıt docs/superpowers/specs/2026-11-26-yalniz-dm-f6-onkayit.md): ayırıcı tanının "gerçek" kararını,
yalnız kimlik (DM) testine dayanan taban çizgisiyle aday bazında eşleştirerek karşılaştırır. Neden: hakem raporu C5 —
tanının bir DM kesmesine ne eklediği ölçülmemişti. Bağlı: gercek.lovell_tani, moduller.rf.tani, data/lovell/tani,
data/gercek/derin_ag/hipotez.json.
"""
from __future__ import annotations

import json
import os
import sys
from math import comb

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CIKTI = os.path.join(KOK, "data", "tani_dm")


def eslestir(tani: np.ndarray, taban: np.ndarray) -> dict:
    """b = taban evet & tanı değil; c = tanı H1 & taban hayır."""
    tani, taban = np.asarray(tani, bool), np.asarray(taban, bool)
    return {"ikisi": int(np.sum(tani & taban)), "b": int(np.sum(taban & ~tani)), "c": int(np.sum(tani & ~taban)),
            "hicbiri": int(np.sum(~tani & ~taban))}


def mcnemar_iki_yonlu(b: int, c: int) -> float:
    """Kesin iki yönlü McNemar: min(1, 2 · P(X ≤ min(b, c))), X ~ Bin(b + c, 1/2)."""
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    return float(min(1.0, 2 * sum(comb(n, i) for i in range(k + 1)) / 2 ** n))


def l1_karar(S: dict, G: dict) -> str:
    """Ön kayıt L1: S'de P < 0.05 ve b > c; G'de b − c ≤ 1."""
    return "TUTTU" if (S["p"] < 0.05 and S["b"] > S["c"] and G["b"] - G["c"] <= 1) else "TUTMADI"


def _ozet(tani, taban) -> dict:
    e = eslestir(tani, taban)
    e.update({"n": int(len(tani)), "tani_pay": float(np.mean(tani)), "taban_pay": float(np.mean(taban)),
              "p": mcnemar_iki_yonlu(e["b"], e["c"])})
    return e


def lovell() -> dict:
    """37. dalın çapraz doğrulamalı tanısı (dosya grubu) ile kimlik testi, aday bazında."""
    from gercek.lovell_tani import KIMLIK, _gozlem, tablo_kur
    from moduller.rf.tani import tani
    s = json.load(open(os.path.join(KOK, "data", "lovell", "tani", "sonuc.json"), encoding="utf-8"))
    sat = s["satirlar"]
    tab = {g: tablo_kur([r for r in sat if r["grup"] != g])["L"] for g in ("on", "sinama")}
    h1 = lambda r: tani(_gozlem(r["testler"]), KIMLIK if "kimlik" in r["testler"] else None,
                        L=tab[r["grup"]])["karar"] == "H1"
    out = {}
    for k in ("G", "S"):
        rr = [r for r in sat if r["kume"] == k]
        out[k] = _ozet(np.array([h1(r) for r in rr]), np.array([r["testler"]["kimlik"] == "evet" for r in rr]))
        out[k]["satir"] = [[int(h1(r)), int(r["testler"]["kimlik"] == "evet")] for r in rr]
    return out


def arecibo() -> dict:
    """21. dalın kararları (betimleyici; sayımlar ön kayıttan önce görüldü)."""
    a = json.load(open(os.path.join(KOK, "data", "gercek", "derin_ag", "hipotez.json"), encoding="utf-8"))["adaylar"]
    out = {}
    for k in ("G", "S"):
        rr = [x for x in a if x["grup"] == k]
        out[k] = _ozet(np.array([x["karar"] == "H1" for x in rr]), np.array([x["testler"]["kimlik"] == "evet" for x in rr]))
        out[k]["satir"] = [[int(x["karar"] == "H1"), int(x["testler"]["kimlik"] == "evet")] for x in rr]
    return out


def calistir() -> dict:
    L, A = lovell(), arecibo()
    out = {"lovell": L, "arecibo": A, "L1": l1_karar(L["S"], L["G"])}
    os.makedirs(CIKTI, exist_ok=True)
    with open(os.path.join(CIKTI, "F6.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    for ad, d in (("lovell", L), ("arecibo", A)):
        for k in ("G", "S"):
            np.savetxt(os.path.join(CIKTI, f"{ad}_{k}.csv"), np.array(d[k]["satir"]), fmt="%d", delimiter=",")
    # MATLAB çapraz doğrulaması için beklenen değerler: satır = lovell G, lovell S, arecibo G, arecibo S
    np.savetxt(os.path.join(CIKTI, "beklenen_py.csv"),
               np.array([[d[k][x] for x in ("ikisi", "b", "c", "hicbiri", "p")] for d in (L, A) for k in ("G", "S")]),
               fmt="%.17g", delimiter=",")
    return out


if __name__ == "__main__":
    o = calistir()
    kisa = {a: {k: {x: v for x, v in o[a][k].items() if x != "satir"} for k in ("G", "S")} for a in ("lovell", "arecibo")}
    print(json.dumps({**kisa, "L1": o["L1"]}, ensure_ascii=False, indent=1))
