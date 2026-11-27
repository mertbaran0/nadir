"""Sıfır dünyalar deneyi — veri üretimi (15. dal, ön kayıt: docs/superpowers/specs/2026-11-10-sifir-dunyalar-design.md):
(1) S1 sızıntı sınavı: ileri veriye darbe ekle, SONRA karıştır; eklemeli ve eklemesiz arama farkı. (2) Dünya taramaları
(td1–td3, d1–d24; kaldığı yerden). (3) Dünya kümesi: dünya adaylarının özellikleri + A dünyalarına eklenen darbeler.
Analiz ayrı: gercek/dunya_analiz.py. Bağlı: gercek.dunya, gercek.tarama, gercek.kesit, gercek.egitim_kumesi.
"""
from __future__ import annotations

import csv
import glob
import os
import sys

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np

from gercek.aday_ozellik import OZELLIKLER
from gercek.dunya import uygula
from gercek.kesit import EklenenDarbe, darbe_ekle
from gercek.kiyas import Aday, gecerli
from gercek.tarama import (DM_ARALIK, KAYIT_ESIGI, PARCA_S, SEYRELTME, dm_listesi, normallestir, ortusme_ornek, seyrelt,
                           temizle)
from moduller.rf.arama import aday_ara
from moduller.rf.modul import RFGeometri

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CIKTI = os.path.join(KOK, "data", "gercek", "dunya")
TARAMA = os.path.join(KOK, "data", "gercek", "tarama")
YONTEM = "svd_prizma"
A_DUNYA, B_DUNYA, C_DUNYA = tuple(range(1, 9)), tuple(range(9, 21)), tuple(range(21, 25))
TD_DUNYA = (1, 2, 3)
YONLER = [f"td{k}" for k in TD_DUNYA] + [f"d{k}" for k in A_DUNYA + B_DUNYA + C_DUNYA]
S1_DUZEY = (8, 15, 30, 60, 120)
S1_PENCERE_S = 2.0
N_EKLEME = 2000
EKLEME_TOHUM = 1515
KUME_KOLON = ["gun", "kaynak", "yon", "sinif", "anahtar", "t_s", "dm", "w_s", "snr"] + OZELLIKLER


def _yollar() -> dict:
    return {os.path.basename(y).split("_")[1]: y
            for y in glob.glob(os.path.join(KOK, "data", "gercek", "acik", "**", "*.fil"), recursive=True)}


# ---------------------------------------------------------------- S1: sızıntı


def s1_listesi(sureler: dict, n_duzey: int = 40, tohum: int = 2028) -> list[dict]:
    rng = np.random.default_rng(tohum)
    gunler = sorted(sureler)
    out = []
    for s in S1_DUZEY:
        for i in range(n_duzey):
            g = gunler[int(rng.integers(len(gunler)))]
            out.append({"kimlik": f"s{s}_{i}", "gun": g, "ofset": float(rng.uniform(2.5, 5.5)),
                        "tau": float(rng.uniform(10.0, sureler[g] - 12.0)), "dm": float(rng.uniform(455.0, 645.0)),
                        "w_s": float(np.exp(rng.uniform(np.log(1e-3), np.log(1e-2)))),
                        "f_merkez": float(rng.uniform(1150, 1775)),
                        "fwhm": float(np.exp(rng.uniform(np.log(80), np.log(1000)))), "snr": s,
                        "dunya": A_DUNYA[len(out) % len(A_DUNYA)]})
    return out


def _dunya_donustur(veri, maske, f_mhz, dunya: int, tur: str):
    """Sızıntı ölçümünde dünya dönüşümü. "d": kanal permütasyonu (blok içi ters); "td": zaman ters + blok içi ters;
    "tn": zaman ters, blok içi çevirme yok; "r" (41. dal, R ailesi): yalnız zaman tersi, kanal permütasyonu yok."""
    if tur != "d":
        veri = veri[:, ::-1]
    if tur == "r":
        return veri, maske
    return uygula(veri, maske, f_mhz, dunya, blok_ici_ters=(tur != "tn"))


