"""46a ön kayıtlı kapıları (Q1–Q4; docs/superpowers/specs/2026-11-23-kova-fdr-onkayit.md) 44b bölge çıktılarından:
havuzlanmış konformal p + BH (q = 0.10) ile koşu düzeyinde kova ataması. Ek hesap yok.
Kullanım: python araclar/p46a_degerlendir.py data/fikir/p44b   Çıktı: data/fikir/ozet_46a.json.
Bağlı: cekirdek.kova_fdr, araclar.p44_degerlendir, araclar.p44b_degerlendir.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np  # noqa: E402

from araclar.p44_degerlendir import GOKYUZU, _dogru_mu  # noqa: E402
from araclar.p44b_degerlendir import yukle  # noqa: E402
from cekirdek.kova_fdr import bh, bolge_pleri, kova  # noqa: E402
from cekirdek.kovalar import Bucket  # noqa: E402

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
Q, N_KOSU = 0.10, 200


def kosu(bolgeler, kalibrasyon="gecerli"):
    """Bir koşu: [(kova, karar kapısı)] bölge sırasıyla; ayrıca bölge başına 80-dünya BH'sinin reddi (betimleyici)."""
    girdi = [[(k["kazanc"], np.asarray(k["bos"], float)) for k in r["kapilar"]] for r in bolgeler]
    p, karar = bolge_pleri(girdi)
    red = bh(p, Q)
    out = []
    for r, ki, rd in zip(bolgeler, karar, red):
        kk = r["kapilar"][int(ki)]
        kitaplik = kk["fikir"]["sablon"] == "T1" and kk["fikir"]["param"].get("isaret") == 1
        out.append((kova(bool(rd), kitaplik, any(k["kabul"] for k in r["kapilar"]), kalibrasyon), kk))
    p_yerel = np.minimum(4 * np.array([min(k["p"] for k in r["kapilar"]) for r in bolgeler]), 1.0)
    return out, bh(p_yerel, Q), p


def degerlendir(sonuclar):
    sifir = [r for r in sonuclar if r["tur"] is None]
    gok = [r for r in sonuclar if r["tur"] in GOKYUZU]
    bil = [r for r in sonuclar if r["tur"] == "bilinen"]
    ust = (Bucket.K1, Bucket.K2)
    o = {"n": {"sifir": len(sifir), "gokyuzu": len(gok), "bilinen": len(bil)}}
    herhangi = []
    for b in range(N_KOSU):
        rng = np.random.default_rng(46000 + b)
        sec = [sifir[i] for i in rng.choice(len(sifir), 40, replace=False)]
        k, _, _ = kosu(sec)
        herhangi.append(any(x[0] in ust for x in k))
    o["Q1"] = {"oran": float(np.mean(herhangi)), "tuttu": float(np.mean(herhangi)) <= 0.10}
    fdp, guc, dogru, guc_yerel = [], [], [], []
    for b in range(N_KOSU):
        rng = np.random.default_rng(46500 + b)
        sec = [sifir[i] for i in rng.choice(len(sifir), 36, replace=False)] + \
              [gok[i] for i in rng.choice(len(gok), 4, replace=False)]
        k, red_yerel, _ = kosu(sec)
        yuk = [(r, x) for r, x in zip(sec, k) if x[0] in ust]
        fdp.append(sum(r["tur"] is None for r, _ in yuk) / max(1, len(yuk)))
        guc += [x[0] in ust for r, x in zip(sec, k) if r["tur"]]
        dogru += [_dogru_mu(r["tur"], x[1]) for r, x in yuk if r["tur"]]
        guc_yerel += [bool(d) for r, d in zip(sec, red_yerel) if r["tur"]]
    o["Q2"] = {"fdr": float(np.mean(fdp)), "tuttu": float(np.mean(fdp)) <= 0.10}
    o["Q3"] = {"guc": float(np.mean(guc)), "tuttu": float(np.mean(guc)) >= 0.80}
    o["Q4"] = {"dogru": float(np.mean(dogru)) if dogru else None, "n": len(dogru),
               "tuttu": bool(dogru) and float(np.mean(dogru)) >= 0.80}
    o["betimleyici"] = {"guc_bolge_p_ile": float(np.mean(guc_yerel))}
    k1 = []
    for b in range(N_KOSU):
        rng = np.random.default_rng(47000 + b)
        sec = [sifir[i] for i in rng.choice(len(sifir), 36, replace=False)] + \
              [bil[i] for i in rng.choice(len(bil), 4, replace=False)]
        k, _, _ = kosu(sec)
        k1 += [x[0] is Bucket.K1 for r, x in zip(sec, k) if r["tur"]]
    o["betimleyici"]["bilinen_K1"] = float(np.mean(k1))
    from scipy.stats import kstest
    _, _, p_sifir = kosu(sifir)
    o["betimleyici"]["sifir_bolge_p_KS"] = float(kstest(p_sifir, "uniform").pvalue)
    o["betimleyici"]["sifir_bolge_p_le_0.05"] = float(np.mean(p_sifir <= 0.05))
    return o


if __name__ == "__main__":
    o = degerlendir(yukle(sys.argv[1]))
    with open(os.path.join(KOK, "data", "fikir", "ozet_46a.json"), "w", encoding="utf-8") as f:
        json.dump(o, f, ensure_ascii=False, indent=1)
    print(json.dumps(o, ensure_ascii=False, indent=1))
