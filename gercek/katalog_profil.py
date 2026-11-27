"""45. dal kapı koşucusu (ön kayıt docs/superpowers/specs/2026-11-23-katalog-profil-onkayit.md): K1–K2 eski eşleştirme
kodlarıyla birebir eşitlik, K3 rastlantı eşleşme oranı (Arecibo), K4 köken özetleri ve dosyaların değişmezliği, T1 gerçek
veride üst veri denetimi, T2 bozulmuş örneklerde çelişki yakalama, T3 tanınmayan girdide tahmin etmeme.
Kullanım: python gercek/katalog_profil.py   Çıktı: data/katalog/ozet.json. Bağlı: cekirdek.katalog_bag, cekirdek.tur_profili.
"""
from __future__ import annotations

import glob
import json
import os
import sys
import tempfile

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from cekirdek.katalog_bag import Kayit, bagla, kaynak_dosyadan, kaynak_tablodan, rastlanti  # noqa: E402

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TARAMA = os.path.join(KOK, "data", "gercek", "tarama")
KAT = os.path.join(KOK, "data", "gercek", "katalog", "all_bursts_bary.csv")
CMS = os.path.join(KOK, "data", "parcacik", "indirilen", "MuRun2010B.csv")
LOVELL = os.path.join(KOK, "data", "lovell", "acik", "lovell_000.fil")
CIKTI = os.path.join(KOK, "data", "katalog")
SIGMA_T = 0.025
KAYDIRMA = np.concatenate([np.linspace(1, 100, 100), -np.linspace(1, 100, 100)])


def _arecibo():
    return {os.path.basename(y).split("_")[1]: y
            for y in glob.glob(os.path.join(KOK, "data", "gercek", "acik", "**", "*.fil"), recursive=True)}


def _kat_kaynak():
    return kaynak_dosyadan(KAT, "Aggarwal ve ark. 2021, FRB 121102 darbeleri", "all_bursts_bary.csv",
                           "data/gercek/katalog/all_bursts_bary.csv (yayın künyesi docs/veri altında)", "belgelenmis")


# ---------------------------------------------------------------- K1, K3 (Arecibo)

def k1_k3(kaydirma=KAYDIRMA) -> dict:
    from gercek.katalog import katalog_oku
    from gercek.kiyas import aday_oku, birlestir, eslestir
    from moduller.rf.denetim import fil_bas_oku
    katalog, kaynak = katalog_oku(KAT), _kat_kaynak()
    sure = {}
    for g, y in _arecibo().items():
        h, _, n = fil_bas_oku(y, 0)
        sure[g] = n / int(h["nchans"]) * float(h["tsamp"])
    satir, top_e0, top_gozlenen = [], 0.0, 0
    for f in sorted(glob.glob(os.path.join(TARAMA, "*_ileri.csv"))):
        gun, yontem = os.path.basename(f).split("_", 1)
        yontem = yontem[:-len("_ileri.csv")]
        ad = birlestir(aday_oku(f))
        kat = [d for d in katalog if d.gun == gun]
        sira = {id(a): i for i, a in enumerate(ad)}
        eski = {k: sira[id(a)] for k, a in eslestir(kat, ad).items()}
        A = [Kayit(str(i), {"t": a.t_s}, {}, {"t": SIGMA_T}) for i, a in enumerate(ad)]
        K = [Kayit(d.kimlik, {"t": d.t_s}, {}, {"t": 0.0}) for d in kat]
        s = bagla(A, K, kaynak, konum_k=2.0)
        yeni = {r["katalog"]: int(r["aday"]) for r in s["adaylar"] if r["katalog"] is not None}
        r = rastlanti(A, K, 2.0, "t", (0.0, sure[gun]), kaydirma)
        top_e0 += r["E0"]
        top_gozlenen += len(yeni)
        satir.append({"gun": gun, "yontem": yontem, "n_aday": len(ad), "n_katalog": len(kat), "eslesen": len(yeni),
                      "ayni": yeni == eski, "E0": r["E0"], "kaynak_sha": s["kaynak"]["sha256"]})
        print(gun, yontem, len(ad), len(yeni), "ayni" if yeni == eski else "FARKLI", f"E0={r['E0']:.2f}", flush=True)
    return {"satirlar": satir,
            "K1": {"oran": float(np.mean([x["ayni"] for x in satir])), "n": len(satir)},
            "K3": {"E0_toplam": top_e0, "gozlenen_toplam": top_gozlenen, "oran": top_e0 / max(top_gozlenen, 1)}}


# ---------------------------------------------------------------- K2 (parçacık)

