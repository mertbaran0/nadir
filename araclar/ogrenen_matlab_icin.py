"""Öğrenen puanlayıcıyı (23. dal) MATLAB'da bağımsız doğrulamak için: her sınama katı için, sınanan günün gerçek
adaylarından ve sıfır dünya adaylarından ham özellikler (X) ile Python'un çıktıları (ikili olasılık P, açık küme payı U,
öğrenen dağılımı, kural dağılımı, birleşik dağılım) CSV'ye yazılır. Model paketleri zaten JSON
(data/gercek/ogrenen/model_sina_*.json); eski MATLAB sürümlerinde jsondecode olmadığı için parametreler ayrıca düz CSV'ye
yazılır (model_<gün>_*.csv). matlab/ogrenen_dogrulama.m bunları dlmread ile okuyup her şeyi yeniden hesaplar.
Bağlı: gercek.ogrenen_puanlayici, cekirdek.ogrenme, cekirdek.puanlayici.
"""
from __future__ import annotations

import os
import sys

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np

from cekirdek.ogrenme import model_yukle
from cekirdek.puanlayici import UNKNOWN, OgrenenPuanlayici, RuleBasedScorer
from gercek import ogrenen_puanlayici as O

# CSV sütun sırası: dağılımlar bu üç ada göre yazılır (öbür imzaların payı kapsam dışı ve sıfır sayılır)
ADLAR = ("yanlis_alarm", "frb_tek_darbe", UNKNOWN)


def disa_aktar(cikti: str, n_dunya: int = 300, tohum: int = 0) -> list[dict]:
    os.makedirs(cikti, exist_ok=True)
    yaz = lambda ad, a: np.savetxt(os.path.join(cikti, ad), np.atleast_2d(a), fmt="%.17g", delimiter=",")
    V = O.veri_yukle()
    rng = np.random.default_rng(tohum)
    ozet = []
    for g in ("57644", "57645"):
        paket = model_yukle(os.path.join(O.CIKTI, f"model_sina_{g}.json"))
        ileri = O._sec(V["ileri"], g)
        dz = O._sec(V["dunya"], g, O.C_YON)
        dz = [dz[i] for i in rng.choice(len(dz), min(n_dunya, len(dz)), replace=False)]
        rows = ileri + dz
        X = O._X(rows)
        z = paket["olcek"].donustur(X)
        P = paket["model"].olasilik(z, paket["sicaklik"])
        U = paket["acik_kume"].bilinmiyor(z)
        og = OgrenenPuanlayici(O._bilesen_ozelligi, paket)
        bir = O.birlesik(paket)
        kural = RuleBasedScorer()
        dag = lambda pu: np.array([[pu.score(O.aday_bileseni(r), O.IMZALAR).get(a, 0.0) for a in ADLAR] for r in rows])
        # kural dağılımının tamamı (birleşik hesap kapsam dışı imzaların payını da bilmeli): kapsam içi, kapsam dışı, BİLİNMİYOR
        K = []
        for r in rows:
            k = kural.score(O.aday_bileseni(r), O.IMZALAR)
            K.append([sum(v for a, v in k.items() if a in O.KAPSAM), sum(v for a, v in k.items() if a not in O.KAPSAM and a != UNKNOWN),
                      k[UNKNOWN], float(max((a for a in k if a != UNKNOWN), key=k.get) in O.KAPSAM)])
        m, a = paket["model"], paket["acik_kume"]
        # meta: [tür (0 lojistik, 1 MLP), sıcaklık, q_alt, q_ust]
        yaz(f"model_{g}_meta.csv", [0.0 if m.tur == "lojistik" else 1.0, paket["sicaklik"], a.q_alt, a.q_ust])
        yaz(f"model_{g}_ort.csv", paket["olcek"].ort)
        yaz(f"model_{g}_sap.csv", paket["olcek"].sap)
        yaz(f"model_{g}_merkez.csv", a.merkez)
        yaz(f"model_{g}_Sinv.csv", a.Sinv)
        if m.tur == "lojistik":
            yaz(f"model_{g}_W.csv", m.W)
            yaz(f"model_{g}_b.csv", m.b)
        else:
            for ad in ("W1", "b1", "W2", "b2"):
                yaz(f"model_{g}_{ad}.csv", getattr(m, ad))
        yaz(f"X_{g}.csv", X)
        # 26. dal: asimetrik yabancılık (tavan; sınırsız = 1e300). Beklenen U, öğrenen/birleşik dağılım ve bayrak.
        pa = O.asimetrik_yap(model_yukle(os.path.join(O.CIKTI, f"model_sina_{g}.json")))
        yaz(f"model_{g}_tavan.csv", np.where(np.isfinite(pa["acik_kume"].tavan), pa["acik_kume"].tavan, 1e300))
        Ua = pa["acik_kume"].bilinmiyor(z)
        yaz(f"Uasim_{g}.csv", Ua.reshape(-1, 1))
        yaz(f"bayrak_{g}.csv", (U > Ua + 1e-9).astype(float).reshape(-1, 1))
        yaz(f"ogrenen_asim_{g}.csv", dag(OgrenenPuanlayici(O._bilesen_ozelligi, pa)))
        yaz(f"birlesik_asim_{g}.csv", dag(O.birlesik(pa)))
        yaz(f"P_{g}.csv", P)
        yaz(f"U_{g}.csv", U.reshape(-1, 1))
        yaz(f"ogrenen_{g}.csv", dag(og))
        yaz(f"kural_{g}.csv", np.array(K))
        yaz(f"birlesik_{g}.csv", dag(bir))
        ozet.append({"gun": g, "n": len(rows), "n_ileri": len(ileri), "model": paket["model"].tur})
    return ozet


if __name__ == "__main__":
    for o in disa_aktar(os.path.join(O.KOK, "data", "gercek", "ogrenen", "matlab")):
        print(o)
