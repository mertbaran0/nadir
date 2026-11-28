"""F4 (70. dal; ön kayıt docs/superpowers/specs/2026-11-26-standart-araclar-f4-onkayit.md): motoru standart araçlarla (FETCH,
Heimdall + FETCH) Lovell'de aynı sıfır dünya hızında karşılaştırır. hazirla: Colab için motor adayları ve parlak maske
(data/f4/); degerlendir: Colab puanlarını 40. dalın kuralıyla (eşik dünyalarında saatte 1, ±0.05 s eşleşme) değerlendirir.
Bağlı: gercek (lovell_ag_analiz, lovell_deney, lovell, dunya_analiz, siniflandirici, geri_bulma), data/lovell/ag.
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
CIKTI = os.path.join(KOK, "data", "f4")
ROLLER = ("esik", "denetim", "ileri")
TOL_S = 0.05


def _lovell():
    V = np.load(os.path.join(KOK, "data", "lovell", "ag", "resimler_lovell.npz"))
    P = np.load(os.path.join(KOK, "data", "lovell", "ag", "puanlar_lovell_s2.npz"))   # 41. dal: aynı donmuş ağ, tüm satırlar
    return V, P


def satirlar() -> list[dict]:
    V, P = _lovell()
    return [{"idx": i, "dosya": str(V["dosya"][i]), "dunya": int(V["dunya"][i]), "rol": str(V["rol"][i]),
             "kaynak": str(V["kaynak"][i]), "t_s": float(V["t_s"][i]), "dm": float(V["dm"][i]), "w_s": float(V["w_s"][i]),
             "snr": float(V["snr"][i]), "grup": str(V["grup"][i]), "pA": float(P["pA"][i])} for i in range(len(V["rol"]))]


def maske(satir: list[dict], sureler: dict, maske_snr: float = 15.0, yari_s: float = 2.0) -> dict:
    """40. dal maskesi: motorun ileri taramasında S/N ≥ 15 adayların ±2 s'si, dosya başına."""
    from gercek.dunya_analiz import araliklar
    parlak = {}
    for r in satir:
        if r["kaynak"] == "aday" and r["rol"] == "ileri" and r["snr"] >= maske_snr:
            parlak.setdefault(r["dosya"], []).append(r["t_s"])
    return {f: araliklar(parlak.get(f, []), s, yari_s) for f, s in sureler.items()}


def degerlendir_maskeli(satir: list[dict], liste: list[dict], sureler: dict, ar: dict, anahtar: str, grup: str,
                        dunya_sayisi: dict) -> dict:
    """lovell_ag_analiz.degerlendir ile aynı kural, maske dışarıdan (iki hatta aynı maske). satir: dosya, rol, t_s, grup,
    anahtar. dunya_sayisi: {"esik": 8, "denetim": 4}."""
    from gercek.dunya_analiz import binom_cift_yonlu, icinde, maskeli_sure
    from gercek.siniflandirici import puan_esigi
    acik = lambda r: not icinde(r["t_s"], ar[r["dosya"]])
    tum = sum(maskeli_sure(s, ar[f]) for f, s in sureler.items()) / 3600
    sB, sC = tum * dunya_sayisi["esik"], tum * dunya_sayisi["denetim"]
    pB = np.array([r[anahtar] for r in satir if r["rol"] == "esik" and acik(r)], float)
    esik = puan_esigi(pB, sB, 1.0)
    kB = int(np.sum(pB >= esik))
    kC = int(sum(r[anahtar] >= esik for r in satir if r["rol"] == "denetim" and acik(r)))
    ileri = [r for r in satir if r["rol"] == "ileri" and r["grup"] == grup]
    tol = lambda r: TOL_S + r.get("yari_genislik_s", 0.0)     # Ek 3: Heimdall adayında + yarım kutu genişliği
    bul = np.array([any(r[anahtar] >= esik for r in ileri if r["dosya"] == b["dosya"] and abs(r["t_s"] - b["t_s"]) <= tol(r))
                    for b in liste], bool)
    return {"esik": float(esik), "bulunan": int(bul.sum()), "n": int(bul.size), "B_ustu": kB, "C_ustu": kC,
            "p_kalibrasyon": binom_cift_yonlu(kC, kB + kC, sC / (sB + sC)) if kB + kC else 1.0, "_bul": bul}


def mcnemar_iki_yonlu(a: np.ndarray, b: np.ndarray) -> tuple[int, int, float]:
    from gercek.yalniz_dm import mcnemar_iki_yonlu as m
    yalniz_a, yalniz_b = int(np.sum(a & ~b)), int(np.sum(b & ~a))
    return yalniz_a, yalniz_b, m(yalniz_a, yalniz_b)


SURELER = os.path.join(CIKTI, "sureler.json")


