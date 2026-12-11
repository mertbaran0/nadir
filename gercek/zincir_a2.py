"""78. dal — zincir adım 3 (A2): 56. dalın yöneticisi (cekirdek.yonetici, değiştirilmeden) Lovell zincirinde. Risk: 8 s'lik
blokta d25–d32 dünyalarının temiz aday sayısı; bütçe: T (d33–d40) saatte 1; hedef: d25–d28 eklemeleri; değerlendirme:
C (d41–d44) kalibrasyonu, 24 sınama darbesi, ayrı tutulan d29–d32 eklemeleri. Kollar Y_E (A8 penceresiyle H1) ve Y_S
(tanısız). Ön kayıt docs/superpowers/specs/2026-12-11-zincir-a2-onkayit.md. Bağlı: cekirdek.yonetici, gercek.standart_72,
gercek.zincir_a8, gercek.kor_motor_75b. Kullanım: py -I -X utf8 gercek/zincir_a2.py degerlendir | matlab
"""
from __future__ import annotations

import glob
import json
import os
import re
import sys

import numpy as np

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, KOK)

from cekirdek.yonetici import butce_dagit, risk_siniflari  # noqa: E402

CIKTI = os.path.join(KOK, "data", "zincir78")
BLOK_S = 8.0
RISK_DUNYA = range(25, 33)
HEDEF_DUNYA = range(25, 29)
AYRI_DUNYA = range(29, 33)


