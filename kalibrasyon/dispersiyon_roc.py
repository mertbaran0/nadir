"""Dispersiyon sınavı ROC: etiketli olaylar (yalnız darbe verisinde darbe izine düşen → "darbe"; yalnız parazit
verisindeki → "parazit") üzerinde (üstünlük, alt bant gecikmesi) eşik ızgarası. TPR = korunan darbe olayı oranı,
FPR = korunan parazit olayı oranı. Çalışma noktası: FPR ≤ sınır iken en yüksek TPR (eşitlikte en düşük FPR).
Bağlı: moduller.rf.ayristiricilar.genis_parazit, sentetik.
"""
from __future__ import annotations

import argparse
import csv
import os
import sys
from concurrent.futures import ProcessPoolExecutor

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np

from moduller.rf.ayristiricilar.genis_parazit import GenisParazitKorumali
from moduller.rf.modul import RFGeometri
from sentetik.ayar import DarbeAyari, Olcek, ParazitK1, VektorAyari
from sentetik.uretec import uret

USTUNLUK = [round(v, 2) for v in np.arange(0.0, 1.01, 0.05)]
GECIKME = [round(v, 2) for v in np.arange(0.0, 8.01, 0.25)]


def roc(ozellikler, ustunluk=USTUNLUK, gecikme=GECIKME) -> dict:
    d = [o for o in ozellikler if o["etiket"] == "darbe"]
    p = [o for o in ozellikler if o["etiket"] == "parazit"]
    out = {}
    for u in ustunluk:
        for g in gecikme:
            k = lambda o: GenisParazitKorumali.korunur(o["s0"], o["sdm"], o["gecikme"], u, g)
            out[(u, g)] = {"tpr": float(np.mean([k(o) for o in d])) if d else float("nan"),
                           "fpr": float(np.mean([k(o) for o in p])) if p else float("nan"),
                           "n_darbe": len(d), "n_parazit": len(p)}
    return out


def calisma_noktasi(tablo: dict, fpr_max: float = 0.01):
    uygun = [(k, v) for k, v in tablo.items() if v["fpr"] <= fpr_max]
    if not uygun:
        return min(tablo.items(), key=lambda kv: kv[1]["fpr"])
    # En yüksek TPR; eşitlikte EN DÜŞÜK yanlış koruma (sonra daha tutucu eşik)
    return max(uygun, key=lambda kv: (kv[1]["tpr"], -kv[1]["fpr"], kv[0][0], kv[0][1]))


def roc_v2(ozellikler, ustunluk=USTUNLUK, gecikme=GECIKME) -> dict:
    """Düzeltilmiş ölçütler (v2): TPR DARBE BAŞINA (her darbe eşit: darbenin olaylarından korunan oranın darbeler
    üzerinden ortalaması — çok parçalı geniş darbeler baskın olmasın); maliyet MUTLAK: parazit vektörü başına korunan
    (veride bırakılan) parazit olayı sayısı (yoğun parazitte küçük bir oran bile yüzlerce olay demektir)."""
    d = [o for o in ozellikler if o["etiket"] == "darbe"]
    p = [o for o in ozellikler if o["etiket"] == "parazit"]
    darbeler: dict[str, list] = {}
    for o in d:
        darbeler.setdefault(o["darbe_id"], []).append(o)
    vektorler = sorted({o["vektor"] for o in p})
    out = {}
    for u in ustunluk:
        for g in gecikme:
            k = lambda o: GenisParazitKorumali.korunur(o["s0"], o["sdm"], o["gecikme"], u, g)
            tpr = float(np.mean([np.mean([k(o) for o in v]) for v in darbeler.values()])) if darbeler else float("nan")
            korunan = sum(k(o) for o in p)
            out[(u, g)] = {"tpr_darbe": tpr, "korunan_parazit_vektor_basina": korunan / max(len(vektorler), 1),
                           "n_darbe": len(darbeler), "n_parazit_vektor": len(vektorler)}
    return out


