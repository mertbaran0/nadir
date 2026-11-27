"""F2 (64. dal; ön kayıt docs/superpowers/specs/2026-11-26-lovell-sizinti-f2-onkayit.md): Lovell sıfır dünya ailelerinde
(C kanal blok permütasyonu, R zaman tersi) sızıntı sınaması. Darbe ileri veriye eklenir, SONRA dünya dönüşümü uygulanır ve
aranır; eklemeli ve eklemesiz en yüksek aday karşılaştırılır (15. dalın kuralı). Sonuç 41. dalın Lovell sertifikasına (a)
olarak girer. Bağlı: gercek (dunya, lovell_ag, lovell_deney, pencere_lovell, bilinmeyen_tur, oz_kalibrasyon), araclar.surec.
"""
from __future__ import annotations

import csv
import json
import os
import sys

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CIKTI = os.path.join(KOK, "data", "lovell", "sizinti")
DUZEY = (8, 15, 30, 60, 120)
N_DUZEY = 40
TOHUM = 6402
PENCERE_S = 8.0
YAKIN_S = 2.0
TAVAN = (4, 80)


def liste(sureler: dict) -> list[dict]:
    """200 ekleme (5 düzey × 40); aile başına aynı liste."""
    rng = np.random.default_rng(TOHUM)
    adlar = sorted(sureler)
    out = []
    for s in DUZEY:
        for i in range(N_DUZEY):
            f = adlar[int(rng.integers(len(adlar)))]
            out.append({"kimlik": f"s{s}_{i}", "dosya": f, "t": float(rng.uniform(4.5, sureler[f] - 4.5)),
                        "dm": float(rng.uniform(455.0, 645.0)), "w_s": float(np.exp(rng.uniform(np.log(1e-3), np.log(1e-2)))),
                        "f_kesir": float(rng.uniform(0.0, 1.0)), "fwhm": float(np.exp(rng.uniform(np.log(80), np.log(1000)))),
                        "snr": s, "dunya": 9 + len(out) % 8})
    return out


def sizdi(v: float, y: float) -> bool:
    return v >= 6.0 and v - y >= 0.5


def _donustur(z, m, tur: str, dunya: int):
    from gercek.dunya import permutasyon
    if tur == "I":
        return z, m
    if tur == "R":
        return np.asarray(z)[:, ::-1], m
    p = permutasyon(z.shape[0], np.flatnonzero(m), int(dunya), True)
    return z[p], m[p]


def olc_pencere(z, m, geo, e: dict, tur: str) -> tuple[float, float]:
    """(eklemeli, eklemesiz): pencere ortasının ±YAKIN_S içindeki en yüksek aday S/N'si (yoksa 0). Önce ekle, sonra dönüştür."""
    from gercek import bilinmeyen_tur as BT
    from gercek.lovell_ag import parca_adaylari
    n = z.shape[1]
    merkez = n // 2
    f = np.asarray(geo.f, float)
    fm = e.get("f_merkez")
    if fm is None:
        fa = f[m]
        fm = float(fa.min() + e["f_kesir"] * (fa.max() - fa.min()))
    P = BT._darbe(geo, m, merkez, float(e["dm"]), float(e["w_s"]), float(fm), float(e["fwhm"]), n)
    P = P * (float(e["snr"]) / np.sqrt(np.sum(P ** 2)))
    out = []
    yakin = YAKIN_S / geo.tsamp_s
    for veri in (np.asarray(z, np.float64) + P, np.asarray(z, np.float64)):
        y, my = _donustur(veri, m, tur, e.get("dunya", 9))
        en = 0.0
        for a, _ in parca_adaylari(y, my, geo, 6.0):
            if abs(a.t0_ornek + a.w_ornek / 2 - merkez) <= yakin:
                en = max(en, float(a.snr))
        out.append(en)
    return out[0], out[1]


def _is(a):
    from gercek.pencere_lovell import _oku, hazirla
    yol, e, tur = a
    d, geo, u = hazirla(yol)
    z, m = _oku(d, u, e["t"] - PENCERE_S / 2, PENCERE_S)
    v, y = olc_pencere(z, m, geo, e, tur)
    return {"kimlik": e["kimlik"], "aile": tur, "dosya": e["dosya"], "snr": e["snr"], "dunya": e["dunya"], "v": v, "y": y}


def ozet(satirlar: list[dict]) -> dict:
    out = {}
    for r in satirlar:
        o = out.setdefault(r["aile"], {}).setdefault(int(r["snr"]), {"n": 0, "sizinti": 0})
        o["n"] += 1
        o["sizinti"] += int(sizdi(float(r["v"]), float(r["y"])))
    return out


