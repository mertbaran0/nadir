"""73. dal (ön kayıt docs/superpowers/specs/2026-11-28-bl-cband-onkayit.md): GBT 4–8 GHz Breakthrough Listen
FRB 121102 verisinde motorun kör aktarımı. Büyük dosya (≈ 76 GB, ~11 000 kanal) bir kez indirgenir (motorun kendi doğrusal
adımları: kanal birleştirme ve seyreltme, ortalama) ve bütün dünyalar indirgenmiş float32 dizide taranır; tarama mantığı
gercek.lovell_ag._is ile aynıdır. Bağlı: gercek (lovell, lovell_ag, pencere_lovell, tarama, dunya), moduller.rf.
"""
from __future__ import annotations

import json
import os
import sys

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np


def indirge(yol: str, hedef: str, dilim_s: float = 8.0) -> str:
    """Dosyayı motorun uyarlama kurallarıyla (gercek.pencere_lovell.hazirla: seyreltme, dağılma kuralıyla kanal katı) bir kez
    indirger: hedef/veri.npy (float32, kanal × örnek, kanal 0 en yüksek frekans) ve hedef/geo.json. Kanal birleştirme ve
    seyreltme ortalama olduğundan sıra fark etmez; motorun float64 zinciriyle fark yalnız float32 yuvarlamasıdır."""
    from gercek.lovell import parca_indir
    from gercek.pencere_lovell import hazirla
    from gercek.tarama import seyrelt
    d, geo, u = hazirla(yol)
    sey, kat = u["seyreltme"], u["kanal_kat"]
    n_top = d.n_ornek // sey
    os.makedirs(hedef, exist_ok=True)
    out = np.lib.format.open_memmap(os.path.join(hedef, "veri.npy.yarim"), mode="w+", dtype=np.float32,
                                    shape=(d.n_kanal // kat, n_top))
    adim = max(1, int(round(dilim_s / geo.tsamp_s)))
    for a in range(0, n_top, adim):
        b = min(a + adim, n_top)
        out[:, a:b] = seyrelt(parca_indir(d, a * sey, (b - a) * sey, kat), sey).astype(np.float32)
    out.flush()
    del out
    os.replace(os.path.join(hedef, "veri.npy.yarim"), os.path.join(hedef, "veri.npy"))
    json.dump({"tsamp_s": geo.tsamp_s, "f_mhz": list(geo.f_mhz), "seyreltme": sey, "kanal_kat": kat, "n_ornek": n_top,
               "kaynak": os.path.basename(yol), "baslik": {k: v for k, v in d.baslik.items()}},
              open(os.path.join(hedef, "geo.json"), "w", encoding="utf-8"), indent=1, default=float)
    return hedef


TARAMALAR = [("0011", "49905"), ("0012", "51723"), ("0013", "53535"), ("0014", "55354"), ("0015", "57166"),
             ("0016", "58976"), ("0017", "60787"), ("0018", "62598"), ("0019", "64409"), ("0020", "66219")]
ESIK_DUNYA = tuple(range(9, 17))
DENETIM_DUNYA = (21, 22, 23, 24)


def adres(no: str, kesir: str) -> str:
    """Breakthrough Listen sayfasındaki dosya kalıbı (28 Kasım 2026'da okundu)."""
    return (f"http://blpd0.ssl.berkeley.edu/frb-machine/spliced_guppi_57991_{kesir}_DIAG_FRB121102_{no}"
            f".gpuspec.0001.8.fil")


def tara_is(arg: tuple) -> dict:
    """Colab süreç havuzu için (paket içinde olmalı): (klasör, tarama no, dünya; -1 = ileri) → adaylar (resim float16)."""
    klasor, no, k = arg
    kayit = tara(klasor, None if k == -1 else k)
    return {"no": no, "dunya": k, "aday": [{x: v for x, v in r.items() if x != "X"} for r in kayit],
            "X": np.stack([r["X"] for r in kayit]).astype(np.float16) if kayit else np.zeros((0, 2, 64, 64), np.float16)}


def tara(klasor: str, dunya: int | None) -> list[dict]:
    """İndirgenmiş dizide motor taraması (gercek.lovell_ag._is 'tara' dalının aynısı; giriş zaten indirgenmiş)."""
    from gercek.dunya import permutasyon
    from gercek.lovell_ag import DM_ARALIK, parca_adaylari
    from gercek.tarama import PARCA_S, normallestir, ortusme_ornek
    from moduller.rf.modul import RFGeometri
    g = json.load(open(os.path.join(klasor, "geo.json"), encoding="utf-8"))
    geo = RFGeometri(float(g["tsamp_s"]), tuple(g["f_mhz"]))
    v = np.load(os.path.join(klasor, "veri.npy"), mmap_mode="r")
    kendi = int(round(PARCA_S / geo.tsamp_s))
    ovl = ortusme_ornek(geo, DM_ARALIK)
    n_top = v.shape[1]
    kayit, bas = [], 0
    while bas < n_top:
        n = min(kendi + ovl, n_top - bas)
        if n < 64:
            break
        z, m = normallestir(np.asarray(v[:, bas:bas + n], dtype=np.float64))
        if dunya is not None:
            p = permutasyon(z.shape[0], np.flatnonzero(m), int(dunya), True)
            z, m = z[p], m[p]
        for b, r in parca_adaylari(z, m, geo, 6.0):
            if 0 <= b.t0_ornek < kendi or (bas + kendi >= n_top and b.t0_ornek >= 0):
                kayit.append({"kaynak": "aday", "t_s": round((bas + b.t0_ornek + b.w_ornek / 2) * geo.tsamp_s, 4),
                              "dm": float(b.dm), "w_s": b.w_ornek * geo.tsamp_s, "snr": float(b.snr), "X": r})
        bas += kendi
    return kayit


KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CIKTI = os.path.join(KOK, "data", "bl73")


def _rol(k: int) -> str:
    return "ileri" if k == -1 else ("T" if k in ESIK_DUNYA else ("C" if k in DENETIM_DUNYA else "diger"))


def topla(klasor: str = CIKTI) -> dict:
    """Colab çıktıları (Makale/bl73 → data/bl73) → satırlar (dosya = tarama no) ve ağ puanı pN; süreler (s)."""
    from gercek.ag_numpy import pA
    sat, X, sureler = [], [], {}
    for no, _ in TARAMALAR:
        d = os.path.join(klasor, no)
        if not os.path.isdir(d):
            continue
        g = json.load(open(os.path.join(d, "geo.json"), encoding="utf-8"))
        sureler[no] = g["n_ornek"] * g["tsamp_s"]
        for k in (-1,) + ESIK_DUNYA + DENETIM_DUNYA:
            a = json.load(open(os.path.join(d, f"aday_{k}.json"), encoding="utf-8"))
            x = np.load(os.path.join(d, f"X_{k}.npy"))
            assert len(a) == len(x), (no, k)
            X.append(x)
            sat += [{"dosya": no, "rol": _rol(k), "dunya": k, "kaynak": "aday", "t_s": r["t_s"], "dm": r["dm"],
                     "w_s": r["w_s"], "snr": r["snr"]} for r in a]
    p = pA(np.concatenate(X)) if X else np.zeros(0)
    for r, v in zip(sat, p):
        r["pN"] = float(v)
    return {"satir": sat, "sureler": sureler}


def esik_dondur(klasor: str = CIKTI) -> dict:
    """Ön kayıt: listeyi AÇMADAN eşikler (S ve N; eşik dünyalarında saatte 1, parlak ileri maske) ve kalibrasyon (K1, K2).
    esikler.json yazılır; commit edilip yüklendikten sonra liste açılır."""
    from gercek.f4_standart import maske
    from gercek.standart_72 import yontem
    v = topla(klasor)
    sat, sureler = v["satir"], v["sureler"]
    ar = maske([dict(r, rol=r["rol"]) for r in sat], sureler)
    out = {"sureler_s": sureler, "n_aday": {k: sum(1 for r in sat if r["rol"] == k) for k in ("ileri", "T", "C")}}
    for ad, anahtar in (("S", "snr"), ("N", "pN")):
        rows = [dict(r, puan=r[anahtar]) for r in sat]
        d = yontem(rows, [], sureler, ar)
        out[ad] = {k: v for k, v in d.items() if k not in ("_bul", "bulunan", "n")}
    out["K1"] = "TUTTU" if out["S"]["p_kalibrasyon"] >= 0.01 else "TUTMADI"
    out["K2"] = "TUTTU" if out["N"]["p_kalibrasyon"] >= 0.01 else "TUTMADI"
    with open(os.path.join(klasor, "esikler.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1, default=float)
    return out


KOR_TARAMALAR = TARAMALAR[:2]       # Makale 1 kör testi: ilk iki tarama (zaman sırası; liste görülmeden seçildi)
TOL_KOR = 0.2                       # s; liste zamanının başvuru frekansı bilinmediği için (4–8 GHz'de DM 565 gecikmesi ≈ 0.11 s)
KIMLIK = (540.0, 600.0)


def degerlendir(klasor: str = CIKTI, liste_yol: str | None = None) -> dict:
    """Ön kayıt (73. dal, iki tarama): eşikler dondurulmuş esikler.json'dan; darbe listesi YALNIZ burada okunur.
    A0 hizalama (tek MJD sütunu; taramaya düşen darbelerin en az yarısında ±TOL_KOR içinde herhangi bir ileri aday),
    B1 (S eşiğinde bulunma ≥ 0.25), Y1 (liste dışı, maske dışı, kimlik penceresinde eşik üstü ileri adaylar; T dünyası
    beklentisine göre tek yönlü Poisson), Y2 (aynısı yan bantlarda; Garwood aralıkları örtüşür). sonuc.json yazılır."""
    import csv
    from math import exp, factorial
    from cekirdek.kalibrasyon_denetci import poisson_araligi
    from gercek.dunya_analiz import icinde, maskeli_sure
    from gercek.f4_standart import maske
    E = json.load(open(os.path.join(klasor, "esikler.json"), encoding="utf-8"))
    v = topla(klasor)
    sat, sureler = v["satir"], v["sureler"]
    rows = list(csv.DictReader(open(liste_yol, encoding="utf-8-sig")))
    kol = [k for k in (rows[0] if rows else {}) if "mjd" in k.lower()]
    out = {"esik_S": E["S"]["esik"], "tarama": sorted(sureler), "n_liste_toplam": len(rows)}

    def yaz():
        with open(os.path.join(klasor, "sonuc.json"), "w", encoding="utf-8") as f:
            json.dump(out, f, ensure_ascii=False, indent=1, default=float)
        return out

    if len(kol) != 1:
        out["A0"] = {"karar": "TUTMADI", "neden": f"MJD sütunu bulunamadı ya da birden çok: {kol}"}
        return yaz()
    t0 = {no: float(json.load(open(os.path.join(klasor, no, "geo.json"), encoding="utf-8"))["baslik"]["tstart"])
          for no in sureler}
    bl = []
    for r in rows:
        try:
            m = float(r[kol[0]])
        except (TypeError, ValueError):
            continue
        for no in sureler:
            t = (m - t0[no]) * 86400
            if 0 <= t <= sureler[no]:
                bl.append({"no": no, "t_s": t})
                break
    out["n_liste_taramada"] = len(bl)
    ileri = [r for r in sat if r["rol"] == "ileri"]
    yakin = lambda r, b: r["dosya"] == b["no"] and abs(r["t_s"] - b["t_s"]) <= TOL_KOR + r["w_s"] / 2
    hizali = sum(any(yakin(r, b) for r in ileri) for b in bl)
    out["A0"] = {"sutun": kol[0], "hizali": hizali, "n": len(bl),
                 "karar": "TUTTU" if bl and hizali >= len(bl) / 2 else "TUTMADI"}
    if out["A0"]["karar"] != "TUTTU":
        return yaz()
    esik = E["S"]["esik"]
    bul = [any(yakin(r, b) and r["snr"] >= esik for r in ileri) for b in bl]
    out["B1"] = {"bulunan": int(sum(bul)), "n": len(bl), "oran": sum(bul) / len(bl), "sinir": 0.25,
                 "karar": "TUTTU" if sum(bul) / len(bl) >= 0.25 else "TUTMADI",
                 "darbeler": [dict(b, bulundu=bool(x)) for b, x in zip(bl, bul)]}
    ar = maske(sat, sureler)
    acik = lambda r: not icinde(r["t_s"], ar[r["dosya"]])
    tum = sum(maskeli_sure(s, ar[f]) for f, s in sureler.items()) / 3600
    disi = [r for r in ileri if r["snr"] >= esik and acik(r) and not any(yakin(r, b) for b in bl)]
    T = [r for r in sat if r["rol"] == "T" and acik(r) and r["snr"] >= esik]
    kim = lambda r: KIMLIK[0] <= r["dm"] <= KIMLIK[1]
    k1, kT1 = sum(map(kim, disi)), sum(map(kim, T))
    bek1 = kT1 / len(ESIK_DUNYA)
    p1 = 1.0 - sum(exp(-bek1) * bek1 ** i / factorial(i) for i in range(k1)) if k1 else 1.0
    out["Y1"] = {"ileri": k1, "beklenen": bek1, "P_tek": p1, "adaylar": [r for r in disi if kim(r)],
                 "karar": "FAZLALIK (yalnız hipotez)" if p1 < 0.05 else "FAZLALIK YOK"}
    k2, kT2 = len(disi) - k1, len(T) - kT1
    a, b = (x / tum for x in poisson_araligi(k2))
    c, d = (x / (tum * len(ESIK_DUNYA)) for x in poisson_araligi(kT2))
    out["Y2"] = {"ileri": k2, "T": kT2, "ileri_aralik_sa": [a, b], "T_aralik_sa": [c, d],
                 "karar": "TUTTU" if a <= d and c <= b else "TUTMADI"}
    return yaz()
