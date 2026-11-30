"""74. dal (ön kayıt docs/superpowers/specs/2026-11-28-merdiven-74-onkayit.md): standart araçlara hangi işlem adımının yardım
ettiği (Heimdall + FETCH merdiveni L0–L3, temiz görüntülü FETCH) ve sıfır dünyaların fiziksel bir boşla (negatif DM = zaman
tersi ileri veri) karşılaştırılması. Bağlı: gercek.standart_72, gercek.f4_standart, gercek.dunya_analiz,
cekirdek.kalibrasyon_denetci, gercek.geri_bulma.
"""
from __future__ import annotations

import csv
import json
import os
import sys

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CIKTI = os.path.join(KOK, "data", "merdiven74")
BASAMAK = ("L0", "L1", "L2", "L3")


def fiziksel_bos(rows: list[dict], esik: float, sureler: dict, ar: dict, n_T: int = 8) -> dict:
    """rows: rol "R" (negatif DM ileri veri) ve "T" (eşik dünyaları), dosya, t_s, puan. Maske dışı eşik üstü sayılar; iki
    hızın %95 Garwood aralıkları örtüşürse TUTTU (P1/P2)."""
    from cekirdek.kalibrasyon_denetci import poisson_araligi
    from gercek.dunya_analiz import icinde, maskeli_sure
    acik = lambda r: not icinde(r["t_s"], ar[r["dosya"]])
    tum = sum(maskeli_sure(s, ar[f]) for f, s in sureler.items()) / 3600
    kR = sum(1 for r in rows if r["rol"] == "R" and acik(r) and r["puan"] >= esik)
    kT = sum(1 for r in rows if r["rol"] == "T" and acik(r) and r["puan"] >= esik)
    a, b = (x / tum for x in poisson_araligi(kR))
    c, d = (x / (tum * n_T) for x in poisson_araligi(kT))
    return {"esik": esik, "R_ustu": kR, "R_saat": tum, "T_ustu": kT, "T_saat": tum * n_T, "R_aralik_sa": [a, b],
            "T_aralik_sa": [c, d], "karar": "TUTTU" if a <= d and c <= b else "TUTMADI"}


def kapi(eski: np.ndarray, yeni: np.ndarray) -> dict:
    """Yeni, eskiden çok bulur: tek yönlü kesin McNemar P < 0.05."""
    from gercek.geri_bulma import mcnemar_tek_yonlu
    eski, yeni = np.asarray(eski, bool), np.asarray(yeni, bool)
    p = mcnemar_tek_yonlu(eski, yeni)
    return {"yalniz_yeni": int(np.sum(yeni & ~eski)), "yalniz_eski": int(np.sum(eski & ~yeni)), "P_tek": float(p),
            "karar": "TUTTU" if p < 0.05 else "TUTMADI"}


def R_ileriye(R: list[dict], onbellek: str | None = None) -> list[dict]:
    """R ailesi (zaman ters) adaylarının zamanı ters parçanın içinden yazılır; maske ileri zamanda olduğu için
    gercek.lovell_ag.R_ileri_zamanlar ile ileri zamana çevrilir (hakem raporu 5, Bulgu 3; 30 Kasım erratumu). Ham veri
    yoksa önbellekten (data/merdiven74/R_ileri.json: dosya|t_ham → ileri t) okunur."""
    from gercek import lovell_ag
    onbellek = onbellek or os.path.join(CIKTI, "R_ileri.json")
    anahtar = [f"{r['dosya']}|{r['t_s']!r}" for r in R]
    try:
        t = lovell_ag.R_ileri_zamanlar(np.array([r["dosya"] for r in R]), np.array([r["t_s"] for r in R], float),
                                       np.array([r["w_s"] for r in R], float))
        os.makedirs(os.path.dirname(onbellek), exist_ok=True)
        with open(onbellek, "w", encoding="utf-8") as f:
            json.dump(dict(zip(anahtar, map(float, t))), f, indent=0)
    except (FileNotFoundError, OSError, KeyError):
        o = json.load(open(onbellek, encoding="utf-8"))
        t = [o[k] for k in anahtar]
    return [dict(r, t_ham=r["t_s"], t_s=float(x)) for r, x in zip(R, t)]


