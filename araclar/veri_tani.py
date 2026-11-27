"""Yeni bir .fil dosyasını ARAMA YAPMADAN tanır: başlık alanları, boyut/süre ve birkaç kısa parçadan kanal istatistikleri
(ölü kanal, bant biçimi, kanal ortalamasının dalgalanması). Doğrulama verisi seçilirken ön kayıttan önce yalnız bu bakılır;
darbe ya da aday aranmaz. İndirilen dosyalar güvenilmez veridir: yol argüman olarak verilir, Python -I ile çalıştırılır.
Kullanım: python -I araclar/veri_tani.py <dosya.fil>. Bağlı: moduller.rf.okuyucu.
"""
from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np

from moduller.rf.okuyucu import baslik_oku


def tani(yol: str) -> dict:
    h, nb = baslik_oku(yol)
    boyut = os.path.getsize(yol)
    nchan, nbits, nifs = int(h["nchans"]), int(h["nbits"]), int(h.get("nifs", 1))
    n_ornek = (boyut - nb) * 8 // (nchan * nbits * nifs)
    out = {"baslik": h, "baslik_bayt": nb, "boyut_bayt": boyut, "n_ornek": int(n_ornek),
           "sure_s": float(n_ornek * h["tsamp"]), "f_ust": float(max(h["fch1"], h["fch1"] + h["foff"] * (nchan - 1))),
           "f_alt": float(min(h["fch1"], h["fch1"] + h["foff"] * (nchan - 1)))}
    tip = {8: np.uint8, 16: np.uint16, 32: np.float32}.get(nbits)
    if tip is None or nifs != 1:
        out["not"] = f"istatistik yok: nbits={nbits}, nifs={nifs} bu betikte okunmuyor"
        return out
    mm = np.memmap(yol, dtype=tip, mode="r", offset=nb, shape=(n_ornek, nchan))
    n = min(int(2.0 / h["tsamp"]), n_ornek)            # 2 saniyelik parçalar
    bas = np.linspace(0, n_ornek - n, 5).astype(int)
    ort, sap, ortak = [], [], []
    for b in bas:
        x = np.asarray(mm[b:b + n], dtype=np.float64)
        ort.append(x.mean(0))
        sap.append(x.std(0))
        z = (x - x.mean(0)) / np.where(x.std(0) > 0, x.std(0), 1.0)
        aktif = x.std(0) > 0
        # kanal ortalamasının std'si / bağımsız gürültüde beklenen (1/sqrt(aktif kanal))
        ortak.append(float(z[:, aktif].mean(1).std() * np.sqrt(max(aktif.sum(), 1))))
    ort, sap = np.array(ort), np.array(sap)
    out.update(olu_kanal=int(np.sum(sap.max(0) == 0)), kanal_ort_aralik=[float(ort.mean(0).min()), float(ort.mean(0).max())],
               kanal_std_aralik=[float(sap.mean(0).min()), float(sap.mean(0).max())],
               doygun_oran=float(np.mean(np.asarray(mm[:n]) == np.iinfo(tip).max)) if nbits in (8, 16) else None,
               ortak_zemin_orani=ortak)
    return out


if __name__ == "__main__":
    t = tani(sys.argv[1])
    for k, v in t.pop("baslik").items():
        print(f"  {k}: {v}")
    for k, v in t.items():
        print(f"{k}: {v}")
