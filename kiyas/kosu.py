"""Kıyas koşusu: ızgaradaki her vektör için parazitli ve parazitsiz (aynı tohum) veriyi üretir, ikisini de AYNI 8 bit
nicemlemeden geçirir, her yöntemi uygular ve darbe başına S/N'yi CSV'ye yazar. Paralel ve sürdürülebilir (biten atlanır).
Bağlı: sentetik (üreteç, ızgara, 8 bit), kiyas.yontemler, kiyas.olcum, moduller.rf.modul.RFGeometri.
"""
from __future__ import annotations

import argparse
import csv
import dataclasses
import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np

from kiyas.olcum import darbe_snr, kalan_parazit
from kiyas.yontemler import YONTEMLER
from moduller.rf.modul import RFGeometri
from sentetik.calistir import izgara_ac
from sentetik.fizik import dm_gecikme_s
from sentetik.sigproc import nicemle
from sentetik.uretec import uret

ALANLAR = ["kimlik", "dm", "w_ms", "snr_istenen", "parazit", "yontem", "darbe", "snr_ref", "snr", "sure_s",
           "kalan_parazit"]


def _sekiz_bit(veri2d: np.ndarray) -> np.ndarray:
    """Herkes aynı 8 bit kopyayla çalışır (adalet kuralı): x = (u8 − 128) / 16."""
    return (nicemle(veri2d)[0].astype(np.float64) - 128.0) / 16.0


def vektor_kos(kimlik: str, ayar, yontemler: list[str]) -> list[dict]:
    o = ayar.olcek
    geo = RFGeometri(o.tsamp_s, tuple(o.frekanslar_mhz))
    s = uret(ayar)
    ref = uret(dataclasses.replace(ayar, k1=(), k2=(), ortusme=False))
    x8, r8 = _sekiz_bit(s.veri[0]), _sekiz_bit(ref.veri[0])
    d = ayar.darbeler[0]
    varislar = s.gercek["darbeler"][0]["varis_s"]
    snr_ref = [darbe_snr(r8, geo, d.dm, t, d.genislik_s) for t in varislar]
    parazit = kimlik.rsplit("_p", 1)[-1]
    # Kalan parazit sayımında darbelerin DM 0 izleri hariç tutulur (yoksa darbeler "parazit" sayılır)
    iz = (d.genislik_s + float(dm_gecikme_s(d.dm, geo.f[-1:], geo.f[0])[0])) / o.tsamp_s
    pencereler = [(int(t / o.tsamp_s) - int(iz), int(t / o.tsamp_s) + int(2 * iz) + 2) for t in varislar]
    satirlar = []
    for y in yontemler:
        t0 = time.perf_counter()
        temiz = YONTEMLER[y](x8, geo)
        sure = time.perf_counter() - t0
        kp = kalan_parazit(temiz, o.tsamp_s, haric=pencereler)
        for i, t in enumerate(varislar):
            satirlar.append({
                "kimlik": kimlik, "dm": d.dm, "w_ms": round(d.genislik_s * 1000, 6), "snr_istenen": d.snr,
                "parazit": parazit, "yontem": y, "darbe": i, "snr_ref": round(snr_ref[i], 6),
                "snr": round(darbe_snr(temiz, geo, d.dm, t, d.genislik_s), 6), "sure_s": round(sure, 4),
                "kalan_parazit": kp,
            })
    return satirlar


def _is(args):
    kimlik, ayar, yontemler = args
    return kimlik, vektor_kos(kimlik, ayar, yontemler)


def _secili(kimlik: str, ayar, dm, w_ms, snr, p) -> bool:
    d = ayar.darbeler[0]
    return ((dm is None or d.dm in dm) and (w_ms is None or round(d.genislik_s * 1000, 6) in w_ms)
            and (snr is None or d.snr in snr) and (p is None or int(kimlik.rsplit("_p", 1)[-1]) in p))


def izgara_kos(izgara_yolu: str, csv_yolu: str, yontemler: list[str] | None = None, isci: int = 6,
               dm=None, w_ms=None, snr=None, p=None, sinir: int | None = None) -> int:
    """Koşulmamış vektörleri koşar; yeni koşulan vektör sayısını döndürür."""
    yontemler = yontemler or list(YONTEMLER)
    with open(izgara_yolu, encoding="utf-8") as f:
        vektorler = [(k, a) for k, a in izgara_ac(json.load(f)) if _secili(k, a, dm, w_ms, snr, p)]
    biten: set[tuple[str, str]] = set()
    if os.path.isfile(csv_yolu):
        with open(csv_yolu, encoding="utf-8") as f:
            biten = {(r["kimlik"], r["yontem"]) for r in csv.DictReader(f)}
    is_listesi = []
    for k, a in vektorler:  # yalnız eksik (vektör, yöntem) çiftleri koşulur → sonradan yöntem eklenebilir
        eksik = [y for y in yontemler if (k, y) not in biten]
        if eksik:
            is_listesi.append((k, a, eksik))
    if sinir is not None:
        is_listesi = is_listesi[:sinir]
    os.makedirs(os.path.dirname(os.path.abspath(csv_yolu)), exist_ok=True)
    yeni = not os.path.isfile(csv_yolu)
    with open(csv_yolu, "a", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=ALANLAR)
        if yeni:
            w.writeheader()
        if isci <= 1:
            for is_ in is_listesi:
                _, satirlar = _is(is_)
                w.writerows(satirlar)
                f.flush()
        else:
            with ProcessPoolExecutor(max_workers=isci) as ex:
                for fut in as_completed([ex.submit(_is, is_) for is_ in is_listesi]):
                    _, satirlar = fut.result()
                    w.writerows(satirlar)  # vektörün tüm satırları birlikte yazılır (yarım vektör kalmaz)
                    f.flush()
    return len(is_listesi)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Parazit temizleme kıyası")
    ap.add_argument("--izgara", default="ayarlar/hombal2026.json")
    ap.add_argument("--deney", required=True)
    ap.add_argument("--isci", type=int, default=6)
    ap.add_argument("--yontemler", nargs="*", default=None)
    ap.add_argument("--dm", nargs="*", type=float, default=None)
    ap.add_argument("--w-ms", nargs="*", type=float, default=None)
    ap.add_argument("--snr", nargs="*", type=float, default=None)
    ap.add_argument("--p", nargs="*", type=int, default=None)
    ap.add_argument("--sinir", type=int, default=None)
    a = ap.parse_args()
    yol = os.path.join("data", "kiyas", a.deney, "sonuclar.csv")
    t = time.time()
    n = izgara_kos(a.izgara, yol, a.yontemler, a.isci, a.dm, a.w_ms, a.snr, a.p, a.sinir)
    print(f"{n} vektör koşuldu, {time.time() - t:.0f} s -> {yol}")
