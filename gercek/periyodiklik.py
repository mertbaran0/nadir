"""43. dal periyodiklik hattı: sentetik sınama yatağı (kırmızı gürültü + patlamalar), Z sıfır dünyalarıyla kalibre edilmiş
FFA muayenesi ve ön kayıtlı P1–P6 koşuları. Neden: periyodiklik yanlış alarmını varsayımla değil veriden ölçmek. Bağlı:
moduller.rf.periyodiklik, moduller.rf.sifir_aileleri, cekirdek.kalinti_muayene (deneysel_p). Çıktı: data/periyodiklik/.
"""
from __future__ import annotations

import json
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from cekirdek.kalinti_muayene import deneysel_p  # noqa: E402
from moduller.rf.periyodiklik import (GENISLIKLER, ayristir, bir_darbe_orani, en_parlak_olay, katla_snr,  # noqa: E402
                                      normalle, oktav_en, oktav_hazirla, oktavlar, taban_cikar)
from moduller.rf.sifir_aileleri import zaman_blok  # noqa: E402

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CIKTI = os.path.join(KOK, "data", "periyodiklik")
TS, SURE, PMIN, PMAX, NZ = 2e-3, 64.0, 0.2, 12.8, 40
BIRLESTIRME = "43b"   # 43c: "simetrik" (cekirdek.birlesik_p; ön kayıt 2026-11-25-periyodiklik-43c)
HARMONIK = (1.0, 2.0, 0.5, 3.0, 1 / 3)


# ---------------------------------------------------------------- sentetik yatak

def sentetik_seri(sure_s: float, tohum: int, ts: float = TS) -> np.ndarray:
    """Beyaz N(0,1) + AR(1) kırmızı gürültü (ρ = 0.999, birim varyans) + yavaş taban + Poisson(3) geniş patlama."""
    rng = np.random.default_rng(tohum)
    n = int(round(sure_s / ts))
    rho = 0.999
    e = rng.normal(size=n) * np.sqrt(1 - rho ** 2)
    k = np.empty(n)
    k[0] = rng.normal()
    for i in range(1, n):
        k[i] = rho * k[i - 1] + e[i]
    t = np.arange(n) * ts
    x = rng.normal(size=n) + k + 0.5 * np.sin(2 * np.pi * t / rng.uniform(150, 300) + rng.uniform(0, 2 * np.pi))
    for _ in range(rng.poisson(3)):
        w = int(rng.integers(10, 101))
        a = int(rng.integers(0, n - w))
        x[a:a + w] += rng.uniform(10, 40) / np.sqrt(w)
    return x


def gurultu_olcegi(x: np.ndarray, ts: float = TS, Pmax: float = PMAX) -> float:
    r = x - taban_cikar(x, int(4 * Pmax / ts))
    return float(1.4826 * np.median(np.abs(r - np.median(r))))


def dizi_ekle(x, P_s, gorev, snr, faz, ts=TS):
    """İdeal katlanmış S/N'si snr olan darbe dizisi (genlik, serinin sağlam gürültü ölçeğine göre)."""
    n = x.size
    w = max(1, int(round(gorev * P_s / ts)))
    npuls = n * ts / P_s
    a = snr * gurultu_olcegi(x, ts) / np.sqrt(w * npuls)
    ph = ((np.arange(n) * ts / P_s) + faz) % 1.0
    return x + a * (ph < w * ts / P_s)


def darbe_ekle(x, snr, w, merkez, ts=TS):
    y = x.copy()
    y[merkez:merkez + w] += snr * gurultu_olcegi(x, ts) / np.sqrt(w)
    return y


# ---------------------------------------------------------------- muayene