def sizinti_olc(dosya, e: dict, yontem: str = YONTEM, tur: str = "d") -> tuple[float, float]:
    """(eklemeli, eklemesiz): ekleme anının ±S1_PENCERE_S çevresinde, kurallara uyan en yüksek aday S/N'si (yoksa 0).
    Darbe ileri veriye eklenir, SONRA kanallar karıştırılır — gerçek bir darbenin dünyadaki kırıntısı.
    tur: "d" (ileri, blok içi ters), "td" (zaman ters + blok içi ters; Ek 1: geçersiz kontrol), "tn" (zaman ters, blok
    içi çevirme yok)."""
    from gercek.rapor import F_ALT_AKTIF, F_UST, W_MAX_S
    g0 = dosya.geometri
    geo = RFGeometri(g0.tsamp_s * SEYRELTME, g0.f_mhz)
    kendi = int(round(PARCA_S / geo.tsamp_s))
    ovl = ortusme_ornek(geo)
    bas = int(round((e["tau"] - e["ofset"]) / geo.tsamp_s))
    x = seyrelt(dosya.parca(bas * SEYRELTME, (kendi + ovl) * SEYRELTME), SEYRELTME)
    z, maske = normallestir(x)
    merkez = int(round(e["ofset"] / geo.tsamp_s))
    d = EklenenDarbe(e["dm"], merkez, e["w_s"], e["f_merkez"], e["fwhm"], e["snr"])
    tau = (bas + merkez) * geo.tsamp_s
    out = []
    L = z.shape[1]
    for veri in (z + darbe_ekle(z, geo, maske, d), z):
        y, my = _dunya_donustur(veri, maske, geo.f, e["dunya"], tur)
        t = temizle(y, geo, yontem)
        t[~my] = 0.0
        en = 0.0
        for b in aday_ara(t, geo, dm_listesi(geo, my), esik=KAYIT_ESIGI, kanal_maske=my):
            mrk = b.t0_ornek + b.w_ornek / 2.0
            a = Aday((bas + (mrk if tur == "d" else L - mrk)) * geo.tsamp_s, b.dm, b.w_ornek * geo.tsamp_s, b.snr)
            if abs(a.t_s - tau) <= S1_PENCERE_S and gecerli(a, DM_ARALIK, W_MAX_S, dosya.sure_s, F_UST, F_ALT_AKTIF):
                en = max(en, a.snr)
        out.append(en)
    return out[0], out[1]


def _s1_is(a):
    from moduller.rf.okuyucu import FilDosyasi
    yol, e, tur = a
    v, y = sizinti_olc(FilDosyasi(yol), e, tur=tur)
    return [e["kimlik"], e["gun"], e["snr"], e["dunya"], repr(v), repr(y)]


def s1_calistir(isci: int, tur: str = "d") -> str:
    from moduller.rf.okuyucu import FilDosyasi
    yollar = _yollar()
    sureler = {g: FilDosyasi(y).sure_s for g, y in yollar.items()}
    cikti = os.path.join(CIKTI, "s1_sizinti.csv" if tur == "d" else f"s1_sizinti_{tur}.csv")
    os.makedirs(CIKTI, exist_ok=True)
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(isci) as ex, open(cikti, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["kimlik", "gun", "hedef_snr", "dunya", "eklemeli", "eklemesiz"])
        for r in ex.map(_s1_is, [(yollar[e["gun"]], e, tur) for e in s1_listesi(sureler)], chunksize=2):
            w.writerow(r)
    return cikti


def s1_ozet(yol: str) -> dict:
    """Düzey başına sızıntı: eklemeli ≥ 6 ve eklemesizden ≥ 0.5 büyük."""
    out = {}
    with open(yol, encoding="utf-8") as f:
        for r in csv.DictReader(f):
            v, y = float(r["eklemeli"]), float(r["eklemesiz"])
            o = out.setdefault(int(r["hedef_snr"]), {"n": 0, "sizinti": 0, "en_buyuk": 0.0})
            o["n"] += 1
            if v >= 6.0 and v - y >= 0.5:
                o["sizinti"] += 1
                o["en_buyuk"] = max(o["en_buyuk"], v)
    return out


# ---------------------------------------------------------------- taramalar


def taramalar(yonler=YONLER, isci: int = 1) -> None:
    from gercek.tarama import tara
    for yon in yonler:
        for gun, yol in sorted(_yollar().items()):
            c = os.path.join(TARAMA, f"{gun}_{YONTEM}_{yon}.csv")
            print(gun, yon, "parça:", tara(yol, c, YONTEM, yon, isci=isci), flush=True)


