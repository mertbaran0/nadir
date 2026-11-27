"""F5 (65. dal; ön kayıt docs/superpowers/specs/2026-11-26-kontrol-yildizlari-f5-onkayit.md): olay istatistiğini (49b sürümü)
katalogdan seçilmiş 20 olaysız Kepler yıldızında koşar. Neden: gerçek ışık eğrilerinde "işaret" oranını ölçmek (hakem B4/F5).
Bağlı: gercek.olay_49 (yildiz, aynı çağrı), cekirdek.olay, data/f5/kontrol_listesi.json, data/kepler_<KIC>/indirilen.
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
CIKTI = os.path.join(KOK, "data", "f5")
TOHUM0 = 76000
SINIR = 3


def binom_ust(k: int, n: int, p: float) -> float:
    """P(X ≥ k), X ~ Bin(n, p)."""
    return float(sum(comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(k, n + 1)))


def y1(pler: list[float]) -> dict:
    k = int(sum(p <= 0.05 for p in pler))
    return {"sayim": k, "n": len(pler), "binom_P": binom_ust(k, len(pler), 0.05), "karar": "TUTTU" if k <= SINIR else "TUTMADI"}


def _yildiz(a):
    import gercek.olay_49 as O
    O.REF = 1e-6                                      # 49b sürümü (komut satırı bayrağı yerine açık değer; işçide de)
    kic, tohum = a
    o = O.yildiz(os.path.join(KOK, "data", f"kepler_{kic}", "indirilen"), tohum)
    assert o["ref"] == 1e-6
    return kic, o


def calistir() -> dict:
    from concurrent.futures import ProcessPoolExecutor
    from araclar.surec import surec_sayisi
    liste = json.load(open(os.path.join(CIKTI, "kontrol_listesi.json"), encoding="utf-8"))["secilen"]
    isler = [(k, TOHUM0 + i) for i, k in enumerate(liste)]
    with ProcessPoolExecutor(min(surec_sayisi(), len(isler))) as ex:
        sonuc = dict(ex.map(_yildiz, isler))
    pler = [sonuc[k]["p"] for k in liste]
    isaret = [len(sonuc[k]["isaretli"]) for k in liste]
    from cekirdek.kalibrasyon_denetci import ks_iki_ornek
    duzgun = np.linspace(0.5 / len(pler), 1 - 0.5 / len(pler), len(pler))
    out = {"Y1": y1(pler), "yildizlar": {str(k): sonuc[k] for k in liste},
           "betimleyici": {"isaretli_ort": float(np.mean(isaret)), "isaretli": isaret, "p": pler,
                           "ceyrek_sayisi": [len(sonuc[k]["ceyrekler"]) for k in liste],
                           "ks_duzgun_P": ks_iki_ornek(np.array(pler), duzgun)}}
    with open(os.path.join(CIKTI, "sonuc.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1, default=float)
    return out


def matlab_disa() -> str:
    """matlab/olay_capraz.m girdileri (49. dalın biçimi): yıldız başına (k_e, n_e), tek blok P'leri ve Python O, blok, 1e-6
    kırpma kümesi ve referans momentleri. Çıktı: data/matlab_olay_f5/."""
    from cekirdek.olay import bb_moment, kirp, olay_O
    D = os.path.join(KOK, "data", "matlab_olay_f5")
    os.makedirs(D, exist_ok=True)
    o = json.load(open(os.path.join(CIKTI, "sonuc.json"), encoding="utf-8"))
    sat = []
    for i, (kic, y) in enumerate(o["yildizlar"].items()):
        k = np.array([r["k"] for r in y["ceyrekler"]]); n = np.array([r["n"] for r in y["ceyrekler"]])
        oo = olay_O(k, n)
        np.savetxt(os.path.join(D, f"seri{i}.csv"), np.c_[k, n], fmt="%d", delimiter=",")
        np.savetxt(os.path.join(D, f"ptek{i}.csv"), oo["p_tek"], fmt="%.17g")
        T6 = kirp(k, n, esik=1e-6)
        sat.append([oo["O"], oo["blok"][0] + 1, oo["blok"][1], *bb_moment(k[~T6], n[~T6]), int(T6.sum())])
    np.savetxt(os.path.join(D, "python.csv"), sat, fmt="%.17g", delimiter=",")
    return D


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "matlab":
        print(matlab_disa())
        sys.exit()
    o = calistir()
    print(json.dumps({"Y1": o["Y1"], "betimleyici": o["betimleyici"]}, ensure_ascii=False, indent=1, default=float))