def _blok(t: float) -> int:
    return int(t // BLOK_S)


def blok_riski(adaylar, sureler: dict, ar: dict) -> dict:
    """adaylar: (dosya, t_s). Her dosyanın bütün blokları (0 dahil); sayılan yalnız maske dışı adaylar."""
    from gercek.dunya_analiz import icinde
    r = {(f, b): 0 for f, s in sureler.items() for b in range(_blok(s) + 1)}
    for f, t in adaylar:
        if f in sureler and not icinde(t, ar[f]):
            r[(f, _blok(t))] = r.get((f, _blok(t)), 0) + 1
    return r


def siniflar(risk: dict) -> dict:
    k = sorted(risk)
    s = risk_siniflari([risk[x] for x in k])
    return {x: int(v) for x, v in zip(k, s)}


def mcnemar(a, b) -> float:
    """b, a'dan çok yakalar (tek yönlü kesin)."""
    from gercek.geri_bulma import mcnemar_tek_yonlu
    return mcnemar_tek_yonlu(np.asarray(a, bool), np.asarray(b, bool))


def yonetici_kol(rows: list[dict], sinif: dict, hedef: list, liste: list[dict], sureler: dict, ar: dict,
                 n_T: int = 8, n_C: int = 4) -> dict:
    """rows: dosya, rol (T/C/ileri), t_s, puan (+ yg). hedef: sınıf başına hedef puan dizileri. 72. dalın eşleşme ve
    kalibrasyon kuralı; eşik sınıf başına (yönetici) ya da küresel."""
    from gercek.dunya_analiz import binom_cift_yonlu, icinde, maskeli_sure
    from gercek.standart_72 import TOL_S
    n_s = len(hedef)
    acik = lambda r: not icinde(r["t_s"], ar[r["dosya"]])  # noqa: E731
    cl = lambda r: sinif.get((r["dosya"], _blok(r["t_s"])), 0)  # noqa: E731
    tum = sum(maskeli_sure(s, ar[f]) for f, s in sureler.items()) / 3600
    sT, sC = tum * n_T, tum * n_C
    izin = int(np.floor(sT))
    arka = [np.array([r["puan"] for r in rows if r["rol"] == "T" and acik(r) and cl(r) == c], float) for c in range(n_s)]
    plan = butce_dagit(arka, hedef, izin)
    ileri = [r for r in rows if r["rol"] == "ileri"]
    eslesir = lambda r, b: r["dosya"] == b["dosya"] and abs(r["t_s"] - b["t_s"]) <= TOL_S + r.get("yg", 0.0)  # noqa: E731

    def sonuc(esik_f):
        kT = sum(1 for r in rows if r["rol"] == "T" and acik(r) and r["puan"] >= esik_f(r))
        kC = sum(1 for r in rows if r["rol"] == "C" and acik(r) and r["puan"] >= esik_f(r))
        bul = np.array([any(r["puan"] >= esik_f(r) and eslesir(r, b) for r in ileri) for b in liste], bool)
        P = binom_cift_yonlu(kC, kT + kC, sC / (sT + sC)) if kT + kC else 1.0
        return kT, kC, float(P), bul

    tk = plan["kuresel_esik"]
    kT, kC, P, bul = sonuc(lambda r: plan["esik"][cl(r)])
    gT, gC, gP, gbul = sonuc(lambda r: tk)
    return {"kullan": plan["kullan"], "esik": [float(e) for e in plan["esik"]], "izin_sinif": list(plan["izin_sinif"]),
            "izin": izin, "kuresel_esik": float(tk), "hedef_bulunan": int(plan["bulunan"]),
            "hedef_kuresel": int(plan["kuresel_bulunan"]), "T_ustu": kT, "C_ustu": kC, "p_kalibrasyon": P,
            "bulunan": int(bul.sum()), "_bul": bul, "T_ustu_kuresel": gT, "C_ustu_kuresel": gC, "p_kuresel": gP,
            "bulunan_kuresel": int(gbul.sum()), "_bul_kuresel": gbul, "n": len(liste),
            "sinif_arka": [int(a.size) for a in arka]}


# ---------------------------------------------------------------- gerçek veri

def _is_kayit(desen: str) -> list[tuple[str, int, dict]]:
    out = []
    for f in sorted(glob.glob(os.path.join(KOK, "data", "kor75b", "is", desen))):
        m = re.match(r"^(tara|ekle)_(.+)_(\d+)\.json$", os.path.basename(f))
        if m is None:                                     # ileri (dünyasız) işler burada kullanılmaz
            continue
        for r in json.load(open(f, encoding="utf-8"))["kayit"]:
            out.append((m.group(2), int(m.group(3)), r))
    return out


def veri() -> dict:
    from gercek.f4_standart import _ortak, maske, satirlar as f4
    from gercek.kor_motor_75b import karar, satirlar
    from gercek.zincir_a8 import kimlik_yeniden
    sureler, liste, _ = _ortak()
    ar = maske([r for r in f4() if r["kaynak"] == "aday"], sureler)
    L = json.load(open(os.path.join(KOK, "data", "tam_motor75", "on_tablo.json"), encoding="utf-8"))
    pen = tuple(json.load(open(os.path.join(KOK, "data", "zincir77", "sonuc.json"), encoding="utf-8"))["pencere"])
    dunya = [(f, r["t_s"]) for f, k, r in _is_kayit("tara_*.json") if k in RISK_DUNYA]
    sinif = siniflar(blok_riski(dunya, sureler, ar))
    sat = satirlar()
    h1 = lambda t, dm: karar(kimlik_yeniden(t, dm, pen), L, True) == "H1"  # noqa: E731
    rows = {"Y_E": [dict(r, puan=r["snr"]) for r in sat if h1(r["testler"], r["dm"])],
            "Y_S": [dict(r, puan=r["snr"]) for r in sat]}
    ekle = _is_kayit("ekle_*.json")

    def uygun(kol, r):
        if r.get("dm_bulunan") is None:
            return False
        return kol == "Y_S" or h1(r["testler"], r["dm_bulunan"])
    return {"sureler": sureler, "liste": liste["sinama"], "ar": ar, "sinif": sinif, "rows": rows, "ekle": ekle,
            "uygun": uygun, "pen": pen}


def degerlendir() -> dict:
    V = veri()
    sinif = V["sinif"]
    o = {"bloklar": {str(c): sum(v == c for v in sinif.values()) for c in range(3)}, "kol": {}, "kapilar": {}}
    for kol in ("Y_E", "Y_S"):
        hedef = [np.array([r["snr_bulunan"] for f, k, r in V["ekle"] if k in HEDEF_DUNYA and V["uygun"](kol, r)
                           and sinif.get((f, _blok(r["t_s"])), 0) == c], float) for c in range(3)]
        y = yonetici_kol(V["rows"][kol], sinif, hedef, V["liste"], V["sureler"], V["ar"])
        ayri = [(f, r) for f, k, r in V["ekle"] if k in AYRI_DUNYA]
        cl = lambda f, r: sinif.get((f, _blok(r["t_s"])), 0)  # noqa: E731
        yak_y = np.array([V["uygun"](kol, r) and r["snr_bulunan"] >= y["esik"][cl(f, r)] for f, r in ayri], bool)
        yak_k = np.array([V["uygun"](kol, r) and r["snr_bulunan"] >= y["kuresel_esik"] for f, r in ayri], bool)
        y.update(ayri_n=len(ayri), ayri_yonetici=int(yak_y.sum()), ayri_kuresel=int(yak_k.sum()),
                 ayri_yalniz_yonetici=int(np.sum(yak_y & ~yak_k)), ayri_yalniz_kuresel=int(np.sum(yak_k & ~yak_y)),
                 ayri_P=mcnemar(yak_k, yak_y), hedef_n=[int(h.size) for h in hedef])
        o["kol"][kol] = {k: (v.tolist() if isinstance(v, np.ndarray) else v) for k, v in y.items()}
    k, E, S = o["kapilar"], o["kol"]["Y_E"], o["kol"]["Y_S"]
    k["Y1"] = {"P_E": E["p_kalibrasyon"], "P_S": S["p_kalibrasyon"],
               "karar": "TUTTU" if min(E["p_kalibrasyon"], S["p_kalibrasyon"]) >= 0.01 else "TUTMADI"}
    zarar = {kol: int(np.sum(np.array(o["kol"][kol]["_bul_kuresel"]) & ~np.array(o["kol"][kol]["_bul"])))
             for kol in ("Y_E", "Y_S")}
    k["Y2"] = {"kaybedilen": zarar, "karar": "TUTTU" if max(zarar.values()) <= 1 else "TUTMADI"}
    k["Y3"] = {"yalniz_yonetici": S["ayri_yalniz_yonetici"], "yalniz_kuresel": S["ayri_yalniz_kuresel"],
               "P": S["ayri_P"], "karar": "TUTTU" if S["ayri_P"] < 0.05 else "TUTMADI"}
    os.makedirs(CIKTI, exist_ok=True)
    json.dump(o, open(os.path.join(CIKTI, "sonuc.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=float)
    return o


def matlab_girdisi(hedef_klasor: str | None = None) -> str:
    """matlab/zincir78_capraz.m girdisi, kol başına: {kol}_satir.csv [rol (1 T, 2 C, 3 ileri), açık, dosya no, t_s, puan,
    sınıf], {kol}_hedef.csv [puan, sınıf], {kol}_ayri.csv [uygun, puan, sınıf]; liste.csv, parametre.csv;
    beklenen_py.csv satır kol başına: [izin_y, izin_s, izin_k, hedef_bulunan, esik0, esik1, esik2, kuresel_esik, T_ustu,
    C_ustu, P, bulunan, bulunan_kuresel, ayri_yalniz_yonetici, ayri_yalniz_kuresel, ayri_P, kullan(1 yonetici)]."""
    from gercek.dunya_analiz import icinde, maskeli_sure
    V = veri()
    o = json.load(open(os.path.join(CIKTI, "sonuc.json"), encoding="utf-8"))
    h = hedef_klasor or os.path.join(CIKTI, "matlab")
    os.makedirs(h, exist_ok=True)
    no = {f: i + 1 for i, f in enumerate(sorted(V["sureler"]))}
    kod = {"T": 1, "C": 2, "ileri": 3}
    cl = lambda f, t: V["sinif"].get((f, _blok(t)), 0)  # noqa: E731
    bek = []
    for kol in ("Y_E", "Y_S"):
        np.savetxt(os.path.join(h, f"{kol}_satir.csv"),
                   [[kod[r["rol"]], 0 if icinde(r["t_s"], V["ar"][r["dosya"]]) else 1, no[r["dosya"]], r["t_s"], r["puan"],
                     cl(r["dosya"], r["t_s"])] for r in V["rows"][kol]], delimiter=",", fmt="%.17g")
        np.savetxt(os.path.join(h, f"{kol}_hedef.csv"),
                   [[r["snr_bulunan"], cl(f, r["t_s"])] for f, k, r in V["ekle"] if k in HEDEF_DUNYA and V["uygun"](kol, r)],
                   delimiter=",", fmt="%.17g")
        np.savetxt(os.path.join(h, f"{kol}_ayri.csv"),
                   [[1 if V["uygun"](kol, r) else 0, r["snr_bulunan"] if r.get("snr_bulunan") is not None else -1e9,
                     cl(f, r["t_s"])] for f, k, r in V["ekle"] if k in AYRI_DUNYA], delimiter=",", fmt="%.17g")
        y = o["kol"][kol]
        e = [x if np.isfinite(x) else -1e300 for x in y["esik"]]
        bek.append(y["izin_sinif"] + [y["hedef_bulunan"]] + e + [y["kuresel_esik"], y["T_ustu"], y["C_ustu"],
                   y["p_kalibrasyon"], y["bulunan"], y["bulunan_kuresel"], y["ayri_yalniz_yonetici"],
                   y["ayri_yalniz_kuresel"], y["ayri_P"], 1 if y["kullan"] == "yonetici" else 0])
    np.savetxt(os.path.join(h, "beklenen_py.csv"), bek, delimiter=",", fmt="%.17g")
    np.savetxt(os.path.join(h, "liste.csv"), [[no[b["dosya"]], b["t_s"]] for b in V["liste"]], delimiter=",", fmt="%.17g")
    tum = sum(maskeli_sure(s, V["ar"][f]) for f, s in V["sureler"].items()) / 3600
    np.savetxt(os.path.join(h, "parametre.csv"), [[tum]], delimiter=",", fmt="%.17g")
    return h


if __name__ == "__main__":
    kip = sys.argv[1] if len(sys.argv) > 1 else "degerlendir"
    if kip == "degerlendir":
        o = degerlendir()
        ozet = {kol: {k: v for k, v in d.items() if not k.startswith("_")} for kol, d in o["kol"].items()}
        print(json.dumps({"bloklar": o["bloklar"], "kol": ozet, "kapilar": o["kapilar"]}, ensure_ascii=False, indent=1,
                         default=float))
    elif kip == "matlab":
        print(matlab_girdisi())