def muayene(x, ts=TS, Pmin=PMIN, Pmax=PMAX, n_z=NZ, tohum=0, gercek_P=None, birlestirme=None) -> dict:
    """Z-kalibre FFA muayenesi (43b): her oktavda hazırlanmış seri (seyreltme + yerel taban + normalleme) üzerinde arama;
    Z karıştırması hazırlanmış seriye uygulanır. 2B (DM × zaman) girdide aynı permütasyon tüm satırlara uygulanır ve
    DM = 0'da en güçlü adaylar "periyodik parazit" olarak ayrılır (silinmez). Karar: periyodik / tek parlak darbe /
    periyodik degil."""
    x = np.asarray(x, float)
    iki = x.ndim == 2
    X = x if iki else x[None, :]
    taban = np.stack([taban_cikar(r, int(4 * Pmax / ts)) for r in X])
    Zv = np.stack([normalle(r) for r in X - taban])
    z = Zv if iki else Zv[0]
    okts = oktavlar(ts, Pmin, Pmax)
    veri, Z = [], np.zeros((len(okts), n_z))
    z_tek, z_gercek, tek_veri, gercek_veri = [], [], None, None
    for oi, o in enumerate(okts):
        Yd = oktav_hazirla(z, ts, o)
        veri.append(oktav_en(Yd, ts, o))
        L0 = o["p0"]
        P_ds = gercek_P / (ts * o["f"]) if gercek_P is not None else None
        icinde = gercek_P is not None and not iki and o["P"] <= gercek_P < 2 * o["P"]
        if oi == 0 and not iki:
            tek_veri = en_parlak_olay(Yd)[2]
        if icinde:
            gercek_veri = katla_snr(Yd, P_ds)
        for w in range(n_z):
            Yw = zaman_blok(Yd, 0.5 * L0, L0, np.random.default_rng([tohum, oi, w]))
            Z[oi, w] = oktav_en(Yw, ts, o)["snr"]
            if oi == 0 and not iki:
                z_tek.append(en_parlak_olay(Yw)[2])
            if icinde:
                z_gercek.append(katla_snr(Yw, P_ds))
    birlestirme = birlestirme or BIRLESTIRME
    if birlestirme == "simetrik":                  # 43c: veri + dünyalar simetrik küme, Gumbel puanı
        from cekirdek.birlesik_p import simetrik_genel_p
        sg = simetrik_genel_p(np.c_[np.array([v["snr"] for v in veri]), Z])
        p_okt, genel = sg["p_okt"], sg["p"]
    else:                                          # 43/43b: veri n dünyaya, dünyalar n−1 dünyaya karşı (asimetrik)
        p_okt = np.array([deneysel_p(v["snr"], Z[i]) for i, v in enumerate(veri)])
        null_min = []
        for w in range(n_z):
            diger = np.delete(Z, w, 1)
            null_min.append(min(deneysel_p(Z[i, w], diger[i]) for i in range(len(okts))))
        genel = deneysel_p(-float(p_okt.min()), -np.array(null_min))
    en = int(np.lexsort((-np.array([v["snr"] for v in veri]), p_okt))[0])
    P = veri[en]["periyot_s"]
    dm_i = veri[en].get("dm_i", 0)
    oran = bir_darbe_orani(Zv[dm_i], P / ts) if np.isfinite(P) else 0.0
    karar = "periyodik degil" if genel >= 0.05 else ("tek parlak darbe" if oran < 0.5 else "periyodik")
    a = ayristir(X[dm_i], ts, P if karar == "periyodik" else None, Pmax)
    out = {"birlestirme": birlestirme, "genel_p": genel, "karar": karar, "periyot_s": P, "snr": veri[en]["snr"], "bir_darbe_orani": oran,
           "oktavlar": [{"P": o["P"], "snr": v["snr"], "periyot_s": v["periyot_s"], "p": float(p),
                         "dm_i": int(v.get("dm_i", 0)), "parazitler": v.get("parazitler", [])}
                        for o, v, p in zip(okts, veri, p_okt)],
           "korunum": a["korunum"], "veri_en_snr": max(v["snr"] for v in veri),
           "tek_darbe_veri": tek_veri, "tek_darbe_z": z_tek, "dm_i": int(dm_i)}
    if gercek_P is not None:
        out["gercek_snr_veri"] = gercek_veri if gercek_veri is not None else float("nan")
        out["gercek_snr_z_medyan"] = float(np.median(z_gercek)) if z_gercek else float("nan")
    return out


def harmonik_mi(P_bulunan, P_gercek, tol=0.01) -> bool:
    return any(abs(P_bulunan / (P_gercek * h) - 1) < tol for h in HARMONIK)


