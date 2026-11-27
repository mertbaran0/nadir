"""49 ve 49b koşucusu (ön kayıtlar docs/superpowers/specs/2026-11-24-olay-49-onkayit.md, 2026-11-25-olay-49b-onkayit.md):
sentetik kapılar (6 süreç, düşük öncelik), Kepler yıldızlarında çeyrek sayımı ve olay sınaması, MATLAB girdisi. 49b yalnız
önyükleme referansını (1e-6 eşikli kırpma) ve tohumları (+10000) değiştirir. Bağlı: cekirdek.olay, moduller.isik.donem.
Kullanım: py -I gercek/olay_49.py [--49b] sentetik | yildiz <klasör> <tohum> | matlab
"""
import glob
import json
import os
import sys
import time

import numpy as np

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, KOK)
from cekirdek.olay import bb_moment, bb_uret, kirp, olay_O, sina_olay  # noqa: E402

CIKTI = os.path.join(KOK, "data", "olay")
N_DESEN = None
B49 = "--49b" in sys.argv          # 49b: önyükleme referansı 1e-6, tohumlar +10000
REF = 1e-6 if B49 else None
EK = "_49b" if B49 else ""
KAY = 10000 if B49 else 0


def _n():
    o = json.load(open(os.path.join(KOK, "data", "isik", "ozet.json"), encoding="utf-8"))["ceyrekler"]
    return np.array([r["n"] for r in o])


def seri(tur: str, i: int):
    n = _n()
    tohum = {"sifir": 70000, "tek": 72000, "iki": 73000, "cok": 74000}[tur] + KAY + i
    rng = np.random.default_rng(tohum)
    p0, rho = 10 ** rng.uniform(-4, np.log10(3e-3)), rng.uniform(0, 5e-4)
    k = bb_uret(n, p0, rho, rng)
    olay = []
    if tur == "tek":
        olay = [int(rng.integers(len(n)))]
    elif tur == "iki":
        s = 16 if i < 250 else int(rng.integers(len(n) - 1))
        olay = [s, s + 1]
    elif tur == "cok":
        olay = sorted(int(x) for x in rng.choice(len(n), 3, replace=False))
    for e in olay:
        k[e] = min(n[e], k[e] + int(round(rng.uniform(0.01, 0.04) * n[e])))
    return k, n, olay


def is_(a):
    tur, i = a
    k, n, olay = seri(tur, i)
    b = {"sifir": 71000, "tek": 72500, "iki": 73500, "cok": 74500}[tur] + KAY + i
    s = sina_olay(k, n, np.random.default_rng(b), ref_esik=REF)
    return {"tur": tur, "i": i, "ref": REF, "olay": olay, "p": s["p"], "blok": list(s["blok"]), "O": s["O"],
            "isaret": np.flatnonzero(s["isaret"]).tolist(), "korunum": s["korunum"]}


def _dusuk_oncelik():
    try:
        import ctypes
        ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
    except Exception:
        pass


def sentetik():
    from multiprocessing import Pool
    isler = [("sifir", i) for i in range(1000)] + [(t, i) for t in ("tek", "iki", "cok") for i in range(500)]
    t0 = time.time()
    from araclar.surec import surec_sayisi
    with Pool(surec_sayisi(), initializer=_dusuk_oncelik) as h:
        r = []
        for j, x in enumerate(h.imap_unordered(is_, isler, chunksize=10)):
            assert x["ref"] == REF, "işçi süreç farklı sürümde"
            r.append(x)
            if j % 250 == 0:
                print(j, round(time.time() - t0), flush=True)
    os.makedirs(CIKTI, exist_ok=True)
    json.dump(r, open(os.path.join(CIKTI, f"sentetik_ham{EK}.json"), "w"))
    return kapilar(r)


