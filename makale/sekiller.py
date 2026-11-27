"""Makale şekillerini kayıtlı sonuç dosyalarından üretir (docs/makale/iskelet.md §6). Hiçbir yeni analiz yapmaz; yalnız
mevcut çıktıları çizer → docs/makale/sekiller/*.svg. Bağlı: makale.svg, moduller.parcacik.tumsek, gercek.katalog.
"""
from __future__ import annotations

import csv
import json
import os
import sys

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np

from makale import svg

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CIKTI = os.path.join(KOK, "docs", "makale", "sekiller")
D = lambda *p: os.path.join(KOK, "data", *p)


def _yaz(ad, icerik):
    with open(os.path.join(CIKTI, ad), "w", encoding="utf-8") as f:
        f.write(icerik)
    return ad


def s3_geri_bulma():
    esik = json.load(open(D("gercek", "svd", "ozet.json"), encoding="utf-8"))["yontem"]
    sat = list(csv.DictReader(open(D("gercek", "svd", "geri_bulma.csv"), encoding="utf-8")))
    duz = sorted({int(r["hedef_snr"]) for r in sat})
    ad = {"zdmf": "ZDMF", "svd_prizma": "SVD prizma", "svd_zdmf": "SVD + ZDMF"}
    seri = {}
    for y in ("zdmf", "svd_prizma", "svd_zdmf"):
        e = esik[y]["esik"]
        seri[ad[y]] = (duz, [np.mean([float(r["bulunan_snr"]) >= e for r in sat if r["yontem"] == y and int(r["hedef_snr"]) == d])
                             for d in duz])
    return _yaz("s3_geri_bulma.svg", svg.cizgi(seri, "Eklenen darbelerin bulunma oranı (saatte ≤ 1 yanlış alarm)",
                                                "Eklenen darbenin S/N'si", "Bulunma oranı", xticks=duz,
                                                yticks=[0, 0.25, 0.5, 0.75, 1.0]))


def s4_gelisim():
    et = ["ZDMF +\nsınıflandırıcı", "SVD prizma +\nsınıflandırıcı", "sıfır dünya\nMLP (keşif)", "CNN\nfrekans–zaman",
          "CNN + DM–zaman\n(röntgen)"]
    dg = [80, 93, 105, 100, 119]
    return _yaz("s4_gelisim.svg", svg.cubuk(et, dg, "Aynı yanlış alarm hızında bulunan katalog darbesi (133'ten)",
                                            "Bulunan darbe", y1=133, vurgu=4))


def s5_ornek_resimler():
    R = np.load(D("gercek", "derin_ag", "resimler.npz"))
    P = np.load(D("gercek", "derin_ag", "puanlar.npz"))
    gercek = int(np.flatnonzero((R["kaynak"] == "ekleme") & (R["snr"] > 9))[0])
    yanlis = int(np.flatnonzero((R["kaynak"] == "dunya_aday") & (np.nan_to_num(P["tam"]) < 0.01))[0])
    r = [R["X"][gercek][0], R["X"][gercek][1], R["X"][yanlis][0], R["X"][yanlis][1]]
    return _yaz("s5_ornek_resimler.svg", svg.isi([x.astype(float) for x in r],
                                                  ["eklenen darbe: frekans–zaman", "eklenen darbe: DM–zaman",
                                                   "kesin yanlış: frekans–zaman", "kesin yanlış: DM–zaman"],
                                                  "Ağın gördüğü iki resim (dikey: kanal / DM, yatay: zaman)", hucre=3))


def s6_dm_dagilimi():
    s = json.load(open(D("gercek", "derin_ag", "sonuc.json"), encoding="utf-8"))
    dis = np.array([a["dm"] for a in s["tam"]["katalog_disi"]])
    R = np.load(D("gercek", "derin_ag", "resimler.npz"))
    P = np.load(D("gercek", "derin_ag", "puanlar.npz"))
    M = np.load(D("gercek", "derin_ag", "meta.npz"))["maskeli"]
    es = {g: o["esik"] for g, o in s["tam"]["gunler"].items()}
    bc = {f"d{i}" for i in range(9, 25)}
    sec = np.array([k == "dunya_aday" and not m and y in bc and p >= es[g]
                    for g, k, y, p, m in zip(R["gun"], R["kaynak"], R["yon"], np.nan_to_num(P["tam"]), M)])
    kenar = np.arange(450, 652, 10)
    yan = np.histogram(R["dm"][sec], kenar)[0]
    return _yaz("s6_dm_dagilimi.svg", svg.histogram(
        kenar, {f"katalog dışı adaylar ({dis.size})": np.histogram(dis, kenar)[0],
                f"kesin yanlışlar ({int(sec.sum())}, aynı eşik)": yan},
        "Kabul edilen adayların DM dağılımı", "DM (pc/cm³)", "Aday sayısı", cizgiler=[(565.0, "FRB 121102")]))


def s7_kutle_spektrumu():
    from moduller.parcacik import tumsek as T
    d = T.oku(D("parcacik", "indirilen", "MuRun2010B.csv"))
    n = T.histogram(d["M"][T.zit_yuk(d)])
    kenar = np.exp(T.KENAR)
    ciz = [(m, ad) for ad, m in T.PDG.items()]
    return _yaz("s7_kutle_spektrumu.svg", svg.histogram(
        kenar, {"zıt yüklü müon çiftleri": n, "aynı yüklü (sıfır dünya)": T.histogram(d["M"][~T.zit_yuk(d)])},
        "CMS iki-müon kütle spektrumu (2010, açık veri)", "Değişmez kütle (GeV)", "Olay / kutu", cizgiler=ciz,
        xlog=True, ylog=True, xticks=[2, 3, 5, 10, 20, 50, 100]))


def s8_zayiflatma():
    s = json.load(open(D("parcacik", "sonuc", "sonuc.json"), encoding="utf-8"))["H11"]
    f = sorted(float(k) for k in s)
    seri = {a: (f, [s[str(x) if str(x) in s else f"{x:g}"]["bulunma"][a] for x in f])
            for a in ("J/psi", "psi(2S)", "Upsilon(1S)", "Z")}
    return _yaz("s8_zayiflatma.svg", svg.cizgi(seri, "Veri azaldıkça bulunma (20 rastgele alt örnek)", "Kullanılan veri oranı",
                                                "Bulunma oranı", xlog=True, xticks=[0.01, 0.03, 0.1, 0.3],
                                                yticks=[0, 0.25, 0.5, 0.75, 1.0]))


if __name__ == "__main__":
    os.makedirs(CIKTI, exist_ok=True)
    for fn in (s3_geri_bulma, s4_gelisim, s5_ornek_resimler, s6_dm_dagilimi, s7_kutle_spektrumu, s8_zayiflatma):
        print(fn())