def analitik_deneme_sayisi(n: int, ts=TS, Pmin=PMIN, Pmax=PMAX) -> int:
    """Beyaz gürültü Bonferroni eşiği için deneme sayısı: oktavlar × taban periyotları × FFA profilleri × genişlikler."""
    t = 0
    for o in oktavlar(ts, Pmin, Pmax):
        ny = n // o["f"]
        for p in range(o["p0"], o["p1"]):
            if ny // p < 2:
                break
            M = 1 << int(np.ceil(np.log2(ny // p)))
            t += M * len([w for w in GENISLIKLER if w < p])
    return t


# ---------------------------------------------------------------- ön kayıtlı koşular

def _yaz(ad, out):
    os.makedirs(CIKTI, exist_ok=True)
    with open(os.path.join(CIKTI, ad), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1, default=float)


def p1_bir(t: int) -> dict:
    return muayene(sentetik_seri(SURE, t), tohum=t)


def p2_bir(t: int) -> dict:
    from moduller.rf.arama import en_guclu_periyot
    rng = np.random.default_rng(t)
    x = sentetik_seri(SURE, t)
    P = float(np.exp(rng.uniform(np.log(0.25), np.log(10.0))))
    gorev = float(rng.uniform(0.01, 0.05))
    y = dizi_ekle(x, P, gorev, 12.0, float(rng.uniform()))
    k = muayene(y, tohum=t, gercek_P=P)
    f = en_guclu_periyot(y, TS)
    k.update({"P": P, "gorev": gorev, "fft_P": f[0] if f else None,
              "fft_buldu": bool(f and harmonik_mi(f[0], P)),
              "buldu": k["karar"] == "periyodik" and harmonik_mi(k["periyot_s"], P),
              "harmonik_dogru": harmonik_mi(k["periyot_s"], P)})
    return k


def p3_bir(t: int) -> dict:
    rng = np.random.default_rng(t)
    x = sentetik_seri(SURE, t)
    y = darbe_ekle(x, 30.0, 10, int(rng.integers(1000, x.size - 1000)))
    return muayene(y, tohum=t)


def _dongu(ad, f, n, bas):
    out = []
    for i in range(n):
        k = f(bas + i)
        out.append(k)
        print(f"[{ad}] {i + 1}/{n} p={k['genel_p']:.3f} karar={k['karar']} {time.strftime('%H:%M:%S')}", flush=True)
    return out


def p1(n=200, bas=3000):
    return _dongu("P1", p1_bir, n, bas)


def p2(n=100, bas=5000):
    return _dongu("P2", p2_bir, n, bas)


def p3(n=50, bas=7000):
    return _dongu("P3", p3_bir, n, bas)


CRAB_P = 1 / 29.64          # s; Ocak 2017 için bellekten (doğrulanmadı), ön kayıtta %0.5 tolerans
P6_DM = np.arange(0.0, 100.0 + 1e-9, 10.0)      # düzeltme 2 (sonuç görülmeden): adım 10, 11 DM


def p6_dosya(i: int, n_z: int = 20) -> dict:
    """Lovell sınama grubunun i. dosyası: lovell_kalinti kalıntısı, DM 0–100 (adım 10) dedispersiyonu, 20 ms – 2.56 s,
    20 Z dünyası (en küçük p 1/21)."""
    from gercek.kalinti_muayene import lovell_kalinti
    from gercek.lovell_deney import bolustur, dosyalar
    from moduller.rf.arama import dedisperse
    _, sin = bolustur(dosyalar())
    e = sin[i]
    t, m, geo = lovell_kalinti(e["tam"])
    D = np.stack([dedisperse(t, float(dm), geo) for dm in P6_DM])
    print(f"[P6] {e['ad']} dedispersiyon tamam {time.strftime('%H:%M:%S')}", flush=True)
    k = muayene(D, geo.tsamp_s, 0.02, 2.56, n_z=n_z, tohum=9000 + i)
    k.update({"ad": e["ad"], "dm": float(P6_DM[k["dm_i"]]), "crab_P": CRAB_P,
              "crab_harmonik": harmonik_mi(k["periyot_s"], CRAB_P, 0.005)})
    print(f"[P6] {e['ad']} P={k['periyot_s']:.5f} p={k['genel_p']:.3f} {time.strftime('%H:%M:%S')}", flush=True)
    return k


def calistir(hangi: str, *arg):
    if hangi == "P1":
        out = {"p1": p1(), "analitik_deneme": analitik_deneme_sayisi(int(SURE / TS))}
    elif hangi == "P2":
        out = {"p2": p2()}
    elif hangi == "P3":
        out = {"p3": p3()}
    elif hangi == "P1parca":                       # P1'i paralel parçalara böler: P1parca bas n
        bas, n = int(arg[0]), int(arg[1])
        out = {"p1": p1(n, bas)}
        hangi = f"P1_{bas}"
    elif hangi == "P2parca":                       # P2parca bas n
        bas, n = int(arg[0]), int(arg[1])
        out = {"p2": p2(n, bas)}
        hangi = f"P2_{bas}"
    elif hangi == "P6b":                           # P6b i  (düzeltme 2; eski "P6" kaldırıldı)
        out = p6_dosya(int(arg[0]))
        hangi = f"P6_{arg[0]}"
    else:
        raise ValueError(hangi)
    _yaz(f"{hangi}.json", out)
    print("bitti", hangi, flush=True)
    return out


if __name__ == "__main__":
    calistir(*sys.argv[1:])
