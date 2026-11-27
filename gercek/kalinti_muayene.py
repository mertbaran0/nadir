"""42. dal — kalıntı muayenesi hattı (tasarım docs/superpowers/specs/2026-11-19-kalinti-muayenesi-design.md): olay haritası
(gözlemin kendi tabanına göre) + "hasta mı" haritası (sıfır dünyalara göre, Fisher + deneysel p) → BH'li bölgeler → bölge
tahlilleri ve dönüşüm parmak izi (sıfır dünya bölgeleriyle kalibre) → ayırıcı tanı → muayene kartı. Olabilirlik tabloları
eklenmiş türlerden sayılır (eğitim yok). M1–M4 sentetik, M5 gerçek (Lovell) sınamaları.
Bağlı: cekirdek.kalinti_muayene, moduller.rf.kalinti_karo, gercek.bilinmeyen_tur, gercek.dunya.
"""
from __future__ import annotations

import json
import os
import sys
from collections import Counter

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import time

import numpy as np

from cekirdek.kalinti_muayene import bh, bolgeler, bulgu_sinifi, desen_tablosu, deneysel_p, fisher_p, teshis
from moduller.rf.kalinti_karo import bolge_olc, donustur, karo_istatistikleri

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CIKTI = os.path.join(KOK, "data", "kalinti")
KITAPLIK = {"bilinen": "H-darbe", "dizi": "H-periyodik", "dar_ton": "H-dar-bant", "anlik_genis": "H-anlik-genis",
            "trombon": "H-civilti", "ton": "H-civilti"}
KOR_TUR = "ters"                                   # kitaplıkta yok (M4)
DONUSUMLER = ("R", "F", "C", "Z")
KODLAR = {"korundu": "k", "bozuldu": "b", "belirsiz": "?"}
DESENLER = ["".join(x) for x in np.array(np.meshgrid(*[list("kb?")] * 4, indexing="ij")).reshape(4, -1).T]
SONUCLAR = {"desen": DESENLER, "dm_isareti": ["pozitif", "sifir", "negatif"], "yayilim": ["dar", "genis"],
            "sure": ["anlik", "surekli"], "periyodik": ["var", "yok"]}
BLOK_S, N_ALT, Q = 1.0, 8, 0.05


# ---------------------------------------------------------------- sentetik alet (M1–M4 arka planı)

def sentetik_geo():
    from moduller.rf.modul import RFGeometri
    return RFGeometri(6.5536e-4, tuple(1774.53125 - 12.5 * np.arange(64)))


