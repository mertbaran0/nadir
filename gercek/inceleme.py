"""Katalog dışı adayların incelemesi: (1) galeri — katalog dışı adaylar, katalogla eşleşen en zayıf darbeler (kıyas) ve
sınıflandırıcıyı en çok yanıltan ters adaylar (kesin yanlış) yan yana; (2) sayısal: her adayın özellik vektörünün, tutulan
günün eşleşen darbelerine mi yoksa ters adaylarına mı daha yakın olduğu (standartlaştırılmış uzayda en yakın komşu oranı).
Görsel yorum fiziksel kanıt değildir. Bağlı: gercek.gorsel, gercek.siniflandirici, gercek.egitim_kumesi, gercek.kesit.
"""
from __future__ import annotations

import glob
import json
import os
import sys

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np

from gercek.aday_ozellik import OZELLIKLER
from gercek.egitim_kumesi import YARIM_PENCERE_S, kume_oku
from gercek.gorsel import galeri, gri_png, panel
from gercek.katalog import katalog_oku
from gercek.kesit import ham_kesit, hazirla
from gercek.kiyas import Aday, eslestir
from gercek.siniflandirici import egit, puan_esigi, puanla
from moduller.rf.okuyucu import FilDosyasi

CIKTI = os.path.join("data", "gercek", "inceleme")


def _img(dosya, t_s, dm, w_s, yon, yontem="zdmf"):
    x, geo = ham_kesit(dosya, t_s - YARIM_PENCERE_S, t_s + YARIM_PENCERE_S)
    z, m = hazirla(x, geo, yon, yontem=yontem)
    o = int(round(YARIM_PENCERE_S / geo.tsamp_s))
    if yon == "ters":
        o = z.shape[1] - 1 - o
    w = max(int(round(w_s / geo.tsamp_s)), 1)
    return panel(z, geo, m, dm, o, w)


def _yakinlik(x, darbe, yanlis) -> float:
    """k = 5 en yakın komşudan darbe olanların oranı (standartlaştırılmış özellik uzayında)."""
    X = np.vstack([darbe, yanlis])
    etiket = np.r_[np.ones(len(darbe)), np.zeros(len(yanlis))]
    ort, sap = X.mean(0), X.std(0) + 1e-12
    d = np.linalg.norm((X - ort) / sap - (x - ort) / sap, axis=1)
    return float(etiket[np.argsort(d)[:5]].mean())


def calistir(yontem: str = "zdmf") -> dict:
    """yontem != zdmf (13. dal): siniflandirici_<yontem> kümesi, çıktı inceleme_<yontem>."""
    cikti = CIKTI if yontem == "zdmf" else os.path.join("data", "gercek", f"inceleme_{yontem}")
    klasor = "siniflandirici" if yontem == "zdmf" else f"siniflandirici_{yontem}"
    os.makedirs(cikti, exist_ok=True)
    rows = kume_oku(os.path.join("data", "gercek", klasor, "kume.csv"))
    kat = katalog_oku()
    dosyalar = {os.path.basename(y).split("_")[1]: FilDosyasi(y)
                for y in glob.glob(os.path.join("data", "gercek", "acik", "**", "*.fil"), recursive=True)}
    ogeler, sayisal = [], []
    for g, dosya in sorted(dosyalar.items()):
        olcek, m, T, _ = egit([r for r in rows if r["gun"] != g])
        ters = [r for r in rows if r["gun"] == g and r["kaynak"] == "ters_aday"]
        ileri = [r for r in rows if r["gun"] == g and r["kaynak"] == "ileri_aday"]
        p_t, p_i = puanla((olcek, m, T), ters), puanla((olcek, m, T), ileri)
        esik = puan_esigi(p_t, dosya.sure_s / 3600)
        kabul = [(r, p) for r, p in zip(ileri, p_i) if p >= esik]
        adaylar = [Aday(float(r["t_s"]), float(r["dm"]), float(r["w_s"]), float(r["snr"])) for r, _ in kabul]
        es = eslestir([d for d in kat if d.gun == g], adaylar)
        es_id = {id(v) for v in es.values()}
        darbe_X = np.array([[float(r[k]) for k in OZELLIKLER] for (r, _), a in zip(kabul, adaylar) if id(a) in es_id])
        yanlis_X = np.array([[float(r[k]) for k in OZELLIKLER] for r in ters])
        disi = [((r, p), a) for (r, p), a in zip(kabul, adaylar) if id(a) not in es_id]
        eslesen = sorted([((r, p), a) for (r, p), a in zip(kabul, adaylar) if id(a) in es_id], key=lambda q: q[1].snr)
        for (r, p), a in sorted(disi, key=lambda q: -q[1].snr):
            x = np.array([float(r[k]) for k in OZELLIKLER])
            yk = _yakinlik(x, darbe_X, yanlis_X)
            sayisal.append({"gun": g, "t_s": a.t_s, "dm": a.dm, "w_ms": a.w_s * 1e3, "snr": a.snr, "puan": float(p),
                            "darbe_komsu_orani": yk})
            img = _img(dosya, a.t_s, a.dm, a.w_s, "ileri", yontem)
            gri_png(os.path.join(cikti, f"disi_{g}_{a.t_s:.3f}.png"), img)
            ogeler.append({"grup": "Katalog dışı adaylar (hipotez)", "img": img,
                           "baslik": f"{g} t={a.t_s:.2f}s DM={a.dm:.1f} W={a.w_s*1e3:.1f}ms S/N={a.snr:.1f}<br>"
                                     f"puan={p:.3f} darbe-komşu={yk:.1f}"})
        for (r, p), a in eslesen[:6]:
            img = _img(dosya, a.t_s, a.dm, a.w_s, "ileri", yontem)
            gri_png(os.path.join(cikti, f"katalog_{g}_{a.t_s:.3f}.png"), img)
            ogeler.append({"grup": "Kıyas: katalogla eşleşen en zayıf darbeler", "img": img,
                           "baslik": f"{g} t={a.t_s:.2f}s DM={a.dm:.1f} S/N={a.snr:.1f} puan={p:.3f}"})
        for i in np.argsort(-p_t)[:4]:
            r = ters[i]
            img = _img(dosya, float(r["t_s"]), float(r["dm"]), float(r["w_s"]), "ters", yontem)
            gri_png(os.path.join(cikti, f"ters_{g}_{i}.png"), img)
            ogeler.append({"grup": "Kıyas: sınıflandırıcıyı en çok yanıltan ters adaylar (kesin yanlış)", "img": img,
                           "baslik": f"{g} DM={float(r['dm']):.1f} S/N={float(r['snr']):.1f} puan={p_t[i]:.3f}"})
    galeri(ogeler, os.path.join(cikti, "galeri.html"), "FRB 121102 — katalog dışı aday incelemesi")
    with open(os.path.join(cikti, "sayisal.json"), "w", encoding="utf-8") as f:
        json.dump(sayisal, f, ensure_ascii=False, indent=1)
    return {"sayisal": sayisal}


if __name__ == "__main__":
    s = calistir(sys.argv[1] if len(sys.argv) > 1 else "zdmf")["sayisal"]
    for x in s:
        print(x["gun"], round(x["t_s"], 2), round(x["dm"], 1), round(x["w_ms"], 1), round(x["snr"], 1),
              "puan", round(x["puan"], 3), "darbe-komsu", x["darbe_komsu_orani"])
