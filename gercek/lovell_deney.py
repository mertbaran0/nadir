"""28. dal deneyi (ön kayıt: docs/superpowers/specs/2026-11-12-lovell-dogrulama-design.md): Lovell FRB 121102 kesitlerinde
donmuş ön ucun (hat-v2) ön ölçümü ve asıl sınaması. Dosyalar özgün adlarına göre sıralanır; ilk %25 ön ölçüm, kalan %75
sınama. Ön ölçüm: d1–d20 sıfır dünyalarından saatte ≤ 1 yanlış alarm S/N eşiği ve geri bulma r₀. Asıl: L1–L4.
Bağlı: gercek.lovell, gercek.siniflandirici (eşik), gercek.geri_bulma (McNemar), gercek.dunya_analiz (binom),
gercek.yan_bant (bölge, taşıma, q), gercek.ogrenen_puanlayici (Wilson).
"""
from __future__ import annotations

import json
import math
import os
import sys
from concurrent.futures import ProcessPoolExecutor

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np

from gercek import lovell as L

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ACIK = os.path.join(KOK, "data", "lovell", "acik")
LISTE = os.path.join(KOK, "data", "lovell", "indirilen", "R1_filelist.txt")
CIKTI = os.path.join(KOK, "data", "lovell", "sonuc")
ON_PAY = 0.25
TOL_S = 0.05


def dosyalar() -> list[dict]:
    with open(os.path.join(ACIK, "eslesme.json"), encoding="utf-8") as f:
        es = json.load(f)
    for e in es:
        e["ad"] = os.path.basename(e["ozgun_ad"])
        e["tam"] = os.path.join(ACIK, e["yol"])
    return sorted(es, key=lambda e: e["ad"])


def bolustur(es: list[dict]) -> tuple[list[dict], list[dict]]:
    n = math.ceil(ON_PAY * len(es))
    return es[:n], es[n:]


KANAL_KURAL = "64"      # Ek 1 kipinde "dagilma"


def _is(a):
    yol, dunya, yontem, kural = a
    r = L.tara_dosya(yol, esik=6.0, dunya=dunya, yontem=yontem, kanal_kural=kural)
    return yol, dunya, yontem, r


def tara(es: list[dict], dunyalar, yontem: str = "svd_prizma", isci: int = 4) -> dict:
    isler = [(e["tam"], d, yontem, KANAL_KURAL) for e in es for d in dunyalar]
    out = {}
    with ProcessPoolExecutor(isci) as ex:
        for yol, d, y, r in ex.map(_is, isler):
            out[(os.path.basename(yol), d, y)] = r
    return out


def _darbeler(es, liste):
    ad = {e["ad"] for e in es}
    return [b for b in liste if b["dosya"] in ad]


def _bulunan(es, sonuc, liste, esik, yontem="svd_prizma") -> np.ndarray:
    y = {e["ad"]: e["yol"] for e in es}
    out = []
    for b in _darbeler(es, liste):
        r = sonuc[(y[b["dosya"]], None, yontem)]
        out.append(any(abs(a["t_s"] - b["t_s"]) <= TOL_S and a["snr"] >= esik for a in r["adaylar"]))
    return np.array(out, bool)


def _dunya_snr(es, sonuc, dunyalar):
    s, t = [], 0.0
    for e in es:
        for d in dunyalar:
            r = sonuc[(e["yol"], d, "svd_prizma")]
            s += [a["snr"] for a in r["adaylar"]]
            t += r["sure_s"] / 3600
    return np.array(s), t