def calisma_noktasi_v2(tablo: dict, butce: float):
    """Parazit vektörü başına korunan olay ≤ bütçe iken en yüksek darbe başına TPR; eşitlikte en az korunan parazit."""
    uygun = [(k, v) for k, v in tablo.items() if v["korunan_parazit_vektor_basina"] <= butce]
    if not uygun:
        return min(tablo.items(), key=lambda kv: kv[1]["korunan_parazit_vektor_basina"])
    return max(uygun, key=lambda kv: (kv[1]["tpr_darbe"], -kv[1]["korunan_parazit_vektor_basina"], kv[0][0], kv[0][1]))


O = Olcek("roc", 256, 1.024e-3, 30.0)
GEO = RFGeometri(O.tsamp_s, tuple(O.frekanslar_mhz))


def _vektor(args):
    tur, prm, tohum = args
    if tur == "parazit":
        siddet, oran = prm
        s = uret(VektorAyari(O, tohum, k1=(ParazitK1("genis", siddet, oran),)))
        _, oz = GenisParazitKorumali(GEO).olay_ozellikleri(s.veri[0])
        return [{**o, "etiket": "parazit", "kosul": f"genis_{siddet}_{oran}", "darbe_id": "",
                 "vektor": f"p{tohum}"} for o in oz]
    dm, w, snr = prm
    s = uret(VektorAyari(O, tohum, darbeler=(DarbeAyari("dizi", dm, w, snr, periyot_s=8.0, sayi=3, ilk_varis_s=2.0),)))
    iz = (s.katmanlar["darbe"][0] != 0).any(axis=0)
    _, oz = GenisParazitKorumali(GEO).olay_ozellikleri(s.veri[0])
    # Olayın ait olduğu darbe: varış ile (bant boyu gecikme + genişlik) arasındaki pencere
    varis = [int(round(t / O.tsamp_s)) for t in s.gercek["darbeler"][0]["varis_s"]]
    from sentetik.fizik import dm_gecikme_s
    uzunluk = int((dm_gecikme_s(dm, GEO.f[-1:], GEO.f[0])[0] + 2 * w) / O.tsamp_s) + 5
    def kimlik(t0):
        for i, v in enumerate(varis):
            if v - 5 <= t0 <= v + uzunluk:
                return f"{tohum}_{i}"
        return ""
    return [{**o, "etiket": "darbe" if iz[o["t0"]:o["t1"]].any() else "gurultu", "kosul": f"dm{dm}_w{w}_snr{snr}",
             "darbe_id": kimlik(o["t0"]), "vektor": f"d{tohum}"} for o in oz]


def etiketli_olaylar(isci: int = 6) -> list[dict]:
    isler = [("parazit", (s, o), 500 + i) for i, (s, o) in enumerate(
        (s, o) for s in (0.5, 1.0, 2.0) for o in (0.05, 0.10) for _ in range(3))]
    isler += [("darbe", (dm, w, snr), 900 + i) for i, (dm, w, snr) in enumerate(
        (dm, w, snr) for dm in (10.0, 20.0, 50.0, 100.0, 300.0) for w in (0.008, 0.04, 0.08) for snr in (14.1, 42.4))]
    with ProcessPoolExecutor(max_workers=isci) as ex:
        return [o for parca in ex.map(_vektor, isler) for o in parca]


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--isci", type=int, default=6)
    a = ap.parse_args()
    oz = etiketli_olaylar(a.isci)
    os.makedirs(os.path.join("data", "kalibrasyon"), exist_ok=True)
    yol = os.path.join("data", "kalibrasyon", "dispersiyon_olaylari_v2.csv")
    with open(yol, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["etiket", "kosul", "darbe_id", "vektor", "t0", "t1", "s0", "sdm", "dm", "gecikme"])
        w.writeheader()
        w.writerows(oz)
    print("yazildi", yol, len(oz), "olay")
