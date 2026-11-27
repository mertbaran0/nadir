"""47b koşucusu (ön kayıt docs/superpowers/specs/2026-11-24-bl-47b-onkayit.md): BL Voyager-1 ON/OFF dizisinde bant ölçüleri,
havuzlanmış p + BH, sınıf, V1–V5 kapıları, enjeksiyonlar; MATLAB için CSV. Bağlı: moduller.bl.okuyucu, moduller.bl.cadence,
cekirdek.zaman_degisim. Kullanım: py -I gercek/bl_cadence.py   (proje kökünde)
"""
import glob
import json
import os
import sys

import numpy as np

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, KOK)
from cekirdek.zaman_degisim import bh  # noqa: E402
from moduller.bl.cadence import ADIM, ATAMALAR, GEN, GERCEK, bant_olcu, etiket_z, havuz_p, iki_asama, sinifla  # noqa: E402
from moduller.bl.okuyucu import bl_oku  # noqa: E402

GIRDI = os.path.join(KOK, "data", "bl", "indirilen")
CIKTI = os.path.join(KOK, "data", "bl_sonuc")
MAT = os.path.join(KOK, "data", "matlab_bl")
PENCERE = (8419.50, 8419.58)
DC = 8419.921875
Q = 0.10
TAU, TOHUM, OZET = "dl", 56000, "ozet.json"   # 48: "ic", 62000, "ozet_ic.json" (iki aşamalı havuz)


def cozumle(Y, SE):
    z = etiket_z(Y, SE, GERCEK, tau=TAU)
    z0 = np.column_stack([etiket_z(Y, SE, a, tau=TAU) for a in ATAMALAR])
    p, r = karar(z, z0)
    return z, z0, p, r, sinifla(Y, GERCEK)


def karar(z, z0):
    if TAU == "ic":
        return iki_asama(z, z0, Q)
    p = havuz_p(z, z0)
    return p, bh(p, Q)


def enjeksiyon(X, bas, Y, SE, Z0, b, rng, taramalar):
    """b bandına sürüklenen ton (piksel başına 8·MAD) ekler; etkilenen bantları yeniden ölçer. Döner: tespit (hedefe bağlı)."""
    foff = abs(bas[0]["foff"]) * 1e6
    t0 = bas[0]["tstart"]
    k0 = b * ADIM + ADIM + int(rng.integers(-100, 101))
    hiz = rng.uniform(-0.5, 0.5)
    lo, hi = (b - 1) * ADIM, (b - 1) * ADIM + 3 * ADIM + GEN
    Y2, SE2, Z02 = Y.copy(), SE.copy(), Z0.copy()
    bantlar = list(range(b - 1, b + 3))
    for s in range(6):
        Xb = np.array(X[s][:, lo:hi], np.float64)
        if s in taramalar:
            P = Xb[:, ADIM:ADIM + GEN]
            mad = np.median(1.4826 * np.median(np.abs(P - np.median(P, 1, keepdims=True)), 1))
            for t in range(Xb.shape[0]):
                sn = (bas[s]["tstart"] - t0) * 86400 + (t + 0.5) * bas[s]["tsamp"]
                Xb[t, k0 - lo + int(round(hiz * sn / foff))] += 8 * mad
        y, se, _ = bant_olcu(Xb)
        Y2[bantlar, s], SE2[bantlar, s] = y, se
    Z02[bantlar] = np.column_stack([etiket_z(Y2[bantlar], SE2[bantlar], a, tau=TAU) for a in ATAMALAR])
    z = etiket_z(Y2, SE2, GERCEK, tau=TAU)
    r = karar(z, Z02)[1]
    sn = sinifla(Y2[bantlar], GERCEK)
    return any(r[bb] and sn[i] == "hedefe_bagli" for i, bb in enumerate(bantlar[:3]))


