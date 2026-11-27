"""37. dal (ön kayıt docs/superpowers/specs/2026-11-18-lovell-tani-design.md): ayırıcı tanının Lovell'e yerel kalibrasyonu.
NADİR'in parça hattıyla (arayuz.canli.parca_isle) ileri tarama ve d1–d4 sıfır dünyaları; G = listedeki darbeler, S = dünya
adayları; tablo 21. dal kuralıyla; dosya grubu çapraz doğrulaması (ön ölçüm 8 / sınama 23); T1, T2 ve dm0 emniyet supabı.
Çıktılar data/lovell/tani/ (iş başına sonuçlar, sonuc.json) ve moduller/rf/tani_olabilirlik_lovell.json.
Bağlı: arayuz.canli, gercek.lovell, gercek.lovell_deney, araclar.tani_tablosu, moduller.rf.tani.
"""
from __future__ import annotations

import json
import math
import os
import sys

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CIKTI = os.path.join(KOK, "data", "lovell", "tani")
DUNYALAR = (1, 2, 3, 4)
KIMLIK = (540.0, 600.0)


def _is(a) -> list[dict]:
    """Bir dosya × dünya: tüm parçalardaki adaylar (testler + kanıtlar)."""
    yol, ad, dunya = a
    from arayuz import canli
    from moduller.rf.okuyucu import FilDosyasi
    d = FilDosyasi(yol)
    out = []
    for i in range(math.ceil(d.sure_s / 8.0)):
        s = canli.parca_isle(d, i, esik=6.0, dunya=dunya, kimlik=KIMLIK, tani_kalibre=False)
        for c in s["adaylar"]:
            if c.get("tani"):
                out.append({"dosya": ad, "dunya": dunya, "t_s": c["t_s"], "dm": c["dm"], "snr": c["snr"],
                            "testler": c["tani"]["testler"]})
    return out


def topla(isci: int = 3) -> list[dict]:
    """Kaldığı yerden devam eder (iş başına dosya). İşçi başına tek matris iş parçacığı (bilgisayarı yormamak için)."""
    import multiprocessing
    from concurrent.futures import ProcessPoolExecutor
    from gercek.lovell_deney import dosyalar
    for k in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
        os.environ[k] = "1"
    kl = os.path.join(CIKTI, "is")
    os.makedirs(kl, exist_ok=True)
    isler = [(e["tam"], e["ad"], d) for e in dosyalar() for d in (None, *DUNYALAR)]

    def yol(a):
        return os.path.join(kl, f"{a[1]}_{a[2] or 'ileri'}.json")
    kalan = [a for a in isler if not os.path.isfile(yol(a))]
    if kalan:
        with ProcessPoolExecutor(isci, mp_context=multiprocessing.get_context("spawn")) as ex:
            for j, (a, r) in enumerate(zip(kalan, ex.map(_is, kalan))):
                with open(yol(a), "w", encoding="utf-8") as f:
                    json.dump(r, f, ensure_ascii=False, default=float)
                print(f"{j + 1}/{len(kalan)} {a[1]} {a[2] or 'ileri'}: {len(r)} aday", flush=True)
    out = []
    for a in isler:
        with open(yol(a), encoding="utf-8") as f:
            out += json.load(f)
    return out


def etiketle(satirlar: list[dict]) -> list[dict]:
    """G: listedeki her darbe için ±TOL_S içindeki en yüksek S/N'li ileri aday; S: dünya adayları. grup: 28. dal bölmesi."""
    from gercek.lovell import liste_oku
    from gercek.lovell_deney import LISTE, TOL_S, bolustur, dosyalar
    on, _ = bolustur(dosyalar())
    on_ad = {e["ad"] for e in on}
    out = []
    for b in liste_oku(LISTE):
        if not 4.5 < b["t_s"] < 55.5:
            continue
        es = [r for r in satirlar if r["dunya"] is None and r["dosya"] == b["dosya"] and abs(r["t_s"] - b["t_s"]) <= TOL_S]
        if es:
            out.append({**max(es, key=lambda r: r["snr"]), "kume": "G"})
    out += [{**r, "kume": "S"} for r in satirlar if r["dunya"] is not None]
    for r in out:
        r["grup"] = "on" if r["dosya"] in on_ad else "sinama"
    return out