def on_olcum(isci: int = 4) -> dict:
    from gercek.ogrenen_puanlayici import wilson
    from gercek.siniflandirici import puan_esigi
    liste = L.liste_oku(LISTE)
    on, _ = bolustur(dosyalar())
    D = list(range(1, 21))
    sonuc = tara(on, [None] + D, isci=isci)
    snr, saat = _dunya_snr(on, sonuc, D)
    esik = max(puan_esigi(snr, saat, 1.0), 6.0)
    bul = _bulunan(on, sonuc, liste, esik)
    ilk = sonuc[(on[0]["yol"], None, "svd_prizma")]
    out = {"dosyalar": [e["ad"] for e in on], "n_darbe": int(bul.size), "bulunan": int(bul.sum()),
           "dunya_saat": saat, "dunya_aday": int(snr.size), "esik_snr": esik, "r0": float(bul.mean()) if bul.size else None,
           "r0_wilson": list(wilson(int(bul.sum()), int(bul.size))),
           "uyarlama": {k: ilk[k] for k in ("n_kanal", "tsamp_s", "seyreltme", "kanal_cikis", "kanal_kat", "aktif", "f_ust", "f_alt")},
           "ileri_saat": sum(sonuc[(e["yol"], None, "svd_prizma")]["sure_s"] for e in on) / 3600,
           "dunya_esik_ustu": int(np.sum(snr >= esik)), "dunya_hiz_esik_ustu": float(np.sum(snr >= esik) / saat)}
    os.makedirs(CIKTI, exist_ok=True)
    with open(os.path.join(CIKTI, "on_olcum.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    return out


def asil(isci: int = 4) -> dict:
    from gercek.dunya_analiz import binom_cift_yonlu
    from gercek.geri_bulma import mcnemar_tek_yonlu
    from gercek.yan_bant import bolge
    with open(os.path.join(CIKTI, "on_olcum.json"), encoding="utf-8") as f:
        on = json.load(f)
    liste = L.liste_oku(LISTE)
    _, sin = bolustur(dosyalar())
    C = [21, 22, 23, 24]
    sonuc = tara(sin, [None] + C, isci=isci)
    sonuc.update(tara(sin, [None], yontem="yok", isci=isci))
    esik = on["esik_snr"]
    b_svd = _bulunan(sin, sonuc, liste, esik)
    b_yok = _bulunan(sin, sonuc, liste, esik, "yok")
    r = float(b_svd.mean()) if b_svd.size else 0.0
    out = {"esik_snr": esik, "dosyalar": [e["ad"] for e in sin]}
    out["L1"] = {"n_darbe": int(b_svd.size), "bulunan": int(b_svd.sum()), "r": r, "en_az": on["r0_wilson"][0],
                 "svdsiz_bulunan": int(b_yok.sum()), "mcnemar_p": mcnemar_tek_yonlu(b_yok, b_svd),
                 "karar": "TUTTU" if r >= on["r0_wilson"][0] else "TUTMADI"}
    snrC, saatC = _dunya_snr(sin, sonuc, C)
    kC = int(np.sum(snrC >= esik))
    beklenen_oran = on["dunya_hiz_esik_ustu"]
    k_on = on["dunya_esik_ustu"]      # binom: ön ölçüm ve sınama dünyalarında eşik üstü sayıların süreye göre paylaşımı
    p2 = binom_cift_yonlu(kC, kC + k_on, saatC / (saatC + on["dunya_saat"])) if kC + k_on else 1.0
    out["L2"] = {"C_esik_ustu": kC, "C_saat": saatC, "C_hiz": kC / saatC if saatC else None, "on_hiz": beklenen_oran,
                 "p": p2, "karar": "TUTTU" if p2 >= 0.01 else "TUTMADI"}
    # L3: listede olmayan eşik üstü ileri adaylar, DM bölgesi
    y = {e["ad"]: e["yol"] for e in sin}
    liste_z = {}
    for b in _darbeler(sin, liste):
        liste_z.setdefault(y[b["dosya"]], []).append(b["t_s"])
    disi = []
    for e in sin:
        for a in sonuc[(e["yol"], None, "svd_prizma")]["adaylar"]:
            if a["snr"] >= esik and not any(abs(a["t_s"] - t) <= TOL_S for t in liste_z.get(e["yol"], [])):
                disi.append({**a, "dosya": e["ad"], "bolge": bolge(a["dm"])})
    dC = [a["dm"] for e in sin for d in C for a in sonuc[(e["yol"], d, "svd_prizma")]["adaylar"] if a["snr"] >= esik]
    nK_C, nY_C = sum(bolge(x) == "K" for x in dC), sum(bolge(x) == "Y" for x in dC)
    tas = nK_C / nY_C if nY_C else None
    nY = sum(a["bolge"] == "Y" for a in disi)
    nK = sum(a["bolge"] == "K" for a in disi)
    saat_ileri = sum(sonuc[(e["yol"], None, "svd_prizma")]["sure_s"] for e in sin) / 3600
    out["L3"] = {"ileri_saat": saat_ileri, "disi_K": nK, "disi_Y": nY, "C_K": nK_C, "C_Y": nY_C, "tasima": tas,
                 "K_beklenen_yanlis": None if tas is None else nY * tas,
                 "ileri_Y_hiz": nY / saat_ileri if saat_ileri else None,
                 "dunya_Y_hiz": nY_C / saatC if saatC else None}
    out["L4"] = {"adaylar": sorted([a for a in disi if a["bolge"] == "K"], key=lambda a: -a["snr"])}
    out["darbe_snr"] = [max([a["snr"] for a in sonuc[(y[b["dosya"]], None, "svd_prizma")]["adaylar"]
                             if abs(a["t_s"] - b["t_s"]) <= TOL_S] or [0.0]) for b in _darbeler(sin, liste)]
    with open(os.path.join(CIKTI, "sonuc.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1, default=float)
    return out


def ek1_karsilastirma(asil_ek1: dict) -> dict:
    """Ek 1 ana hipotezi: dağılma sınırlı kanal kuralı, ilk sınamadan (kural 5) ÇOK darbe bulur (McNemar tek yönlü)."""
    from gercek.geri_bulma import mcnemar_tek_yonlu
    with open(os.path.join(KOK, "data", "lovell", "sonuc", "sonuc.json"), encoding="utf-8") as f:
        ilk = json.load(f)
    a = np.array([v >= ilk["esik_snr"] for v in ilk["darbe_snr"]])
    b = np.array([v >= asil_ek1["esik_snr"] for v in asil_ek1["darbe_snr"]])
    p = mcnemar_tek_yonlu(a, b)
    return {"ilk_bulunan": int(a.sum()), "ek1_bulunan": int(b.sum()), "yalniz_ek1": int(np.sum(b & ~a)),
            "yalniz_ilk": int(np.sum(a & ~b)), "p": p, "karar": "TUTTU" if p < 0.05 else "TUTMADI"}


if __name__ == "__main__":
    adim = sys.argv[1] if len(sys.argv) > 1 else "on"
    if adim.startswith("ek1"):
        KANAL_KURAL = "dagilma"
        CIKTI = os.path.join(KOK, "data", "lovell", "sonuc_ek1")
        globals()["CIKTI"] = CIKTI
        adim = adim[4:] or "on"
    r = on_olcum() if adim == "on" else asil()
    if KANAL_KURAL == "dagilma" and adim != "on":
        r["E1_karsilastirma"] = ek1_karsilastirma(r)
        with open(os.path.join(CIKTI, "sonuc.json"), "w", encoding="utf-8") as f:
            json.dump(r, f, ensure_ascii=False, indent=1, default=float)
    print(json.dumps({k: v for k, v in r.items() if k not in ("L4",)}, ensure_ascii=False, indent=1, default=float))