def k2() -> dict:
    from moduller.parcacik import tumsek as T
    with open(os.path.join(KOK, "data", "parcacik", "sonuc", "sonuc.json"), encoding="utf-8") as f:
        esik = float(json.load(f)["kalibrasyon"]["1.0"]["esik"])
    d = T.oku(CMS)
    n = T.histogram(d["M"][T.zit_yuk(d)])
    tum = T.tumsekler(T.tara(n, T.zemin(n)), esik)
    eski = [t["pdg"] for t in T.eslestir(tum)]
    kaynak = kaynak_tablodan(T.PDG, "PDG kütle tablosu (kodda sabit)", "moduller.parcacik.tumsek.PDG", "pdg.lbl.gov",
                             "belgelenmis")
    pdg = [Kayit(a, {"lnm": float(np.log(m))}, {}, {"lnm": 0.0}) for a, m in T.PDG.items()]
    yeni = []
    for i, t in enumerate(tum):                 # eski kural tümsek başına en yakın PDG'dir (bire bir değil)
        s = bagla([Kayit(str(i), {"lnm": float(np.log(t["m"]))}, {}, {"lnm": t["sigma_ln"]})], pdg, kaynak, 2.0)
        yeni.append(s["adaylar"][0]["katalog"] or "BILINMIYOR")
    ayni = [a == b for a, b in zip(eski, yeni)]
    print("K2", list(zip(eski, yeni)), flush=True)
    return {"K2": {"oran": float(np.mean(ayni)) if ayni else None, "n": len(ayni), "eski": eski, "yeni": yeni,
                   "esik": esik, "kaynak_sha": kaynak.sha256}}


# ---------------------------------------------------------------- K4 (köken)

def ozet_al(yollar) -> dict:
    from cekirdek.katalog_bag import kaynak_dosyadan as kd
    return {y: kd(y, "-", "-", "-", "bilinmiyor").sha256 for y in yollar}


# ---------------------------------------------------------------- T1–T3 (tür profili)

def _defter():
    from cekirdek.kayit_defteri import Registry
    from moduller.parcacik.modul import ParcacikModulu
    from moduller.rf.modul import RFModule
    kd = Registry()
    kd.register(RFModule())
    kd.register(ParcacikModulu())
    return kd


def t1() -> dict:
    from cekirdek.tur_profili import profil
    kd = _defter()
    out = {}
    for ad, y in list(_arecibo().items()) + [("lovell_000", LOVELL), ("cms", CMS)]:
        p = profil(kd, y)
        out[ad] = {"tur": p["tur"], "alanlar": {k: v[1] for k, v in p["alanlar"].items()},
                   "denetimler": p.get("denetimler", {})}
        print("T1", ad, p["tur"], out[ad]["alanlar"], flush=True)
    celiski = [a for a, v in out.items() if "celiskili" in v["alanlar"].values() or v["tur"] == "bilinmiyor"]
    return {"T1": {"sonuc": out, "celiskili_ya_da_taninmayan": celiski,
                   "cms_M": out["cms"]["alanlar"].get("M"), "tuttu": not celiski and out["cms"]["alanlar"].get("M") == "dogrulanmis"}}


RF_BOZMA = ("nchans", "tsamp", "sure_s", "frekanslar")
CMS_BOZMA = ("M", "Q", "E")


def _rf_ornek(rng):
    n_c, n_t, ts = 64, int(rng.integers(2000, 6000)), float(rng.uniform(5e-5, 1e-3))
    fch1, foff = float(rng.uniform(400, 2000)), -float(rng.uniform(0.1, 20))
    b = {"nchans": n_c, "tsamp": ts, "sure_s": n_t * ts, "fch1": fch1, "foff": foff,
         "frekanslar": [fch1 + foff * i for i in range(n_c)]}
    return b, rng.standard_normal((n_c, n_t))


def _rf_boz(b, alan, rng):
    b = dict(b)
    if alan == "nchans":
        b["nchans"] = b["nchans"] + int(rng.choice([-3, -2, -1, 1, 2, 3]))
    elif alan == "tsamp":
        b["tsamp"] = b["tsamp"] * float(rng.uniform(1.05, 2.0))
    elif alan == "sure_s":
        b["sure_s"] = b["sure_s"] * float(rng.uniform(1.05, 2.0))
    else:
        b["frekanslar"] = b["frekanslar"][::-1]
    return b