def calis(n_enj=100):
    os.makedirs(CIKTI, exist_ok=True)
    os.makedirs(MAT, exist_ok=True)
    bas, X = [], []
    for yol in sorted(glob.glob(os.path.join(GIRDI, "*.h5"))):
        h, x = bl_oku(yol)
        bas.append(h)
        X.append(x)
    assert [h["source_name"] for h in bas] == ["VOYAGER-1", "VOYAGER-1 OFF"] * 3
    olc = [bant_olcu(x) for x in X]
    Y, SE = np.column_stack([o[0] for o in olc]), np.column_stack([o[1] for o in olc])
    kor = max(o[2] for o in olc)
    B = len(Y)
    fch1, foff = bas[0]["fch1"], bas[0]["foff"]
    ust = fch1 + foff * (np.arange(B) * ADIM)               # bandın en yüksek frekansı
    alt = fch1 + foff * (np.arange(B) * ADIM + GEN - 1)
    pen = np.nonzero((alt <= PENCERE[1]) & (ust >= PENCERE[0]))[0]
    kdc = int(round((DC - fch1) / foff))
    dc = np.nonzero((np.arange(B) * ADIM <= kdc) & (kdc < np.arange(B) * ADIM + GEN))[0]
    z, z0, p, r, sn = cozumle(Y, SE)
    np.savetxt(os.path.join(MAT, "Y.csv"), Y, fmt="%.17g", delimiter=",")
    np.savetxt(os.path.join(MAT, "SE.csv"), SE, fmt="%.17g", delimiter=",")
    np.savetxt(os.path.join(MAT, "python_z_p_r.csv" if TAU == "dl" else "python_z_p_r_ic.csv"), np.column_stack([z, z0, p, r]), fmt="%.17g", delimiter=",")
    yasak = set(pen) | set(dc)
    disari = [b for b in np.nonzero(r)[0] if b not in yasak]
    v1 = [int(b) for b in pen if r[b] and sn[b] == "hedefe_bagli"]
    uzak = np.array([b for b in range(2, B - 3) if min(abs(b - np.array(sorted(yasak)))) >= 4])
    tespit, her = [], []
    for i in range(n_enj):
        b = int(np.random.default_rng(TOHUM + i).choice(uzak))
        tespit.append(enjeksiyon(X, bas, Y, SE, z0, b, np.random.default_rng(TOHUM + i), GERCEK))
        her.append(enjeksiyon(X, bas, Y, SE, z0, b, np.random.default_rng(TOHUM + i), range(6)))
    medy = np.median(Y)
    her_yerde = [int(b) for b in range(B) if not r[b] and Y[b].min() > 3 * medy]
    o = {
        "bant": B, "pencere_bantlari": pen.tolist(), "dc_bantlari": dc.tolist(),
        "reddedilen": [{"bant": int(b), "frek_ust": float(ust[b]), "frek_alt": float(alt[b]), "z": float(z[b]),
                        "p": float(p[b]), "sinif": sn[b], "y": Y[b].round(3).tolist()} for b in np.nonzero(r)[0]],
        "pencere": [{"bant": int(b), "z": float(z[b]), "p": float(p[b]), "red": bool(r[b]), "sinif": sn[b],
                     "y": Y[b].round(3).tolist()} for b in pen],
        "dc": [{"bant": int(b), "red": bool(r[b]), "sinif": sn[b], "y": Y[b].round(3).tolist()} for b in dc],
        "her_yerde_sayisi": len(her_yerde),
        "yan_bant": [{"bant": int(bb), "z": float(z[bb]), "p": float(p[bb]), "red": bool(r[bb]), "sinif": sn[bb]}
                     for bb in (1272, 1273, 1303, 1304, 1305) if bb < B],
        "V1": {"hedefe_bagli_pencere": v1, "tuttu": len(v1) > 0},
        "V2": {"disarida_red": len(disari), "tuttu": len(disari) <= 2},
        "V3": {"oran": float(np.mean(tespit)), "tuttu": float(np.mean(tespit)) >= 0.8},
        "V4": {"her_taramada_hedefe_bagli": float(np.mean(her)),
               "dc_hedefe_bagli": any(r[b] and sn[b] == "hedefe_bagli" for b in dc),
               "tuttu": float(np.mean(her)) <= 0.10 and not any(r[b] and sn[b] == "hedefe_bagli" for b in dc)},
        "V5": {"en_buyuk": kor, "tuttu": kor <= 1e-9},
    }
    with open(os.path.join(CIKTI, OZET), "w", encoding="utf-8") as f:
        json.dump(o, f, ensure_ascii=False, indent=1)
    return o


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "ic":
        TAU, TOHUM, OZET = "ic", 62000, "ozet_ic.json"
    o = calis()
    for k in ("V1", "V2", "V3", "V4", "V5"):
        print(k, o[k])
    print("pencere", o["pencere"])
    print("dc", o["dc"])
    print("reddedilen", [(x["bant"], round(x["frek_ust"], 4), x["sinif"], round(x["z"], 1)) for x in o["reddedilen"]])
    print("her_yerde", o["her_yerde_sayisi"])
