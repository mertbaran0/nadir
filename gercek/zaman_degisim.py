"""47a çok dönemli değişim deneyi (ön kayıt docs/superpowers/specs/2026-11-24-zaman-degisim-onkayit.md): özellik düzeyi
sentetik kampanyalar (Z1–Z4, Z6), gerçek Lovell dönem serileri ve enjeksiyon (Z5), betimleyiciler. Çıktı data/zaman/.
Kullanım: python gercek/zaman_degisim.py [ozellik|kapilar]. Bağlı: cekirdek.zaman_degisim, moduller.rf.donem.
"""
from __future__ import annotations

import json
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from cekirdek.zaman_degisim import P0, bh, bicim, perm_sayisi, sina  # noqa: E402

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CIKTI = os.path.join(KOK, "data", "zaman")
LOVELL = os.path.join(KOK, "data", "lovell", "acik")
# Lovell R1'de MJD başına dosya sayısı (eslesme.json'dan; yalnız desen)
NDOSYA = np.array([1, 1, 2, 1, 1, 1, 1, 1, 1, 2, 2, 1, 1, 2, 2, 2, 1, 1, 2, 5])
E = len(NDOSYA)
Q = 0.10
SE_TABAN = 1e-6
TAU, OFS, OZET = "dl", 0, "ozet.json"   # 48: "ic", 6000, "ozet_ic.json"
# 48b (ön kayıt 2026-11-25-seviye-48b): seviye se nicemleme tabanı + permütasyon çözünürlüğü kuralı (yalnız gerçek veri)
OZELLIK, NICEM, PERM_KURAL = "lovell_ozellik.json", False, False
TURLER = ["kaybolan", "beliren", "seviye", "gecici", "suruklenme"]


# ---------------------------------------------------------------- sentetik üreteç
def nesne(rng, doluluk: bool, tur: str | None = None) -> dict:
    s, tau = rng.uniform(0.05, 0.15), rng.uniform(0.0, 0.10)
    se = s / np.sqrt(NDOSYA)
    D = 3 * np.sqrt(tau ** 2 + s ** 2 / NDOSYA.mean())
    t = np.arange(E)
    c = None
    if doluluk:
        mu = np.full(E, rng.uniform(0.05, 0.30) if rng.random() < 0.4 else 0.0)
    else:
        mu = np.full(E, rng.normal())
    if tur in ("kaybolan", "beliren", "seviye"):
        c = int(rng.integers(3, 18))
    if tur == "kaybolan":
        mu = np.where(t < c, max(rng.uniform(0.05, 0.30), D), 0.0)
    elif tur == "beliren":
        mu = np.where(t < c, 0.0, max(D, 0.05))
    elif tur == "seviye":
        mu = mu + np.where(t < c, 0.0, rng.choice([-1, 1]) * D)
    elif tur == "gecici":
        L = int(rng.integers(2, 7))
        a = int(rng.integers(1, E - L))
        mu = mu + np.where((t >= a) & (t < a + L), rng.choice([-1, 1]) * D, 0.0)
    elif tur == "suruklenme":
        mu = mu + rng.choice([-1, 1]) * 2 * D * (t / (E - 1) - 0.5)
    elif tur == "yuruyus":                              # sınama dışı tür (betimleyici)
        mu = mu + np.cumsum(rng.normal(0, D / 2, E))
    y = mu + rng.normal(0, tau, E) + rng.normal(0, se)
    if doluluk:
        y = np.clip(y, 0, None)
    return {"y": y, "se": se, "doluluk": doluluk, "tur": tur, "donem": c}


def kampanya(rng, degisim: bool) -> list[dict]:
    ns = [nesne(rng, i < 50) for i in range(100)]
    if degisim:
        dol = rng.permutation(50)[:4]
        sev = 50 + rng.permutation(50)[:6]
        yer = {int(dol[0]): "kaybolan", int(dol[1]): "kaybolan", int(dol[2]): "beliren", int(dol[3]): "beliren",
               int(sev[0]): "seviye", int(sev[1]): "seviye", int(sev[2]): "gecici", int(sev[3]): "gecici",
               int(sev[4]): "suruklenme", int(sev[5]): "suruklenme"}
        for j, tur in yer.items():
            ns[j] = nesne(rng, j < 50, tur)
    return ns