def _cms_boz(d, alan, rng):
    d = dict(d)
    n = d["M"].size
    if alan == "M":
        d["M"] = d["M"] * 1.05
    elif alan == "Q":                              # satırların %1'inde yük 0
        q = d["Q1"].copy()
        q[rng.choice(n, max(n // 100, 1), replace=False)] = 0
        d["Q1"] = q
    else:                                          # müonların %5'inde E = 0.9 |p|
        e = d["E1"].copy()
        i = rng.choice(n, max(n // 20, 1), replace=False)
        e[i] = 0.9 * np.sqrt(d["px1"][i] ** 2 + d["py1"][i] ** 2 + d["pz1"][i] ** 2)
        d["E1"] = e
    return d


def t2() -> dict:
    from moduller.parcacik import tumsek as T
    from moduller.parcacik.denetim import parcacik_denetimleri
    from moduller.rf.denetim import rf_denetimleri
    yakalanan, yanlis, satir = [], [], []
    for i, t in enumerate(range(4500, 4600)):
        rng = np.random.default_rng(t)
        b, x = _rf_ornek(rng)
        alan = RF_BOZMA[i % 4]
        temiz = rf_denetimleri(b, x)
        boz = rf_denetimleri(_rf_boz(b, alan, rng), x)
        yakalanan.append(boz.get(alan, (None,))[0] is False)
        yanlis.append(any(v[0] is False for v in temiz.values()))
        satir.append({"tohum": t, "alan": alan, "yakalandi": yakalanan[-1], "temiz_yanlis": yanlis[-1]})
    tum = T.oku(CMS)
    for i, t in enumerate(range(4600, 4700)):
        rng = np.random.default_rng(t)
        sec = rng.choice(tum["M"].size, 2000, replace=False)
        d = {k: v[sec] for k, v in tum.items()}
        alan = CMS_BOZMA[i % 3]
        temiz = parcacik_denetimleri(d)
        boz = parcacik_denetimleri(_cms_boz(d, alan, rng))
        yakalanan.append(boz[alan][0] is False)
        yanlis.append(any(v[0] is False for v in temiz.values()))
        satir.append({"tohum": t, "alan": alan, "yakalandi": yakalanan[-1], "temiz_yanlis": yanlis[-1]})
    y, f = float(np.mean(yakalanan)), float(np.mean(yanlis))
    print("T2", y, f, flush=True)
    return {"T2": {"yakalama": y, "temiz_yanlis": f, "tuttu": y >= 0.95 and f <= 0.05, "satirlar": satir}}


def t3() -> dict:
    from cekirdek.tur_profili import profil
    kd = _defter()
    sonuc = []
    with tempfile.TemporaryDirectory() as d:
        for i, t in enumerate(range(4700, 4750)):
            rng = np.random.default_rng(t)
            tur = i % 4
            if tur == 0:
                y = os.path.join(d, f"{t}.npy")
                np.save(y, rng.standard_normal((3, 4, 5)))
            elif tur == 1:
                y = os.path.join(d, f"{t}.csv")
                with open(y, "w") as f:
                    f.write("Run,Event,E1,px1\n" + "\n".join(",".join(str(v) for v in rng.integers(0, 9, 4))
                                                            for _ in range(20)))
            elif tur == 2:
                y = os.path.join(d, f"{t}{rng.choice(['.fil', '.csv'])}")
                open(y, "wb").close()
            else:
                y = os.path.join(d, f"{t}.fil")
                with open(y, "wb") as f:
                    f.write(rng.integers(0, 256, 2048).astype(np.uint8).tobytes())
            p = profil(kd, y)
            sonuc.append(p["tur"] == "bilinmiyor" and p["modul"] is None)
    o = float(np.mean(sonuc))
    print("T3", o, flush=True)
    return {"T3": {"oran": o, "tuttu": o == 1.0}}


def calistir() -> dict:
    yollar = [KAT, CMS, LOVELL] + list(_arecibo().values())
    once = ozet_al(yollar)
    o = {}
    o.update(t3())
    o.update(t2())
    o.update(k2())
    o.update(t1())
    o.update(k1_k3())
    sonra = ozet_al(yollar)
    kat_sha = _kat_kaynak().sha256
    sha_ok = all(x["kaynak_sha"] == once[KAT] for x in o["satirlar"]) and kat_sha == once[KAT]
    o["K4"] = {"degismedi": once == sonra, "katalog_sha_esit": sha_ok, "tuttu": once == sonra and sha_ok,
               "ozetler": once}
    o["K1"]["tuttu"] = o["K1"]["oran"] == 1.0
    o["K2"]["tuttu"] = o["K2"]["oran"] == 1.0
    o["K3"]["tuttu"] = o["K3"]["oran"] <= 0.05
    os.makedirs(CIKTI, exist_ok=True)
    with open(os.path.join(CIKTI, "ozet.json"), "w", encoding="utf-8") as f:
        json.dump(o, f, ensure_ascii=False, indent=1, default=str)
    return o


if __name__ == "__main__":
    o = calistir()
    print(json.dumps({k: {a: b for a, b in v.items() if a not in ("satirlar", "sonuc", "ozetler")}
                      for k, v in o.items() if isinstance(v, dict)}, ensure_ascii=False, indent=1, default=str))