def _ortak():
    from gercek.lovell_ag_analiz import liste_grubu
    from gercek.lovell_deney import bolustur, dosyalar
    from moduller.rf.okuyucu import FilDosyasi
    es = dosyalar()
    if all(os.path.exists(e["tam"]) for e in es):
        sureler = {e["ad"]: FilDosyasi(e["tam"]).sure_s for e in es}
    else:                                   # paket: ham veri yok, süreler kayıttan (hakem raporu 4, B10)
        sureler = json.load(open(SURELER, encoding="utf-8"))
    on, sin = bolustur(es)
    return sureler, {"sinama": liste_grubu(sin), "on": liste_grubu(on)}, {e["ad"]: "on" for e in on} | {e["ad"]: "sinama" for e in sin}


def hazirla() -> str:
    """data/f4/adaylar.csv (motor adayları: eşik, denetim, ileri), data/f4/dosyalar.json (ad, özgün ad, grup)."""
    os.makedirs(CIKTI, exist_ok=True)
    sat = [r for r in satirlar() if r["kaynak"] == "aday" and r["rol"] in ROLLER]
    with open(os.path.join(CIKTI, "adaylar.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, ["idx", "dosya", "dunya", "rol", "t_s", "dm", "w_s", "snr", "grup"])
        w.writeheader()
        for r in sat:
            w.writerow({k: r[k] for k in w.fieldnames})
    _, _, grup = _ortak()
    es = json.load(open(os.path.join(KOK, "data", "lovell", "acik", "eslesme.json"), encoding="utf-8"))
    json.dump([{"yol": e["yol"], "ad": e["ozgun_ad"], "grup": grup.get(e["ozgun_ad"])} for e in es],
              open(os.path.join(CIKTI, "dosyalar.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return CIKTI


def motor_taban() -> dict:
    """Motorun donmuş ağı (pA) aynı sarmalayıcıyla: 40. dal sonucunu (sınama 24/24, K2 3/8) yeniden üretmeli."""
    sureler, liste, _ = _ortak()
    sat = [r for r in satirlar() if r["kaynak"] == "aday"]
    ar = maske(sat, sureler)
    return {g: degerlendir_maskeli(sat, liste[g], sureler, ar, "pA", g, {"esik": 8, "denetim": 4}) for g in ("sinama", "on")}


def _b_satirlari(grup: dict) -> list[dict]:
    """f4b.csv → değerlendirme satırları (dünya kimliğinden rol; Ek 3: yarım kutu genişliği)."""
    rol = lambda k: "ileri" if k == -1 else ("esik" if 9 <= k <= 16 else ("denetim" if 21 <= k <= 24 else "diger"))
    TSAMP = 256e-6                                                  # Lovell ham örnekleme (başlık)
    return [{"dosya": r["dosya"], "rol": rol(int(r["dunya"])), "t_s": float(r["t_s"]), "grup": grup.get(r["dosya"]),
             "fetch": float(r["prob"]), "yari_genislik_s": float(r["genislik"]) * TSAMP / 2}
            for r in csv.DictReader(open(os.path.join(CIKTI, "f4b.csv"), encoding="utf-8"))]


def matlab_girdisi(hedef: str | None = None) -> str:
    """MATLAB çapraz denetimi (matlab/f4_capraz.m) girdisi: motor/f4a/f4b.csv satırları [rol (1 eşik, 2 denetim, 3 ileri),
    açık (maske dışı), dosya no, t_s, puan, yarım genişlik s, grup (1 sınama, 2 ön)], liste.csv (sınama: dosya no, t_s),
    parametre.csv (maskeli saat), beklenen_py.csv (eşik, bulunan, B_ustu, C_ustu, yalnız motor, yalnız standart)."""
    from gercek.dunya_analiz import icinde, maskeli_sure
    hedef = hedef or os.path.join(CIKTI, "matlab")
    os.makedirs(hedef, exist_ok=True)
    sureler, liste, grup = _ortak()
    no = {f: i + 1 for i, f in enumerate(sorted(sureler))}
    motor_sat = [r for r in satirlar() if r["kaynak"] == "aday" and r["rol"] in ROLLER]
    ar = maske(motor_sat, sureler)
    prob = {int(r["idx"]): float(r["prob"]) for r in csv.DictReader(open(os.path.join(CIKTI, "f4a.csv"), encoding="utf-8"))}
    hatlar = {"motor": (motor_sat, "pA"), "f4a": ([dict(r, fetch=prob[r["idx"]]) for r in motor_sat], "fetch"),
              "f4b": ([r for r in _b_satirlari(grup) if r["rol"] in ROLLER], "fetch")}
    kod_rol, kod_grup = {"esik": 1, "denetim": 2, "ileri": 3}, {"sinama": 1, "on": 2}
    bek = []
    taban = degerlendir_maskeli(motor_sat, liste["sinama"], sureler, ar, "pA", "sinama", {"esik": 8, "denetim": 4})
    for ad, (sat, k) in hatlar.items():
        np.savetxt(os.path.join(hedef, f"{ad}.csv"), [[kod_rol[r["rol"]], 0 if icinde(r["t_s"], ar[r["dosya"]]) else 1,
                   no[r["dosya"]], r["t_s"], r[k], r.get("yari_genislik_s", 0.0), kod_grup.get(r["grup"], 0)] for r in sat],
                   delimiter=",", fmt="%.17g")
        d = degerlendir_maskeli(sat, liste["sinama"], sureler, ar, k, "sinama", {"esik": 8, "denetim": 4})
        ym, ys, _ = mcnemar_iki_yonlu(taban["_bul"], d["_bul"])
        bek.append([d["esik"], d["bulunan"], d["B_ustu"], d["C_ustu"], ym, ys])
    np.savetxt(os.path.join(hedef, "beklenen_py.csv"), bek, delimiter=",", fmt="%.17g")
    np.savetxt(os.path.join(hedef, "liste.csv"), [[no[b["dosya"]], b["t_s"]] for b in liste["sinama"]], delimiter=",", fmt="%.17g")
    np.savetxt(os.path.join(hedef, "parametre.csv"), [[sum(maskeli_sure(s, ar[f]) for f, s in sureler.items()) / 3600]],
               delimiter=",", fmt="%.17g")
    return hedef


def degerlendir() -> dict:
    """Colab çıktıları: data/f4/f4a.csv (idx, prob) ve varsa data/f4/f4b.csv (dosya, dunya, t_s, dm, snr, genislik, prob)."""
    sureler, liste, grup = _ortak()
    motor_sat = [r for r in satirlar() if r["kaynak"] == "aday"]
    ar = maske(motor_sat, sureler)
    out = {}
    motor = {g: degerlendir_maskeli(motor_sat, liste[g], sureler, ar, "pA", g, {"esik": 8, "denetim": 4}) for g in ("sinama", "on")}
    prob = {int(r["idx"]): float(r["prob"]) for r in csv.DictReader(open(os.path.join(CIKTI, "f4a.csv"), encoding="utf-8"))}
    a_sat = [dict(r, fetch=prob[r["idx"]]) for r in motor_sat if r["rol"] in ROLLER]
    out["F4a"] = {}
    for g in ("sinama", "on"):
        d = degerlendir_maskeli(a_sat, liste[g], sureler, ar, "fetch", g, {"esik": 8, "denetim": 4})
        ym, yf, p = mcnemar_iki_yonlu(motor[g]["_bul"], d["_bul"])
        out["F4a"][g] = {**{k: v for k, v in d.items() if k != "_bul"}, "motor_bulunan": motor[g]["bulunan"],
                         "yalniz_motor": ym, "yalniz_fetch": yf, "mcnemar_iki_yonlu": p,
                         "standart_0.5_bulunan": int(sum(any(r["fetch"] >= 0.5 for r in a_sat if r["rol"] == "ileri" and
                                                              r["dosya"] == b["dosya"] and abs(r["t_s"] - b["t_s"]) <= TOL_S)
                                                          for b in liste[g]))}
    out["S1"] = "TUTTU" if out["F4a"]["sinama"]["yalniz_motor"] - out["F4a"]["sinama"]["yalniz_fetch"] >= 0 else "TUTMADI"
    yb = os.path.join(CIKTI, "f4b.csv")
    if os.path.exists(yb):
        b_sat = _b_satirlari(grup)
        out["F4b"] = {}
        for g in ("sinama", "on"):
            d = degerlendir_maskeli(b_sat, liste[g], sureler, ar, "fetch", g, {"esik": 8, "denetim": 4})
            ym, yf, p = mcnemar_iki_yonlu(motor[g]["_bul"], d["_bul"])
            tum = sum(1 for r in b_sat if r["rol"] == "esik") / max(sum(sureler.values()) / 3600 * 8, 1e-9)
            out["F4b"][g] = {**{k: v for k, v in d.items() if k != "_bul"}, "motor_bulunan": motor[g]["bulunan"],
                             "yalniz_motor": ym, "yalniz_heimdall_fetch": yf, "mcnemar_iki_yonlu": p,
                             "heimdall_aday_saatte_esik_dunyalari": tum}
        out["S2"] = "TUTTU" if out["F4b"]["sinama"]["yalniz_motor"] - out["F4b"]["sinama"]["yalniz_heimdall_fetch"] >= 0 else "TUTMADI"
    else:
        out["S2"] = "YAPILAMADI (Heimdall çıktısı yok)"
    with open(os.path.join(CIKTI, "sonuc.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1, default=float)
    return out


if __name__ == "__main__":
    kip = sys.argv[1] if len(sys.argv) > 1 else "degerlendir"
    if kip == "hazirla":
        print(hazirla())
    elif kip == "matlab":
        print(matlab_girdisi())
    elif kip == "taban":
        print(json.dumps({g: {k: v for k, v in d.items() if k != "_bul"} for g, d in motor_taban().items()}, indent=1))
    else:
        print(json.dumps(degerlendir(), ensure_ascii=False, indent=1, default=float))
