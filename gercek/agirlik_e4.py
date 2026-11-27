"""E4 (67. dal; not docs/superpowers/specs/2026-11-26-agirlik-e4-not.md): yayımlanan donmuş CNN ağırlıklarıyla (40. dalda
Drive'a kaydedilen ag_arecibo_*.pt, colab/agirlik_e4.py ile .npz'ye çevrildi) Arecibo adaylarının çapraz puanları 18. dalın
protokolüyle değerlendirilir: gün eşiği, katalog eşleşmesi, S5. Neden: manşetteki 119/133'ün ağırlıkları kaydedilmemişti; aynı
tarifle eğitilmiş ve yayımlanan ağırlıklarla sonucun tekrarlanabilir bir sürümü. Bağlı: gercek.derin_ag_analiz.
"""
from __future__ import annotations

import json
import os
import sys

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KLASOR = os.path.join(KOK, "data", "gercek", "derin_ag")


def degerlendir_puan(puan: np.ndarray) -> dict:
    from gercek.dunya_analiz import _oku
    from gercek.derin_ag_analiz import degerlendir, maskeler
    from gercek.katalog import katalog_oku
    from gercek.zemin_yarisi import _sureler_yollar
    sureler, _ = _sureler_yollar()
    eski = _oku(os.path.join(KOK, "data", "gercek", "siniflandirici_svd_prizma", "kume.csv"))
    R = np.load(os.path.join(KLASOR, "resimler.npz"), allow_pickle=False)
    maskeli = np.load(os.path.join(KLASOR, "meta.npz"))["maskeli"]
    return degerlendir(R, maskeli, np.nan_to_num(np.asarray(puan, float)), katalog_oku(), sureler, maskeler(eski, sureler))


def calistir() -> dict:
    P = np.load(os.path.join(KLASOR, "puanlar_e4.npz"), allow_pickle=False)
    d = degerlendir_puan(P["tam"])
    eski = json.load(open(os.path.join(KLASOR, "sonuc.json"), encoding="utf-8"))["tam"]
    ortak = set(d["bulunan"]) & set(eski["bulunan"])
    out = {"bulunan": len(d["bulunan"]), "S5": d["S5"], "gunler": d["gunler"], "kayitli_bulunan": len(eski["bulunan"]),
           "ortak": len(ortak), "yalniz_yeni": len(set(d["bulunan"]) - set(eski["bulunan"])),
           "yalniz_kayitli": len(set(eski["bulunan"]) - set(d["bulunan"])), "torch": str(P["torch"]), "cihaz": str(P["cihaz"])}
    with open(os.path.join(KLASOR, "e4.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    return out


if __name__ == "__main__":
    print(json.dumps(calistir(), ensure_ascii=False, indent=1))