def degerlendir(ns: list[dict], rng) -> list[dict]:
    out = []
    for n in ns:
        se = np.maximum(n["se"], SE_TABAN)
        out.append({**sina(n["y"], se, rng, tau=TAU), "n": n})
    red = bh([o["p"] for o in out], Q)
    for o, r in zip(out, red):
        o["red"] = bool(r)
        if r:
            b = bicim(o["n"]["y"], np.maximum(o["n"]["se"], SE_TABAN), o["tau2"], o["n"]["doluluk"])
            o["sinif"], o["korunum"] = b["sinif"], b["korunum"]
    return out


def sentetik() -> dict:
    t0 = time.time()
    z1 = []
    kor = []
    for b in range(200):
        r = degerlendir(kampanya(np.random.default_rng(OFS + 51000 + b), False), np.random.default_rng(OFS + 61000 + b))
        z1.append(any(o["red"] for o in r))
        kor += [o["korunum"] for o in r if o["red"]]
    print("Z1", np.mean(z1), round(time.time() - t0), flush=True)
    fdp, tespit, donem, sinif, karisik = [], {t: [] for t in TURLER}, [], [], []
    for b in range(200):
        r = degerlendir(kampanya(np.random.default_rng(OFS + 51300 + b), True), np.random.default_rng(OFS + 61300 + b))
        nred = sum(o["red"] for o in r)
        yanlis = sum(o["red"] and o["n"]["tur"] is None for o in r)
        fdp.append(yanlis / nred if nred else 0.0)
        kor += [o["korunum"] for o in r if o["red"]]
        for o in r:
            tur = o["n"]["tur"]
            if tur is None:
                continue
            tespit[tur].append(o["red"])
            if o["red"]:
                sinif.append(o["sinif"] == tur)
                karisik.append((tur, o["sinif"]))
                if tur in ("kaybolan", "beliren", "seviye"):
                    donem.append(abs(o["donem"] - o["n"]["donem"]) <= 1)
    print("Z2-4", round(time.time() - t0), flush=True)
    basamak_guc = float(np.mean(sum((tespit[t] for t in ("kaybolan", "beliren", "seviye")), [])))
    # betimleyici: rastgele yürüyüş
    yy = []
    for i in range(200):
        n = nesne(np.random.default_rng(OFS + 51700 + i), False, "yuruyus")
        o = sina(n["y"], n["se"], np.random.default_rng(OFS + 61700 + i), tau=TAU)
        if o["p"] <= 0.01:
            yy.append(bicim(n["y"], n["se"], o["tau2"], False)["sinif"])
    mat = {t: {s: sum(1 for a, b in karisik if a == t and b == s) for s in TURLER + ["bilinmiyor"]} for t in TURLER}
    return {
        "Z1": {"oran": float(np.mean(z1)), "tuttu": float(np.mean(z1)) <= 0.13},
        "Z2": {"fdr": float(np.mean(fdp)), "tuttu": float(np.mean(fdp)) <= 0.12},
        "Z3": {"guc_basamak": basamak_guc, "donem_dogru": float(np.mean(donem)),
               "tur_guc": {t: float(np.mean(v)) for t, v in tespit.items()},
               "tuttu": basamak_guc >= 0.8 and float(np.mean(donem)) >= 0.8},
        "Z4": {"dogru": float(np.mean(sinif)), "n": len(sinif), "karisiklik": mat, "tuttu": float(np.mean(sinif)) >= 0.8},
        "korunum_sentetik": float(max(kor)) if kor else 0.0,
        "betimleyici_yuruyus": {"n_p_le_0.01": len(yy), "siniflar": {s: yy.count(s) for s in set(yy)}},
    }