def kapilar(o: dict) -> dict:
    out = {}
    for k, aile in (("K1", "C"), ("K2", "R")):
        s = sum(o.get(aile, {}).get(d, {}).get("sizinti", 0) for d in (8, 15))
        n = sum(o.get(aile, {}).get(d, {}).get("n", 0) for d in (8, 15))
        out[k] = {"aile": aile, "sayim": s, "n": n, "karar": "TUTTU" if n and s / n <= TAVAN[0] / TAVAN[1] else "TUTMADI"}
    return out


def calistir(isci: int | None = None) -> dict:
    from concurrent.futures import ProcessPoolExecutor
    from araclar.surec import surec_sayisi
    from gercek.lovell_deney import dosyalar
    from moduller.rf.okuyucu import FilDosyasi
    es = {e["ad"]: e["tam"] for e in dosyalar()}
    L = liste({f: FilDosyasi(y).sure_s for f, y in es.items()})
    os.makedirs(CIKTI, exist_ok=True)
    yol = os.path.join(CIKTI, "sizinti.csv")
    bitmis = set()
    if os.path.exists(yol):
        with open(yol, encoding="utf-8") as f:
            bitmis = {(r["kimlik"], r["aile"]) for r in csv.DictReader(f)}
    isler = [(es[e["dosya"]], e, t) for t in ("C", "R") for e in L if (e["kimlik"], t) not in bitmis]
    yeni = not os.path.exists(yol)
    with open(yol, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, ["kimlik", "aile", "dosya", "snr", "dunya", "v", "y"])
        if yeni:
            w.writeheader()
        with ProcessPoolExecutor(isci or surec_sayisi()) as ex:
            for r in ex.map(_is, isler, chunksize=1):
                w.writerow(r)
                f.flush()
    with open(yol, encoding="utf-8") as f:
        sat = list(csv.DictReader(f))
    o = ozet(sat)
    out = {"ozet": o, "kapilar": kapilar(o), "n_satir": len(sat)}
    with open(os.path.join(CIKTI, "ozet.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    return out


def matlab_disa() -> None:
    """matlab/lovell_sizinti_capraz.m girdileri: sayısal satırlar (aile 1=C 2=R, S/N, v, y) ve Python özeti."""
    with open(os.path.join(CIKTI, "sizinti.csv"), encoding="utf-8") as f:
        sat = list(csv.DictReader(f))
    np.savetxt(os.path.join(CIKTI, "sizinti_sayisal.csv"),
               np.array([[{"C": 1, "R": 2}[r["aile"]], float(r["snr"]), float(r["v"]), float(r["y"])] for r in sat]),
               fmt="%.17g", delimiter=",")
    o = ozet(sat)
    np.savetxt(os.path.join(CIKTI, "ozet_py.csv"),
               np.array([[{"C": 1, "R": 2}[a], d, o[a][d]["n"], o[a][d]["sizinti"]] for a in ("C", "R") for d in DUZEY]),
               fmt="%d", delimiter=",")


def sertifika_guncelle() -> dict:
    """Ön kayıt: sızıntı (S/N 8 + 15) 41. dalın Lovell C ve R ailelerine (a) olarak girer; sertifika ve S2 kapsaması yeniden."""
    from cekirdek.kalibrasyon_denetci import denetle
    from gercek.oz_kalibrasyon import _jsonla, aileler_lovell
    o = json.load(open(os.path.join(CIKTI, "ozet.json"), encoding="utf-8"))
    aileler, ek = aileler_lovell()
    for a in aileler:
        z = o["ozet"][a.ad]
        a.sizinti = (sum(z[str(d)]["sizinti"] for d in (8, 15)), sum(z[str(d)]["n"] for d in (8, 15)))
    s = denetle(aileler, tavan=TAVAN)
    out = {"sertifika": s}
    if s["esik"] is not None and s["hiz"] is not None:
        k = int(np.sum(np.asarray(ek["s2_puan"], np.float64) >= s["esik"]))
        h = k / ek["s2_saat"]
        out["s2"] = {"sayim": k, "saat": ek["s2_saat"], "hiz": h, "kapsar": bool(s["hiz"]["alt"] <= h <= s["hiz"]["ust"])}
    with open(os.path.join(CIKTI, "sertifika_F2.json"), "w", encoding="utf-8") as f:
        json.dump(_jsonla(out), f, ensure_ascii=False, indent=1, default=float)
    return out


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "sertifika":
        from gercek.oz_kalibrasyon import _jsonla
        print(json.dumps(_jsonla(sertifika_guncelle()), ensure_ascii=False, indent=1, default=float))
    else:
        print(json.dumps(calistir(), ensure_ascii=False, indent=1))