def b_kismi() -> dict:
    """Bölüm B (yerel): 72. dal eşiklerinde (S 7.69, N 0.982) negatif DM ileri adaylar ile d33–d40 karşılaştırması."""
    from gercek.f4_standart import _ortak, maske, satirlar
    from gercek.standart_72 import satirlar_yontemler
    sureler, _, _ = _ortak()
    tum = satirlar()
    ar = maske([r for r in tum if r["kaynak"] == "aday"], sureler)
    s72 = json.load(open(os.path.join(KOK, "data", "standart72", "sonuc.json"), encoding="utf-8"))["yontem"]
    R = R_ileriye([r for r in tum if r["rol"] == "R" and r["kaynak"] == "aday"])   # 30 Kasım: ileri zaman (erratum)
    Y = satirlar_yontemler()
    out = {}
    for kapi_ad, ad, anahtar in (("P1", "S", "snr"), ("P2", "N", "pA")):
        rows = [dict(r, rol="R", puan=r[anahtar]) for r in R] + [r for r in Y[ad] if r["rol"] == "T"]
        out[kapi_ad] = {"yontem": ad, **fiziksel_bos(rows, s72[ad]["sinama"]["esik"], sureler, ar)}
    os.makedirs(CIKTI, exist_ok=True)
    out["not"] = "30 Kasım 2026 erratumu: R zamanları ileri zamana çevrildi; ilk koşu b_sonuc_ilk.json"
    with open(os.path.join(CIKTI, "b_sonuc.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1, default=float)
    return out


def a_kismi() -> dict:
    """Bölüm A (Colab çıktıları data/merdiven74/s74_H.csv [basamak, dosya, dunya, t_s, dm, snr, genislik, a] ve s74_Ft.csv
    [idx, a]): her basamağın ve Ft'nin eşik/kalibrasyon/bulunanı; R0, M1–M4."""
    from gercek.f4_standart import _ortak, maske, satirlar
    from gercek.standart_72 import rol, satirlar_yontemler, yontem
    sureler, liste, _ = _ortak()
    ar = maske([r for r in satirlar() if r["kaynak"] == "aday"], sureler)
    TS = 768e-6
    H = list(csv.DictReader(open(os.path.join(CIKTI, "s74_H.csv"), encoding="utf-8")))
    sat = {b: [{"dosya": r["dosya"], "rol": rol(int(r["dunya"])), "t_s": float(r["t_s"]), "dm": float(r["dm"]),
                "puan": float(r["a"]), "yg": float(r["genislik"]) * TS / 2} for r in H if r["basamak"] == b] for b in BASAMAK}
    Ft = {r["idx"]: float(r["a"]) for r in csv.DictReader(open(os.path.join(CIKTI, "s74_Ft.csv"), encoding="utf-8"))}
    Y = satirlar_yontemler()
    sat["Ft"] = [dict(r, puan=Ft[r["idx"]]) for r in Y["N"] if r["idx"] in Ft]
    sat["F"] = Y["F_a"]
    sat["H72"] = Y["H_a"]
    d = {k: yontem(v, liste["sinama"], sureler, ar) for k, v in sat.items()}
    out = {"yontem": {k: {x: y for x, y in v.items() if x != "_bul"} | {"_bul": v["_bul"].tolist()} for k, v in d.items()}}
    ayni = bool(np.array_equal(d["L3"]["_bul"], d["H72"]["_bul"]))
    out["R0"] = {"L3": d["L3"]["bulunan"], "H72": d["H72"]["bulunan"], "ayni_kume": ayni, "karar": "TUTTU" if ayni else "TUTMADI"}
    for no, (e, y) in (("M1", ("L0", "L1")), ("M2", ("L1", "L2")), ("M3", ("L2", "L3")), ("M4", ("F", "Ft"))):
        out[no] = {"eski": e, "yeni": y, **kapi(d[e]["_bul"], d[y]["_bul"]),
                   "kalibrasyon_P": [d[e]["p_kalibrasyon"], d[y]["p_kalibrasyon"]]}
    with open(os.path.join(CIKTI, "a_sonuc.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1, default=float)
    return out



YONTEM_ML = ("L0", "L1", "L2", "L3", "Ft", "F", "H72")


def matlab_girdisi(hedef: str | None = None) -> str:
    """MATLAB çapraz denetimi (matlab/merdiven74_capraz.m) girdisi: her yöntem için <ad>.csv [rol (1 T, 2 C, 3 ileri),
    açık (maske dışı), dosya no, t_s, puan, yarım kutu s]; liste.csv (sınama: dosya no, t_s); parametre.csv (bir dünyanın
    maskeli saati); beklenen_py.csv (eşik, bulunan, T_ustu, C_ustu, kalibrasyon P; YONTEM_ML sırası); ciftler.csv
    (M1–M4: eski no, yeni no [1 tabanlı], yalnız yeni, yalnız eski, tek yönlü McNemar P)."""
    from gercek.dunya_analiz import icinde, maskeli_sure
    from gercek.f4_standart import _ortak, maske, satirlar
    from gercek.standart_72 import rol, satirlar_yontemler, yontem
    hedef = hedef or os.path.join(CIKTI, "matlab")
    os.makedirs(hedef, exist_ok=True)
    sureler, liste, _ = _ortak()
    ar = maske([r for r in satirlar() if r["kaynak"] == "aday"], sureler)
    no = {f: i + 1 for i, f in enumerate(sorted(sureler))}
    TS = 768e-6
    H = list(csv.DictReader(open(os.path.join(CIKTI, "s74_H.csv"), encoding="utf-8")))
    sat = {b: [{"dosya": r["dosya"], "rol": rol(int(r["dunya"])), "t_s": float(r["t_s"]), "puan": float(r["a"]),
                "yg": float(r["genislik"]) * TS / 2} for r in H if r["basamak"] == b] for b in BASAMAK}
    Ft = {r["idx"]: float(r["a"]) for r in csv.DictReader(open(os.path.join(CIKTI, "s74_Ft.csv"), encoding="utf-8"))}
    Y = satirlar_yontemler()
    sat["Ft"] = [dict(r, puan=Ft[r["idx"]]) for r in Y["N"] if r["idx"] in Ft]
    sat["F"], sat["H72"] = Y["F_a"], Y["H_a"]
    kod = {"T": 1, "C": 2, "ileri": 3}
    bek, bul = [], {}
    for ad in YONTEM_ML:
        rows = [r for r in sat[ad] if r["rol"] in kod]
        np.savetxt(os.path.join(hedef, f"{ad}.csv"), [[kod[r["rol"]], 0 if icinde(r["t_s"], ar[r["dosya"]]) else 1,
                   no[r["dosya"]], r["t_s"], r["puan"], r.get("yg", 0.0)] for r in rows], delimiter=",", fmt="%.17g")
        d = yontem(rows, liste["sinama"], sureler, ar)
        bul[ad] = d["_bul"]
        bek.append([d["esik"], d["bulunan"], d["T_ustu"], d["C_ustu"], d["p_kalibrasyon"]])
    np.savetxt(os.path.join(hedef, "beklenen_py.csv"), bek, delimiter=",", fmt="%.17g")
    ci = []
    for e, y in (("L0", "L1"), ("L1", "L2"), ("L2", "L3"), ("F", "Ft")):
        k = kapi(bul[e], bul[y])
        ci.append([YONTEM_ML.index(e) + 1, YONTEM_ML.index(y) + 1, k["yalniz_yeni"], k["yalniz_eski"], k["P_tek"]])
    np.savetxt(os.path.join(hedef, "ciftler.csv"), ci, delimiter=",", fmt="%.17g")
    np.savetxt(os.path.join(hedef, "liste.csv"), [[no[b["dosya"]], b["t_s"]] for b in liste["sinama"]], delimiter=",",
               fmt="%.17g")
    np.savetxt(os.path.join(hedef, "parametre.csv"), [[sum(maskeli_sure(s, ar[f]) for f, s in sureler.items()) / 3600]],
               delimiter=",", fmt="%.17g")
    return hedef


if __name__ == "__main__":
    kip = sys.argv[1] if len(sys.argv) > 1 else "b"
    if kip == "matlab":
        print(matlab_girdisi())
        sys.exit()
    o = b_kismi() if kip == "b" else a_kismi()
    print(json.dumps({k: v for k, v in o.items() if k != "yontem"}, ensure_ascii=False, indent=1, default=float))