# ---------------------------------------------------------------- dünya kümesi (özellikler)


def _kume_is(a):
    from gercek.egitim_kumesi import ekleme_satiri, ozellik_satiri
    from moduller.rf.okuyucu import FilDosyasi
    yol, gun, tur, yon, i, aday = a
    d = FilDosyasi(yol)
    bos = [""] * (4 + len(OZELLIKLER))
    if tur == "ekleme":
        r = ekleme_satiri(d, gun, i, YONTEM, yon=yon, tohum=EKLEME_TOHUM)
        if r is None:
            return [gun, "ekleme_yok", yon, 1, f"e{i}"] + bos
        return [gun, "ekleme", yon, 1, f"e{i}"] + r[4:]
    f = ozellik_satiri(d, aday, yon, YONTEM)
    if f is None:
        return [gun, "dunya_aday_kenar", yon, 0, f"{yon}_{i}"] + bos
    return [gun, "dunya_aday", yon, 0, f"{yon}_{i}", repr(aday.t_s), repr(aday.dm), repr(aday.w_s), repr(aday.snr)] + \
        [repr(float(v)) for v in f]


def kume_uret(cikti: str, yonler=YONLER, n_ekleme: int = N_EKLEME, isci: int = 1, yollar: dict | None = None,
              tarama_dizini: str = TARAMA) -> int:
    from gercek.egitim_kumesi import adaylar
    from moduller.rf.okuyucu import FilDosyasi
    yollar = yollar or _yollar()
    isler = []
    for gun, yol in sorted(yollar.items()):
        d = FilDosyasi(yol)
        ts = d.geometri.tsamp_s * SEYRELTME
        for yon in yonler:
            c = os.path.join(tarama_dizini, f"{gun}_{YONTEM}_{yon}.csv")
            for i, a in enumerate(adaylar(c, d.sure_s, ts)):
                isler.append((yol, gun, "aday", yon, i, a))
        for i in range(n_ekleme):
            isler.append((yol, gun, "ekleme", f"d{A_DUNYA[i % len(A_DUNYA)]}", i, None))
    var = set()
    if os.path.isfile(cikti):
        with open(cikti, encoding="utf-8") as f:
            var = {(r["gun"], r["anahtar"]) for r in csv.DictReader(f)}
    anahtar = lambda a: f"e{a[4]}" if a[2] == "ekleme" else f"{a[3]}_{a[4]}"
    isler = [a for a in isler if (a[1], anahtar(a)) not in var]
    if not isler:
        return 0
    os.makedirs(os.path.dirname(os.path.abspath(cikti)), exist_ok=True)
    yeni = not os.path.isfile(cikti)
    with open(cikti, "a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if yeni:
            w.writerow(KUME_KOLON)
        if isci > 1:
            from concurrent.futures import ProcessPoolExecutor
            with ProcessPoolExecutor(isci) as ex:
                for r in ex.map(_kume_is, isler, chunksize=8):
                    w.writerow(r)
                    f.flush()
        else:
            for a in isler:
                w.writerow(_kume_is(a))
                f.flush()
    return len(isler)


if __name__ == "__main__":
    adim = sys.argv[1] if len(sys.argv) > 1 else "hepsi"
    isci = max((os.cpu_count() or 4) - 2, 1)
    if adim in ("hepsi", "s1"):
        print(s1_ozet(s1_calistir(isci)), flush=True)
    if adim in ("s1td", "s1tn", "s1r"):  # Ek 1: T1 (td), S1′ (tn); 41. dal: R ailesi (yalnız zaman tersi)
        print(adim, s1_ozet(s1_calistir(isci, tur=adim[2:])), flush=True)
    if adim == "tn":            # Ek 1: düzeltilmiş denetim dünyaları
        taramalar([f"tn{k}" for k in TD_DUNYA], isci=isci)
    if adim in ("hepsi", "tarama"):
        taramalar(isci=isci)
    if adim in ("hepsi", "kume"):
        print("küme:", kume_uret(os.path.join(CIKTI, "kume.csv"), isci=isci), flush=True)