# ---------------------------------------------------------------- gerçek Lovell
def ozellik() -> dict:
    from moduller.rf.donem import donem_birlestir, dosya_ozellik, fil_oku
    with open(os.path.join(LOVELL, "eslesme.json"), encoding="utf-8") as f:
        es = json.load(f)
    # ortak frekans aralığı: tüm dosyalarda fch1 ve foff aynı, kanal sayısı 800 ya da 672 → ilk min(nchans) kanal
    xs = {e["yol"]: fil_oku(os.path.join(LOVELL, e["yol"])) for e in es}
    nc = min(x.shape[0] for x in xs.values())
    dosya = {}
    for e in es:
        t0 = time.time()
        o = dosya_ozellik(xs[e["yol"]][:nc], niceleme=NICEM)
        dosya[e["yol"]] = {k: v.tolist() for k, v in o.items()} | {"mjd": e["ozgun_ad"][:5], "ad": e["ozgun_ad"]}
        print(e["yol"], round(time.time() - t0, 1), flush=True)
    mjd = sorted({d["mjd"] for d in dosya.values()})
    seri = {}
    for olc in ("doluluk", "seviye"):
        Y, S = [], []
        for m in mjd:
            ds = [d for d in dosya.values() if d["mjd"] == m]
            y, s = donem_birlestir([d[olc] for d in ds], [d[olc + "_se"] for d in ds])
            Y.append(y)
            S.append(s)
        seri[olc] = {"y": np.array(Y).T.tolist(), "se": np.array(S).T.tolist()}
    o = {"mjd": mjd, "dosya": dosya, "seri": seri, "ortak_kanal": nc,
         "kanal_sayilari": {e["yol"]: int(xs[e["yol"]].shape[0]) for e in es}}
    os.makedirs(CIKTI, exist_ok=True)
    with open(os.path.join(CIKTI, OZELLIK), "w", encoding="utf-8") as f:
        json.dump(o, f)
    return o


def gercek() -> dict:
    with open(os.path.join(CIKTI, OZELLIK), encoding="utf-8") as f:
        oz = json.load(f)
    nesneler = []
    for olc in ("doluluk", "seviye"):
        for j, (y, se) in enumerate(zip(oz["seri"][olc]["y"], oz["seri"][olc]["se"])):
            nesneler.append({"y": np.array(y), "se": np.maximum(np.array(se), SE_TABAN), "doluluk": olc == "doluluk",
                             "olcu": olc, "bant": j})
    B = perm_sayisi(len(nesneler), Q) if PERM_KURAL else 999
    sonuc = [sina(n["y"], n["se"], np.random.default_rng(OFS + 53000 + j), n_perm=B, tau=TAU) for j, n in enumerate(nesneler)]
    p = np.array([s["p"] for s in sonuc])
    red = bh(p, Q)
    bulunan, kor = [], []
    for j in np.nonzero(red)[0]:
        n, s = nesneler[j], sonuc[j]
        b = bicim(n["y"], n["se"], s["tau2"], n["doluluk"])
        kor.append(b["korunum"])
        bulunan.append({"olcu": n["olcu"], "bant": n["bant"], "p": s["p"], "sinif": b["sinif"],
                        "donem_mjd": oz["mjd"][b["donem"]] if "donem" in b else None,
                        "aralik_mjd": [oz["mjd"][b["aralik"][0]], oz["mjd"][min(b["aralik"][1], E - 1)]] if "aralik" in b else None})
    # Z5 enjeksiyon
    temiz = [j for j, n in enumerate(nesneler) if n["doluluk"] and np.all(n["y"] < P0)]
    sev = [j for j, n in enumerate(nesneler) if not n["doluluk"]]
    z5 = {"beliren": {"tespit": [], "sinif": []}, "seviye": {"tespit": [], "sinif": []}}
    for i in range(100):
        rng = np.random.default_rng(OFS + 52000 + i)
        c = int(rng.integers(3, 18))
        for tur, havuz in (("beliren", temiz), ("seviye", sev)):
            j = int(rng.choice(havuz))
            n = nesneler[j]
            y = n["y"].copy()
            if tur == "beliren":
                D = max(3 * float(np.std(y, ddof=1)), 0.05)
            else:
                D = 3 * float(np.sqrt(sonuc[j]["tau2"] + np.mean(n["se"] ** 2)))
            y[c:] += D
            s = sina(y, n["se"], np.random.default_rng(OFS + 54000 + i), n_perm=B, tau=TAU)
            z5[tur].setdefault("D", []).append(D)
            pp = p.copy()
            pp[j] = s["p"]
            r = bool(bh(pp, Q)[j])
            z5[tur]["tespit"].append(r)
            if r:
                b = bicim(y, n["se"], s["tau2"], n["doluluk"])
                z5[tur]["sinif"].append(b["sinif"] == tur)
                kor.append(b["korunum"])
    z5o = {t: {"tespit": float(np.mean(v["tespit"])), "sinif": float(np.mean(v["sinif"])) if v["sinif"] else 0.0,
               "D_medyan": float(np.median(v["D"]))} for t, v in z5.items()}
    # betimleyici: Lovell darbe listesi dönem başına
    darbe = {}
    try:
        from gercek.lovell import liste_oku
        from gercek.lovell_deney import LISTE
        ad = {d["ad"]: d["mjd"] for d in oz["dosya"].values()}
        for b_ in liste_oku(LISTE):
            if b_["dosya"] in ad:
                darbe[ad[b_["dosya"]]] = darbe.get(ad[b_["dosya"]], 0) + 1
    except Exception as e:  # betimleyici; kapı değil
        darbe = {"hata": str(e)}
    return {"n_sinama": len(nesneler), "n_perm": B, "n_red": int(red.sum()), "bulunan": bulunan, "n_temiz_doluluk": len(temiz),
            "Z5": {**z5o, "tuttu": all(v["tespit"] >= 0.8 and v["sinif"] >= 0.8 for v in z5o.values())},
            "korunum_gercek": float(max(kor)) if kor else 0.0, "darbe_donem": darbe,
            "dosya_sayisi_mjd": {m: sum(d["mjd"] == m for d in oz["dosya"].values()) for m in oz["mjd"]}}