def sentetik_arka_plan(sure_s: float, tohum: int, geo=None) -> tuple[np.ndarray, np.ndarray]:
    """Alet benzeri arka plan: kanal başına farklı gürültü düzeyi, 3 dar bant parazit tonu (aralıklı), 4 geniş bant anlık
    sıçrama, yavaş taban kayması; 4 ölü kanal. Gökyüzü sinyali yok."""
    geo = geo or sentetik_geo()
    rng = np.random.default_rng(tohum)
    C, n = len(geo.f), int(round(sure_s / geo.tsamp_s))
    m = np.ones(C, bool)
    m[rng.choice(C, 4, replace=False)] = False
    x = rng.normal(size=(C, n)) * rng.uniform(0.8, 1.25, C)[:, None]
    t = np.arange(n)
    x += 0.15 * np.sin(2 * np.pi * t / n * rng.uniform(0.5, 2))[None, :]
    for _ in range(3):
        c, a, b = rng.integers(0, C), rng.integers(0, n // 2), rng.integers(n // 8, n // 3)
        x[c, a:a + b] += rng.uniform(0.6, 1.2)
    for _ in range(4):
        a = rng.integers(0, n - 4)
        x[:, a:a + 3] += rng.uniform(1.0, 2.0)
    x[~m] = 0.0
    return x, m


def dunyalar(x, m, n: int, bas: int = 5):
    """C ailesi: kanal blok permütasyonları (gercek.dunya, dünya kimlikleri bas … bas+n−1)."""
    from gercek.dunya import permutasyon
    aktif = np.flatnonzero(m)
    out = []
    for k in range(bas, bas + n):
        p = permutasyon(x.shape[0], aktif, k, True)
        out.append((x[p], m[p]))
    return out


# ---------------------------------------------------------------- haritalar ve genel test

def _karo_p(degerler: np.ndarray, havuz: np.ndarray) -> np.ndarray:
    """(nt, nb, 4) değerler için alt bant ve istatistik başına havuzlanmış sıfır dünya dağılımından deneysel p'ler,
    Fisher ile birleşik (nt, nb)."""
    nt, nb, ns = degerler.shape
    p = np.ones((nt, nb, ns))
    for b in range(nb):
        for s in range(ns):
            h = np.sort(havuz[:, b, s])
            p[:, b, s] = (1 + h.size - np.searchsorted(h, degerler[:, b, s], "left")) / (1 + h.size)
    return np.array([[fisher_p(p[i, b]) for b in range(nb)] for i in range(nt)])


def _karo_p_kendi(degerler: np.ndarray) -> np.ndarray:
    """Olay haritası: alt bant ve istatistik başına, aynı alt banttaki karoların medyan ve MAD'ine göre sağlam z → tek
    yönlü normal p; Fisher ile birleşik. (Kendi tabanına göre; az karoda deneysel p çok kaba kaldığı için parametrik.)"""
    from scipy.special import erfc
    med = np.median(degerler, 0, keepdims=True)
    mad = 1.4826 * np.median(np.abs(degerler - med), 0, keepdims=True)
    z = (degerler - med) / np.where(mad > 0, mad, 1.0)
    p = 0.5 * erfc(z / np.sqrt(2))
    nt, nb, _ = degerler.shape
    return np.array([[fisher_p(p[i, b]) for b in range(nb)] for i in range(nt)])


def haritalar(x, m, geo, null_xs) -> dict:
    """Olay haritası (kendi tabanı: aynı alt banttaki diğer karolar) ve "hasta mı" haritası (sıfır dünyalar)."""
    s = karo_istatistikleri(x, m, geo, BLOK_S, N_ALT)
    ns = [karo_istatistikleri(y, my, geo, BLOK_S, N_ALT) for y, my in null_xs]
    havuz = np.concatenate(ns, 0) if ns else s
    hasta = _karo_p(s, havuz)
    olay = _karo_p_kendi(s)
    # genel test: en küçük karo p'si; sıfır dağılımı her sıfır dünyanın (diğerlerine göre) en küçük p'si
    null_min = []
    for i, n_ in enumerate(ns):
        diger = np.concatenate([ns[j] for j in range(len(ns)) if j != i], 0) if len(ns) > 1 else n_
        null_min.append(float(_karo_p(n_, diger).min()))
    genel = deneysel_p(-float(hasta.min()), -np.array(null_min)) if null_min else 1.0
    return {"istatistik": s, "hasta_p": hasta, "olay_p": olay, "genel_p": genel, "null_min": null_min}


def _blok(x, bolge, geo, pay_s: float = 0.25):
    L = int(round(BLOK_S / geo.tsamp_s))
    ts = [i for i, _ in bolge]
    a = max(int((min(ts) * BLOK_S - pay_s) / geo.tsamp_s), 0)
    b = min(int(((max(ts) + 1) * BLOK_S + pay_s) / geo.tsamp_s), x.shape[1])
    return x[:, a:b], (a, b)


# ---------------------------------------------------------------- tahliller, parmak izi, bulgular

def tahlil(x, m, geo) -> dict:
    """Bölge ölçümü ve dört dönüşüm sonrası oranlar (R, F, C: Y üzerinde; Z: acf üzerinde)."""
    o = bolge_olc(x, m, geo)
    oran = {}
    for d in DONUSUMLER:
        y = donustur(x, d)
        my = m[::-1] if d == "F" else (donustur(m[:, None], "C")[:, 0] if d == "C" else m)
        o2 = bolge_olc(y, my, geo)
        oran[d] = (o2["acf"] / o["acf"] if o["acf"] > 1e-9 else float("nan")) if d == "Z" else (o2["Y"] / o["Y"] if o["Y"] > 0 else float("nan"))
    return {"olcum": o, "oran": oran}


def bulgular(t: dict, null_ref: dict) -> dict:
    """Tahlili, sıfır dünya bölgelerinin oran ve acf dağılımlarıyla bulguya çevirir."""
    desen = "".join(KODLAR[bulgu_sinifi(t["oran"][d], null_ref["oran"][d])] for d in DONUSUMLER)
    o = t["olcum"]
    return {"desen": desen, "dm_isareti": o["dm_isareti"], "yayilim": o["yayilim"], "sure": o["sure"],
            "periyodik": "var" if o["acf"] > np.percentile(null_ref["acf"], 95) else "yok"}


def null_referans(null_xs, geo, k: int = 20) -> dict:
    """Sıfır dünyalarda, gerçek veriyle aynı seçim kuralıyla (olay haritasında en küçük p'li karolar) seçilen k bölge."""
    adaylar = []
    for y, my in null_xs:
        s = karo_istatistikleri(y, my, geo, BLOK_S, N_ALT)
        p = _karo_p_kendi(s)
        for i, b in zip(*np.unravel_index(np.argsort(p, axis=None)[:3], p.shape)):
            adaylar.append((float(p[i, b]), y, my, [(int(i), int(b))]))
    adaylar.sort(key=lambda a: a[0])
    ref = {"oran": {d: [] for d in DONUSUMLER}, "acf": [], "tahliller": []}
    for _, y, my, bol in adaylar[:k]:
        t = tahlil(_blok(y, bol, geo)[0], my, geo)
        ref["tahliller"].append(t)
        ref["acf"].append(t["olcum"]["acf"])
        for d in DONUSUMLER:
            ref["oran"][d].append(t["oran"][d])
    return ref


# ---------------------------------------------------------------- olabilirlik tabloları (eklemelerden sayım)

def ekle(x, m, geo, tur: str, snr: float, merkez: int, tohum: int) -> np.ndarray:
    from gercek.bilinmeyen_tur import desen
    return x + desen(tur, x.shape, geo, m, merkez, snr, tohum=tohum)


def enjeksiyon_bulgulari(tur: str, n: int, tohum: int, null_ref: dict, geo=None, snr=(20.0, 80.0),
                         arka_plan=None) -> list[dict]:
    """arka_plan(rng) → (x, m): eklemenin yapılacağı alet arka planı (varsayılan: sentetik alet, 3 s)."""
    geo = geo or sentetik_geo()
    rng = np.random.default_rng(tohum)
    arka_plan = arka_plan or (lambda g: sentetik_arka_plan(3.0, int(g.integers(1 << 30)), geo))
    out = []
    for i in range(n):
        x, m = arka_plan(rng)
        s = float(np.exp(rng.uniform(np.log(snr[0]), np.log(snr[1]))))
        y = ekle(x, m, geo, tur, s, x.shape[1] // 2, int(rng.integers(1 << 30)))
        a = x.shape[1] // 2 - int(0.75 / geo.tsamp_s)
        b = x.shape[1] // 2 + int(0.75 / geo.tsamp_s)
        out.append(bulgular(tahlil(y[:, a:b], m, geo), null_ref))
    return out


def tablo_kur(null_ref: dict, n_her: int = 30, tohum: int = 4242, geo=None, arka_plan=None) -> dict:
    """Kitaplıktaki her tür için eklemelerden, H-gurultu için sıfır dünya bölgelerinden sayılan olabilirlik tabloları."""
    sayim = {test: {} for test in SONUCLAR}
    for i, (tur, H) in enumerate(KITAPLIK.items()):
        print(f"[tablo] {tur} ({i + 1}/{len(KITAPLIK)}) {time.strftime('%H:%M:%S')}", flush=True)
        for b in enjeksiyon_bulgulari(tur, n_her, tohum + i, null_ref, geo, arka_plan=arka_plan):
            for test, v in b.items():
                sayim[test].setdefault(H, Counter())[v] += 1
    for t in null_ref["tahliller"]:
        b = bulgular(t, null_ref)
        for test, v in b.items():
            sayim[test].setdefault("H-gurultu", Counter())[v] += 1
    return {test: desen_tablosu(c, SONUCLAR[test]) for test, c in sayim.items()}


# ---------------------------------------------------------------- muayene kartı

def muayene(x, m, geo, null_xs, tablolar, null_ref, azami_bolge: int = 10) -> dict:
    h = haritalar(x, m, geo, null_xs)
    olay_bolge = bolgeler(bh(h["olay_p"], Q))
    hasta_maske = bh(h["hasta_p"], Q)
    kart = {"genel_p": h["genel_p"], "hasta_mi": bool(h["genel_p"] < 0.05), "n_olay_bolgesi": len(olay_bolge),
            "n_hasta_karo": int(hasta_maske.sum()), "bolgeler": [],
            "uyari": "Teşhis bir hipotezdir; bulgu değildir. Olasılıklar sıfır dünyalar ve eklenmiş türlerle kalibre."}
    sira = sorted(olay_bolge, key=lambda b: min(h["olay_p"][i, j] for i, j in b))[:azami_bolge]
    for b in sira:
        blok, (a, z) = _blok(x, b, geo)
        t = tahlil(blok, m, geo)
        bl = bulgular(t, null_ref)
        kart["bolgeler"].append({"zaman_s": (a * geo.tsamp_s, z * geo.tsamp_s), "alt_bantlar": sorted({j for _, j in b}),
                                 "olay_p": float(min(h["olay_p"][i, j] for i, j in b)),
                                 "hasta_p": float(min(h["hasta_p"][i, j] for i, j in b)),
                                 "aletle_aciklanir": not any(hasta_maske[i, j] for i, j in b),
                                 "olcum": t["olcum"], "oran": t["oran"], "bulgular": bl, "teshis": teshis(bl, tablolar)})
    return kart


# ---------------------------------------------------------------- sınamalar (ön kayıtlı; M5 betimleyici)

def _json(o):
    if isinstance(o, dict):
        return {str(k): _json(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [_json(v) for v in o]
    if isinstance(o, (np.floating, np.integer, np.bool_)):
        return o.item()
    if isinstance(o, np.ndarray):
        return o.tolist()
    return o


def hazirlik(tohum: int = 42, n_dunya: int = 40) -> tuple:
    geo = sentetik_geo()
    x, m = sentetik_arka_plan(16.0, tohum, geo)
    null_xs = dunyalar(x, m, n_dunya)
    ref = null_referans(null_xs, geo)
    return geo, null_xs, ref


def m1(tekrar: int = 20, n_dunya: int = 40) -> dict:
    """Sıfıra karşı sıfır: bir dünya "veri" yerine konur; genel p düzgün mü, hasta karo çıkma oranı ≤ q mu."""
    from cekirdek.kalibrasyon_denetci import ks_iki_ornek
    geo = sentetik_geo()
    pler, herhangi = [], 0
    for r in range(tekrar):
        x, m = sentetik_arka_plan(16.0, 1000 + r, geo)
        dun = dunyalar(x, m, n_dunya + 1, bas=4)
        veri, nul = dun[0], dun[1:]
        h = haritalar(veri[0], veri[1], geo, nul)
        pler.append(h["genel_p"])
        herhangi += int(bh(h["hasta_p"], Q).any())
    u = np.random.default_rng(0).uniform(size=20000) * (n_dunya + 1)
    u = np.ceil(u) / (n_dunya + 1)                     # deneysel p'nin ayrık düzgün dağılımı
    return {"genel_p": pler, "ks_p": ks_iki_ornek(np.array(pler), u), "herhangi_hasta": herhangi, "tekrar": tekrar}


def m2_m3_m4(tablolar, ref, geo, n: int = 20, snr: float = 30.0, tohum: int = 777, n_dunya: int = 40) -> dict:
    out = {}
    rng = np.random.default_rng(tohum)
    for tur in list(KITAPLIK) + [KOR_TUR]:
        sonuc = []
        for i in range(n):
            x, m = sentetik_arka_plan(16.0, int(rng.integers(1 << 30)), geo)
            merkez = int(rng.integers(int(2 / geo.tsamp_s), x.shape[1] - int(2 / geo.tsamp_s)))
            y = ekle(x, m, geo, tur, snr, merkez, int(rng.integers(1 << 30)))
            nul = dunyalar(y, m, n_dunya)
            kart = muayene(y, m, geo, nul, tablolar, ref, azami_bolge=3)
            print(f"[M234] {tur} {i + 1}/{n} {time.strftime('%H:%M:%S')}", flush=True)
            tz = merkez * geo.tsamp_s
            yakin = [b for b in kart["bolgeler"] if b["zaman_s"][0] - 0.5 <= tz <= b["zaman_s"][1] + 0.5]
            b = yakin[0] if yakin else None
            sonuc.append({"genel_p": kart["genel_p"], "bulundu": b is not None,
                          "karar": b["teshis"]["karar"] if b else None,
                          "karar_p": max(b["teshis"]["sonsal"].values()) if b else None,
                          "bilinmiyor": b["teshis"]["bilinmiyor"] if b else None,
                          "aletle_aciklanir": b["aletle_aciklanir"] if b else None,
                          "bulgular": b["bulgular"] if b else None})
        out[tur] = sonuc
    return out


def lovell_kalinti(tam: str):
    """Lovell dosyasının tamamı (Ek 1 kuralı), Gram SVD prizma ile temizlenmiş kalıntısı."""
    from gercek.hizli_pencere import svd_prizma_gram
    from gercek.pencere_lovell import _oku, hazirla
    d, geo, u = hazirla(tam)
    z, m = _oku(d, u, 0.0, d.sure_s)
    t = np.asarray(z, float) - svd_prizma_gram(z, geo)
    t[~m] = 0.0
    return t, m, geo


def m5(n_dosya: int = 4, n_dunya: int = 40, n_her: int = 15) -> dict:
    """Gerçek veri (betimleyici): Lovell sınama grubundan ilk n_dosya dosya muayene edilir. Teşhis tabloları alete özgü:
    ön ölçüm grubunun C-dünyalarından rastgele 3 s parçalara eklemelerle kurulur (incelenen dosyalar kullanılmaz)."""
    from gercek.lovell import liste_oku
    from gercek.lovell_deney import LISTE, bolustur, dosyalar
    on, sin = bolustur(dosyalar())
    arka = []
    for e in on[:4]:
        t, m, geo = lovell_kalinti(e["tam"])
        arka += dunyalar(t, m, 4, bas=40)
    L3 = int(round(3.0 / geo.tsamp_s))

    def arka_plan(g):
        x, m = arka[int(g.integers(len(arka)))]
        a = int(g.integers(0, x.shape[1] - L3))
        return x[:, a:a + L3], m
    ref = null_referans(arka, geo)
    tab = tablo_kur(ref, n_her=n_her, tohum=5151, geo=geo, arka_plan=arka_plan)
    liste = liste_oku(LISTE)
    out = {"dosyalar": []}
    for e in sin[:n_dosya]:
        t, m, geo = lovell_kalinti(e["tam"])
        print(f"[M5] {e['ad']} muayene basliyor {time.strftime('%H:%M:%S')}", flush=True)
        kart = muayene(t, m, geo, dunyalar(t, m, n_dunya), tab, ref)
        darbeler = [b["t_s"] for b in liste if b["dosya"] == e["ad"]]
        for b in kart["bolgeler"]:
            b["liste_darbesi"] = any(b["zaman_s"][0] - 0.1 <= tz <= b["zaman_s"][1] + 0.1 for tz in darbeler)
        out["dosyalar"].append({"ad": e["ad"], "liste_darbeleri": darbeler, "kart": kart})
    return out


def calistir(hangi: str) -> dict:
    os.makedirs(CIKTI, exist_ok=True)
    if hangi == "M1":
        out = m1()
    elif hangi == "M5":
        out = m5()
    elif hangi == "M234":
        geo, _, ref = hazirlik()
        tab = tablo_kur(ref, geo=geo)
        out = {"m": m2_m3_m4(tab, ref, geo), "tablolar": tab}
    else:
        raise ValueError(hangi)
    with open(os.path.join(CIKTI, f"{hangi}.json"), "w", encoding="utf-8") as f:
        json.dump(_json(out), f, ensure_ascii=False, indent=1)
    return out


if __name__ == "__main__":
    r = calistir(sys.argv[1])
    print("bitti", sys.argv[1])
