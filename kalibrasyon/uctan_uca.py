"""Uçtan uca kalibrasyon: aday (üstünlük, gecikme) eşik çiftleriyle korumalı zinciri KIYASTAN FARKLI tohumlu bir
kalibrasyon kümesinde çalıştırır; doğrudan kıyas ölçütlerini (doğru geri kazanım, yenme, şişme, kalan parazit) ölçer.
Olay tabanlı ROC darbe+parazit karışık olayları göremiyordu (saf darbe kümesi); bu yöntem görür.
Bağlı: kiyas (ölçütler, 8 bit), sentetik (ızgara), moduller.rf.
"""
from __future__ import annotations

import csv
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import dataclasses

from kiyas.kosu import _sekiz_bit
from kiyas.olcum import darbe_snr, kalan_parazit
from kiyas.yontemler import rf_korumali
from moduller.rf.modul import RFGeometri
from sentetik.calistir import izgara_ac
from sentetik.fizik import dm_gecikme_s
from sentetik.uretec import uret

ADAYLAR = [(0.10, 2.0), (0.10, 1.0), (0.15, 1.25), (0.15, 0.25), (0.20, 1.0), (0.30, 0.75)]
KALIBRASYON_TOHUMU = 7777  # kıyas 2026 kullandı; eşikler test verisine göre ayarlanmasın


def _vektor(args):
    kimlik, ayar = args
    o = ayar.olcek
    geo = RFGeometri(o.tsamp_s, tuple(o.frekanslar_mhz))
    s = uret(ayar)
    ref = uret(dataclasses.replace(ayar, k1=(), k2=()))
    x8, r8 = _sekiz_bit(s.veri[0]), _sekiz_bit(ref.veri[0])
    d = ayar.darbeler[0]
    varis = s.gercek["darbeler"][0]["varis_s"]
    snr_ref = [darbe_snr(r8, geo, d.dm, t, d.genislik_s) for t in varis]
    iz = (d.genislik_s + float(dm_gecikme_s(d.dm, geo.f[-1:], geo.f[0])[0])) / o.tsamp_s
    pen = [(int(t / o.tsamp_s) - int(iz), int(t / o.tsamp_s) + int(2 * iz) + 2) for t in varis]
    out = []
    for u, g in ADAYLAR:
        y = rf_korumali(x8, geo, esikler=(u, g))
        kp = kalan_parazit(y, o.tsamp_s, haric=pen)
        for i, t in enumerate(varis):
            out.append({"kimlik": kimlik, "dm": d.dm, "w_ms": round(d.genislik_s * 1000, 6), "ustunluk": u,
                        "gecikme": g, "darbe": i, "snr_ref": snr_ref[i],
                        "snr": darbe_snr(y, geo, d.dm, t, d.genislik_s), "kalan_parazit": kp})
    return out


def kalibrasyon_kumesi() -> list:
    with open(os.path.join("ayarlar", "hombal2026.json"), encoding="utf-8") as f:
        iz = json.load(f)
    iz["ana_tohum"] = KALIBRASYON_TOHUMU
    secili = {0, 4, 5, 6, 13, 14, 19}  # parazitsiz + geniş bant ağırlıklı senaryolar (kayıpların görüldüğü yer)
    return [(k, a) for k, a in izgara_ac(iz)
            if a.darbeler[0].dm in (10.0, 20.0, 100.0) and a.darbeler[0].genislik_s in (0.008, 0.04)
            and a.darbeler[0].snr == 42.4 and int(k.rsplit("_p", 1)[-1]) in secili]


if __name__ == "__main__":
    os.makedirs(os.path.join("data", "kalibrasyon"), exist_ok=True)
    yol = os.path.join("data", "kalibrasyon", "uctan_uca.csv")
    # Sürdürülebilir: tamamı (tüm adaylar × 6 darbe) yazılmış vektörler atlanır; yarım kalanlar baştan koşulur
    biten = set()
    if os.path.isfile(yol):
        from collections import Counter
        with open(yol, encoding="utf-8") as f:
            say = Counter(r["kimlik"] for r in csv.DictReader(f))
        biten = {k for k, n in say.items() if n == len(ADAYLAR) * 6}
    isler = [ia for ia in kalibrasyon_kumesi() if ia[0] not in biten]
    yeni = not os.path.isfile(yol)
    with open(yol, "a", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["kimlik", "dm", "w_ms", "ustunluk", "gecikme", "darbe", "snr_ref", "snr",
                                          "kalan_parazit"])
        if yeni:
            w.writeheader()
        from araclar.surec import surec_sayisi
        with ProcessPoolExecutor(max_workers=surec_sayisi()) as ex:
            for satirlar in ex.map(_vektor, isler):
                w.writerows(satirlar)
                f.flush()
    print("yazildi", yol, len(isler), "vektor")