def kapilar() -> dict:
    o = sentetik()
    o.update(gercek())
    k = max(o["korunum_sentetik"], o["korunum_gercek"])
    o["Z6"] = {"en_buyuk": k, "tuttu": k <= 1e-9}
    with open(os.path.join(CIKTI, OZET), "w", encoding="utf-8") as f:
        json.dump(o, f, ensure_ascii=False, indent=1, default=float)
    return o


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[2] == "ic":
        TAU, OFS, OZET = "ic", 6000, "ozet_ic.json"
    if len(sys.argv) > 2 and sys.argv[2] == "48b":
        TAU, OFS, OZET = "ic", 40000, "ozet_48b.json"
        OZELLIK, NICEM, PERM_KURAL = "lovell_ozellik_48b.json", True, True
    if sys.argv[1] == "ozellik":
        ozellik()
    elif len(sys.argv) > 2 and sys.argv[2] == "48b":     # 48b: yalnız gerçek Lovell (H1–H3); sentetik kampanyalar değişmez
        o = gercek()
        o["H"] = {"H1": {**o["Z5"]["seviye"], "tuttu": o["Z5"]["seviye"]["tespit"] >= 0.8 and o["Z5"]["seviye"]["sinif"] >= 0.8},
                  "H2": {**o["Z5"]["beliren"], "tuttu": o["Z5"]["beliren"]["tespit"] >= 0.8 and o["Z5"]["beliren"]["sinif"] >= 0.8},
                  "H3": {"en_buyuk": o["korunum_gercek"], "tuttu": o["korunum_gercek"] <= 1e-9}}
        with open(os.path.join(CIKTI, OZET), "w", encoding="utf-8") as f:
            json.dump(o, f, ensure_ascii=False, indent=1, default=float)
        print(json.dumps({k: o[k] for k in ("H", "n_perm", "n_red", "bulunan")}, ensure_ascii=False, indent=1, default=float))
    else:
        o = kapilar()
        print(json.dumps({k: v for k, v in o.items() if k.startswith("Z")}, ensure_ascii=False, indent=1, default=float))