def kapilar(r):
    g = {t: [x for x in r if x["tur"] == t] for t in ("sifir", "tek", "iki", "cok")}
    sap = lambda L: [x for x in L if x["p"] <= 0.05]  # noqa: E731
    e1 = float(np.mean([x["p"] <= 0.05 for x in g["sifir"]]))
    e1b = float(np.mean([x["p"] <= 0.01 for x in g["sifir"]]))
    t = g["tek"]
    e2s = float(np.mean([x["p"] <= 0.05 for x in t]))
    e2y = float(np.mean([x["blok"][0] <= x["olay"][0] < x["blok"][0] + x["blok"][1] for x in sap(t)]))
    t = g["iki"]
    e3s = float(np.mean([x["p"] <= 0.05 for x in t]))
    e3y = float(np.mean([len(set(range(x["blok"][0], x["blok"][0] + x["blok"][1])) & set(x["olay"])) > 0 for x in sap(t)]))
    t = g["cok"]
    e4s = float(np.mean([x["p"] <= 0.05 for x in t]))
    e4i = float(np.mean([len(set(x["isaret"]) & set(x["olay"])) / 3 for x in t]))
    e4y = float(np.mean([len(set(x["isaret"]) - set(x["olay"])) for x in t]))
    kor = max(x["korunum"] for x in r)
    o = {"E1": {"oran": e1, "oran_001": e1b, "tuttu": e1 <= 0.07 and (not B49 or e1b <= 0.02)},
         "E2": {"saptama": e2s, "yer": e2y, "tuttu": e2s >= 0.8 and e2y >= 0.9},
         "E3": {"saptama": e3s, "yer": e3y, "son_iki_saptama": float(np.mean([x["p"] <= 0.05 for x in g["iki"] if x["i"] < 250])),
                "tuttu": e3s >= 0.8 and e3y >= 0.8},
         "E4": {"saptama": e4s, "isaret_orani": e4i, "yanlis_isaret": e4y,
                "tuttu": e4s >= 0.8 and e4i >= 0.6 and e4y <= 0.5},
         "E5": {"en_buyuk": kor, "tuttu": kor <= 1e-9}}
    json.dump(o, open(os.path.join(CIKTI, f"ozet_sentetik{EK}.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return o


def yildiz(klasor: str, tohum: int) -> dict:
    from moduller.isik.donem import ceyrek_oku, ceyrek_sayim, normalize
    sat = []
    for yol in sorted(glob.glob(os.path.join(klasor, "*_llc.fits"))):
        c = ceyrek_oku(yol)
        k, n = ceyrek_sayim(normalize(c["PDCSAP_FLUX"])[0])
        sat.append({"ceyrek": c["ceyrek"], "modul": c["modul"], "k": k, "n": n,
                    "t0": float(c["TIME"].min()), "t1": float(c["TIME"].max())})
    sat.sort(key=lambda r: r["ceyrek"])
    k, n = np.array([r["k"] for r in sat]), np.array([r["n"] for r in sat])
    s = sina_olay(k, n, np.random.default_rng(tohum), ref_esik=REF)
    q = [r["ceyrek"] for r in sat]
    return {"ceyrekler": sat, "ref": REF, "p": s["p"], "O": s["O"], "blok": [q[s["blok"][0]], s["blok"][1]],
            "isaretli": [q[e] for e in np.flatnonzero(s["isaret"])], "p_tek": s["p_tek"].tolist(),
            "kirpilan": [q[e] for e in np.flatnonzero(s["kirpilan"])], "korunum": s["korunum"]}


def matlab():
    D = os.path.join(KOK, "data", "matlab_olay")
    os.makedirs(D, exist_ok=True)
    sat = []
    for i, tur in enumerate(["sifir", "tek", "iki", "cok", "cok"]):
        k, n, _ = seri(tur, 900 + i)
        o = olay_O(k, n)
        np.savetxt(os.path.join(D, f"seri{i}.csv"), np.c_[k, n], fmt="%d", delimiter=",")
        np.savetxt(os.path.join(D, f"ptek{i}.csv"), o["p_tek"], fmt="%.17g")
        T6 = kirp(k, n, esik=1e-6)
        sat.append([o["O"], o["blok"][0] + 1, o["blok"][1], *bb_moment(k[~T6], n[~T6]), int(T6.sum())])
    np.savetxt(os.path.join(D, "python.csv"), sat, fmt="%.17g", delimiter=",")
    print(D)


if __name__ == "__main__":
    A = [a for a in sys.argv if a != "--49b"]   # sys.argv'ye dokunma: Windows'ta işçi süreçler onu yeniden okur
    if A[1] == "sentetik":
        print(json.dumps(sentetik(), ensure_ascii=False, indent=1))
    elif A[1] == "yildiz":
        o = yildiz(A[2], int(A[3]))
        ad = os.path.basename(os.path.dirname(os.path.abspath(A[2])))
        os.makedirs(CIKTI, exist_ok=True)
        json.dump(o, open(os.path.join(CIKTI, f"yildiz_{ad}{EK}.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(json.dumps({k: v for k, v in o.items() if k != "ceyrekler"}, ensure_ascii=False))
    else:
        matlab()
