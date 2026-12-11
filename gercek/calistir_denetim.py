"""Giriş noktasının kabul denetimi (ön kayıt 2026-12-11-calistir-onkayit.md): 31 Lovell dosyasında gercek/calistir.py çıktısı
81. dalın ileri sonuçlarıyla karşılaştırılır (C1 kilit, C2 aday listesi, C3 tek etiket + korunum, C4 24 patlama).
Bağlı: gercek.calistir çıktısı (data/calistir_lovell), data/zincir81, gercek.zincir_sinav.
Kullanım: py -I -X utf8 gercek/calistir_denetim.py [data/calistir_lovell]
"""
from __future__ import annotations

import json
import os
import sys

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, KOK)


def denetle(klasor: str) -> dict:
    from gercek.lovell_deney import dosyalar
    from gercek.standart_72 import TOL_S
    from gercek.zincir_bas import ayni_adaylar
    from gercek.zincir_sinav import baglam, kararlar
    R = json.load(open(os.path.join(klasor, "rapor.json"), encoding="utf-8"))
    ad = {os.path.splitext(os.path.basename(e["tam"]))[0]: e["ad"] for e in dosyalar()}
    D = R["dosyalar"]
    z78 = json.load(open(os.path.join(KOK, "data", "zincir78", "sonuc.json"), encoding="utf-8"))["kol"]
    o: dict = {}
    # C1
    kabul = [k for k, v in D.items() if v["kabul"]]
    degismedi = [k for k in kabul if D[k].get("degismedi")]
    o["C1"] = {"kabul": len(kabul), "degismedi": len(degismedi),
               "karar": "TUTTU" if len(kabul) == 31 and len(degismedi) == 31 else "TUTMADI"}
    # C2
    fark = []
    for k in kabul:
        a = json.load(open(os.path.join(klasor, "is", f"{k}_ileri.json"), encoding="utf-8"))["kayit"]
        b = json.load(open(os.path.join(KOK, "data", "zincir81", "is", f"tara_{ad[k]}_ileri.json"), encoding="utf-8"))["kayit"]
        if not ayni_adaylar(a, b):
            fark.append(k)
    o["C2"] = {"fark_dosya": fark, "karar": "TUTTU" if not fark else "TUTMADI"}
    # C3
    A = [(k, a) for k in kabul for a in D[k]["adaylar"]]
    tek = all(a["etiket"] in ("tespit", "K1", "K2", "K3", "K4") for _, a in A)
    o["C3"] = {"aday": len(A), "tek_etiket": tek, "korunum": R["korunum_en_buyuk"],
               "karar": "TUTTU" if tek and R["korunum_en_buyuk"] <= 1e-10 else "TUTMADI"}
    # C4: 24 sınama patlaması; Y_S kararı rapordaki sınıf ve S/N'den, donmuş Y_S eşikleriyle
    B = baglam()
    ters = {v: k for k, v in ad.items()}

    def bul(f):
        return int(sum(any(f(a) and ters.get(s["dosya"]) == k and abs(a["t_s"] - s["t_s"]) <= TOL_S for k, a in A)
                       for s in B["liste"]))
    nE = bul(lambda a: a["gecti"])
    nS = bul(lambda a: a["snr"] >= z78["Y_S"]["esik"][a["sinif"]])
    nSk = bul(lambda a: a["snr"] >= z78["Y_S"]["kuresel_esik"])
    o["C4"] = {"Y_E": nE, "Y_S": nS, "Y_S_kuresel": nSk, "karar": "TUTTU" if nE == 24 and nS >= 22 else "TUTMADI"}
    # betimleyici: 81'in son etiketleriyle uyuşmazlık
    uy, top = 0, 0
    for k in kabul:
        for a in D[k]["adaylar"]:
            r = {"t_s": a["t_s"], "dm": a["dm"], "snr": a["snr"], "kova": a["kova"],
                 "testler": next(c["testler"] for c in json.load(open(os.path.join(klasor, "is", f"{k}_ileri.json"),
                                                                       encoding="utf-8"))["kayit"] if c["t_s"] == a["t_s"])}
            top += 1
            uy += kararlar(B, ad[k], r)["etiket"] == a["etiket"]
    o["betimleyici"] = {"aday": top, "81_ile_ayni_etiket": uy, "K4": R["k4"], "terfi": len(R["terfi_onerileri"]),
                        "fikir": [{"dosya": f["dosya"], "t_s": f["t_s"], "karar": f.get("karar")} for f in R.get("fikir", [])]}
    return o


if __name__ == "__main__":
    k = sys.argv[1] if len(sys.argv) > 1 else os.path.join(KOK, "data", "calistir_lovell")
    print(json.dumps(denetle(k), ensure_ascii=False, indent=1, default=float))