def tablo_kur(satirlar: list[dict]) -> dict:
    if KOK not in sys.path:
        sys.path.insert(0, KOK)
    from araclar.tani_tablosu import tablo
    t = tablo([{"grup": r["kume"], "testler": r["testler"]} for r in satirlar])
    t["kaynak"] = "Lovell FRB 121102 (Rajwade ve ark. 2020), NADİR parça hattı; G = liste darbeleri, S = d1–d4 dünyaları"
    return t


def _gozlem(t: dict) -> dict:
    """Kaydedilmiş test sonuçlarını, tani() aynı sonuçları üretecek biçimde gözleme çevirir."""
    return {"dm": 570.0 if t.get("kimlik") == "evet" else 0.0, "dm0_orani": 1.0 if t["dm0"] == "evet" else 0.0,
            "en_parlak_kanal_payi": 1.0 if t["tek_kanal"] == "evet" else 0.0, "sinir": t["sinir"] == "evet"}


def degerlendir(etiketli: list[dict]) -> dict:
    """Dosya grubu çapraz doğrulaması: her grubun satırları ÖBÜR grubun tablosuyla teşhis edilir."""
    from moduller.rf.tani import tani
    tab = {g: tablo_kur([r for r in etiketli if r["grup"] != g])["L"] for g in ("on", "sinama")}

    def h1(r) -> bool:
        t = r["testler"]
        return tani(_gozlem(t), KIMLIK if "kimlik" in t else None, L=tab[r["grup"]])["karar"] == "H1"

    G = [r for r in etiketli if r["kume"] == "G"]
    S = [r for r in etiketli if r["kume"] == "S"]
    ort = lambda v: float(np.mean(v)) if len(v) else float("nan")
    pG, pS = ort([h1(r) for r in G]), ort([h1(r) for r in S])
    dG, dS = ort([r["testler"]["dm0"] == "evet" for r in G]), ort([r["testler"]["dm0"] == "evet" for r in S])
    fark = abs(dG - dS)
    return {"T1": {"n": len(G), "pay": pG, "karar": "TUTTU" if pG >= 0.8 else "TUTMADI"},
            "T2": {"n": len(S), "pay": pS, "karar": "TUTTU" if pS <= 0.2 else "TUTMADI"},
            "supap": {"dm0_G": dG, "dm0_S": dS, "fark": fark, "karar": "a kalir" if fark >= 0.10 else "b gerekli"},
            "test_paylari": {t: {"G": ort([r["testler"].get(t) == "evet" for r in G]),
                                 "S": ort([r["testler"].get(t) == "evet" for r in S])} for t in ("kimlik", "sinir", "dm0", "tek_kanal")}}


def calistir(isci: int = 3) -> dict:
    et = etiketle(topla(isci))
    k = degerlendir(et)
    son = tablo_kur(et)
    with open(os.path.join(KOK, "moduller", "rf", "tani_olabilirlik_lovell.json"), "w", encoding="utf-8") as f:
        json.dump(son, f, ensure_ascii=False, indent=1)
    k["n"] = {"G": sum(r["kume"] == "G" for r in et), "S": sum(r["kume"] == "S" for r in et)}
    with open(os.path.join(CIKTI, "sonuc.json"), "w", encoding="utf-8") as f:
        json.dump({**k, "satirlar": et}, f, ensure_ascii=False, indent=1, default=float)
    return k


if __name__ == "__main__":
    print(json.dumps(calistir(int(sys.argv[1]) if len(sys.argv) > 1 else 3), ensure_ascii=False, indent=1, default=float))
