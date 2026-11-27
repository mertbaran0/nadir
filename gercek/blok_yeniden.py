"""C3 (66. dal; ön kayıt docs/superpowers/specs/2026-11-26-blok-yeniden-ornekleme-c3-onkayit.md): sıfır dünyalar aynı verinin
yeniden dizilişleri olduğu için kalibrasyon sayımlarını zaman bloğu (Arecibo, 60 s) ya da dosya (Lovell) düzeyinde yeniden
örnekler; bir blok seçildiğinde o bloğun bütün dünyalardaki adayları birlikte gelir. Bağımsızlık varsayımlı aralıklarla
karşılaştırır. Bağlı: gercek (dunya_analiz, oz_kalibrasyon, oz_kalibrasyon_cnn), cekirdek.kalibrasyon_denetci.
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
CIKTI = os.path.join(KOK, "data", "blok_yeniden")
B_TEKRAR = 9999


def blok_saatleri(sure_s: float, maske, boy_s: float) -> np.ndarray:
    """[j·boy, (j+1)·boy) blokları (son blok kırpılır); maskeyle örtüşen süre düşülür. Saat cinsinden."""
    n = int(np.ceil(sure_s / boy_s))
    out = np.empty(n)
    for j in range(n):
        a, b = j * boy_s, min((j + 1) * boy_s, sure_s)
        ort = sum(max(0.0, min(b, y) - max(a, x)) for x, y in maske)
        out[j] = (b - a - ort) / 3600
    return out


def clopper_pearson(k: int, n: int, guven: float = 0.95) -> tuple[float, float]:
    """Kesin binom aralığı (ikiye bölme; scipy'siz)."""
    a = (1 - guven) / 2
    cdf = lambda p, kk: sum(comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(kk + 1))

    def kok(f):
        lo, hi = 0.0, 1.0
        for _ in range(200):
            m = (lo + hi) / 2
            lo, hi = (m, hi) if f(m) > 0 else (lo, m)
        return (lo + hi) / 2
    alt = 0.0 if k == 0 else kok(lambda p: a - (1 - cdf(p, k - 1)))
    ust = 1.0 if k == n else kok(lambda p: cdf(p, k) - a)
    return alt, ust


def yeniden(kB: np.ndarray, kC: np.ndarray, saat: np.ndarray, katman: np.ndarray, nB: int, nC: int, tohum: int,
            B: int = B_TEKRAR) -> dict:
    """Katman içinde bloklar yerine koyarak örneklenir. Döner: π* ve hız* yüzdelikleri, indisler, atlanan tekrar sayısı."""
    rng = np.random.default_rng(tohum)
    gruplar = [np.flatnonzero(katman == g) for g in np.unique(katman)]
    idx = np.empty((B, len(kB)), dtype=np.int64)
    for b in range(B):
        idx[b] = np.concatenate([g[rng.integers(0, len(g), len(g))] for g in gruplar])
    KB, KC, S = kB[idx].sum(1), kC[idx].sum(1), saat[idx].sum(1)
    tum = KB + KC
    gec = tum > 0
    pi = KC[gec] / tum[gec]
    hiz = tum / (S * (nB + nC))
    return {"pi_aralik": np.percentile(pi, [2.5, 97.5]).tolist(), "hiz_aralik": np.percentile(hiz, [2.5, 97.5]).tolist(),
            "atlanan": int(np.sum(~gec)), "idx": idx}


def ozet_kur(kB, kC, saat, katman, nB, nC, tohum, ad, B=B_TEKRAR) -> dict:
    from cekirdek.kalibrasyon_denetci import poisson_araligi
    kB, kC, saat = np.asarray(kB), np.asarray(kC), np.asarray(saat, float)
    k, kc = int(kB.sum() + kC.sum()), int(kC.sum())
    pi0 = nC / (nB + nC)
    r = yeniden(kB, kC, saat, np.asarray(katman), nB, nC, tohum, B)
    cp = clopper_pearson(kc, k)
    sa = float(saat.sum()) * (nB + nC)
    lo, hi = poisson_araligi(k)
    out = {"ad": ad, "kB": int(kB.sum()), "kC": kc, "pi": kc / k, "pi0": pi0, "pi_blok": r["pi_aralik"], "pi_bagimsiz": list(cp),
           "pi0_blokta": bool(r["pi_aralik"][0] <= pi0 <= r["pi_aralik"][1]),
           "hiz": k / sa, "hiz_blok": r["hiz_aralik"], "hiz_bagimsiz": [lo / sa, hi / sa],
           "genislik_orani_pi": (r["pi_aralik"][1] - r["pi_aralik"][0]) / (cp[1] - cp[0]),
           "genislik_orani_hiz": (r["hiz_aralik"][1] - r["hiz_aralik"][0]) / ((hi - lo) / sa),
           "n_blok": int(len(kB)), "atlanan": r["atlanan"]}
    return out, r["idx"]


def arecibo_tablo(boy_s: float = 60.0) -> dict:
    """Blok başına k_B, k_C (CNN, gün eşiği) ve maskeli saat; 18. dal S5 sayımlarıyla aynı aday kümesi."""
    from gercek.oz_kalibrasyon import _arecibo_temel
    from gercek.oz_kalibrasyon_cnn import B_YON, C_YON, _veri
    R, P, M = _veri()
    s = json.load(open(os.path.join(KOK, "data", "gercek", "derin_ag", "sonuc.json"), encoding="utf-8"))
    sureler, _, _, maske, _, _ = _arecibo_temel()
    kB, kC, saat, katman = [], [], [], []
    for gi, g in enumerate(sorted(sureler)):
        e = s["tam"]["gunler"][g]["esik"]
        h = blok_saatleri(sureler[g], maske[g], boy_s)
        sec = (R["gun"] == g) & (R["kaynak"] == "dunya_aday") & ~M & (P >= e)
        j = np.floor(R["t_s"][sec] / boy_s).astype(int)
        yb = np.isin(R["yon"][sec], B_YON)
        yc = np.isin(R["yon"][sec], C_YON)
        kB += np.bincount(j[yb], minlength=len(h))[:len(h)].tolist()
        kC += np.bincount(j[yc], minlength=len(h))[:len(h)].tolist()
        saat += h.tolist()
        katman += [gi] * len(h)
    return {"kB": kB, "kC": kC, "saat": saat, "katman": katman, "nB": len(B_YON), "nC": len(C_YON)}


def lovell_tablo() -> dict:
    """Dosya başına k_B (d9–d16), k_C (d21–d24), maskeli saat; 41. dal S2 C ailesi (eşik 0.712, aynı maske)."""
    from gercek.dunya_analiz import araliklar, icinde, maskeli_sure
    from gercek.lovell_deney import dosyalar
    from moduller.rf.okuyucu import FilDosyasi
    ag = os.path.join(KOK, "data", "lovell", "ag")
    V = np.load(os.path.join(ag, "resimler_lovell.npz"))
    pA = np.load(os.path.join(ag, "puanlar_lovell_s2.npz"))["pA"].astype(np.float64)
    s2 = json.load(open(os.path.join(KOK, "data", "gercek", "oz_kalibrasyon", "S2.json"), encoding="utf-8"))
    esik = s2["sertifika"]["esik"]
    dosya, dunya, kay, t, snr = (V[k] for k in ("dosya", "dunya", "kaynak", "t_s", "snr"))
    sureler = {e["ad"]: FilDosyasi(e["tam"]).sure_s for e in dosyalar()}
    parlak = {}
    for i in np.flatnonzero((dunya == -1) & (snr >= 15.0)):
        parlak.setdefault(str(dosya[i]), []).append(float(t[i]))
    ar = {f: araliklar(parlak.get(f, []), s) for f, s in sureler.items()}
    adlar = sorted(sureler)
    kB, kC, saat = [], [], []
    for f in adlar:
        m = (dosya == f) & (kay == "aday") & (pA >= esik)
        m &= np.array([not icinde(float(x), ar[f]) for x in t]) if m.any() else m
        kB.append(int(np.sum(m & np.isin(dunya, list(range(9, 17))))))
        kC.append(int(np.sum(m & np.isin(dunya, [21, 22, 23, 24]))))
        saat.append(maskeli_sure(sureler[f], ar[f]) / 3600)
    return {"kB": kB, "kC": kC, "saat": saat, "katman": [0] * len(adlar), "nB": 8, "nC": 4, "dosyalar": adlar}


def calistir() -> dict:
    from cekirdek.kalibrasyon_denetci import _hiz_binom
    os.makedirs(CIKTI, exist_ok=True)
    out = {}
    tablolar = {"arecibo": arecibo_tablo(60.0), "lovell": lovell_tablo()}
    for ad, tohum in (("arecibo", 6601), ("lovell", 6602)):
        T = tablolar[ad]
        o, idx = ozet_kur(T["kB"], T["kC"], T["saat"], T["katman"], T["nB"], T["nC"], tohum, ad)
        sB, sC = sum(T["saat"]) * T["nB"], sum(T["saat"]) * T["nC"]
        o["binom_P"] = _hiz_binom(o["kB"], sB, o["kC"], sC)
        out[ad] = o
        np.savetxt(os.path.join(CIKTI, f"{ad}_tablo.csv"), np.c_[T["kB"], T["kC"], T["saat"], T["katman"]], fmt="%.17g",
                   delimiter=",")
        np.savetxt(os.path.join(CIKTI, f"{ad}_idx.csv"), idx + 1, fmt="%d", delimiter=",")   # MATLAB 1 tabanlı
    out["C3a"] = "TUTTU" if out["arecibo"]["pi0_blokta"] else "TUTMADI"
    out["C3b"] = "TUTTU" if not out["lovell"]["pi0_blokta"] else "TUTMADI"
    duy = {}
    for boy in (8.0, 300.0):
        T = arecibo_tablo(boy)
        o, _ = ozet_kur(T["kB"], T["kC"], T["saat"], T["katman"], T["nB"], T["nC"], 6601, f"arecibo_{int(boy)}s")
        duy[f"{int(boy)}s"] = {k: o[k] for k in ("pi_blok", "pi0_blokta", "hiz_blok", "genislik_orani_pi", "genislik_orani_hiz")}
    out["duyarlilik_arecibo"] = duy
    with open(os.path.join(CIKTI, "sonuc.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    np.savetxt(os.path.join(CIKTI, "beklenen_py.csv"),
               np.array([[out[a]["kB"], out[a]["kC"], *out[a]["pi_blok"], *out[a]["hiz_blok"], *out[a]["pi_bagimsiz"]]
                         for a in ("arecibo", "lovell")]), fmt="%.17g", delimiter=",")
    return out


def matlab_disa() -> str:
    """matlab/blok_capraz.m için aday listeleri (blok tablosu MATLAB'da adaylardan yeniden kurulur): Arecibo (katman 1/2,
    t_s, tür 1=B 2=C) ve 60 s blok saatleri; Lovell (dosya sırası 1..31, tür) ve dosya saatleri."""
    from gercek.oz_kalibrasyon import _arecibo_temel
    from gercek.oz_kalibrasyon_cnn import B_YON, C_YON, _veri
    R, P, M = _veri()
    s = json.load(open(os.path.join(KOK, "data", "gercek", "derin_ag", "sonuc.json"), encoding="utf-8"))
    sureler, _, _, maske, _, _ = _arecibo_temel()
    ad, sa = [], []
    for gi, g in enumerate(sorted(sureler)):
        e = s["tam"]["gunler"][g]["esik"]
        sec = np.flatnonzero((R["gun"] == g) & (R["kaynak"] == "dunya_aday") & ~M & (P >= e) & np.isin(R["yon"], B_YON + C_YON))
        ad += [[gi + 1, float(R["t_s"][i]), 1 if R["yon"][i] in B_YON else 2] for i in sec]
        sa += [[gi + 1, h] for h in blok_saatleri(sureler[g], maske[g], 60.0)]
    np.savetxt(os.path.join(CIKTI, "arecibo_aday.csv"), np.array(ad), fmt="%.17g", delimiter=",")
    np.savetxt(os.path.join(CIKTI, "arecibo_saat.csv"), np.array(sa), fmt="%.17g", delimiter=",")
    L = lovell_tablo()
    la = [[j + 1, 1] for j, k in enumerate(L["kB"]) for _ in range(k)] + [[j + 1, 2] for j, k in enumerate(L["kC"]) for _ in range(k)]
    np.savetxt(os.path.join(CIKTI, "lovell_aday.csv"), np.array(la), fmt="%d", delimiter=",")
    np.savetxt(os.path.join(CIKTI, "lovell_saat.csv"), np.array(L["saat"]), fmt="%.17g", delimiter=",")
    return CIKTI


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "matlab":
        print(matlab_disa())
    else:
        print(json.dumps(calistir(), ensure_ascii=False, indent=1))
