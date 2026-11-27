"""44b ön kayıtlı kapıları (B1–B6; docs/superpowers/specs/2026-11-23-fikir-motoru-44b-onkayit.md). Kaynaklar K0 rastgele,
K1 kural, K2 kazanç sırası, K3 açık dil modeli aynı bölgelerin aynı 80-dünya p'leriyle karar verir.
Kullanım: python araclar/p44b_degerlendir.py istek <p44b>  → data/fikir/dil_istek_44b.json (+ ayrı anahtar dosyası)
          python araclar/p44b_degerlendir.py <p44b>        → data/fikir/ozet_44b.json (dil_cevap_44b.json varsa K3 dahil)
Bağlı: gercek.fikir_motoru, cekirdek.fikir, araclar.p44_degerlendir.
"""
import glob
import itertools
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np  # noqa: E402

from araclar.p44_degerlendir import GOKYUZU, _dogru_mu  # noqa: E402
from cekirdek.fikir import secim_ayristir  # noqa: E402
from gercek.fikir_motoru import ANAHTARLAR, butceli_karar, dil_istegi, secim_kazanc  # noqa: E402

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F = os.path.join(KOK, "data", "fikir")
PARAZIT = ("anlik_genis", "dar_ton")


def yukle(k):
    out = []
    for f in sorted(glob.glob(os.path.join(k, "*.json"))):
        with open(f) as g:
            out.append(json.load(g))
    return out


def _kural_secim(r):
    s = []
    for f in r["kural"]:
        if f["sablon"] == "T1" and f["param"].get("isaret") in (1, -1):
            s.append("T1+" if f["param"]["isaret"] == 1 else "T1-")
        elif f["sablon"] in ("T2", "T3"):
            s.append(f["sablon"])
    return s[:2]


def _dogru(r, karar):
    return karar is not None and _dogru_mu(r["tur"], karar)


def _kisa(r, karar):
    return (float(_dogru(r, karar)) if r["tur"] else 0.0, float(karar is not None))


def kaynaklar(sonuclar, cevap=None):
    """Bölge başına her kaynağın (doğru mu, kabul var mı) çifti. K0: altı ikili seçimin tam ortalaması."""
    ciftler = list(itertools.combinations(ANAHTARLAR, 2))
    o = []
    for r in sonuclar:
        k = r["kapilar"]
        satir = {"tur": r["tur"] or "sifir", "tohum": r["tohum"]}
        kar = [_kisa(r, butceli_karar(k, list(c))) for c in ciftler]
        satir["K0"] = (float(np.mean([a for a, _ in kar])), float(np.mean([b for _, b in kar])))
        satir["K1"] = _kisa(r, butceli_karar(k, _kural_secim(r)))
        satir["K2"] = _kisa(r, butceli_karar(k, secim_kazanc(k, 2)))
        if cevap is not None:
            sec = cevap.get(r["tohum"])
            satir["K3_gecerli"] = sec is not None
            satir["K3"] = _kisa(r, butceli_karar(k, sec or []))
        o.append(satir)
    return o


def degerlendir(sonuclar, cevap=None):
    s = kaynaklar(sonuclar, cevap)
    ads = ["K0", "K1", "K2"] + (["K3"] if cevap is not None else [])

    def havuz(a, i, turler):
        return float(np.mean([x[a][i] for x in s if x["tur"] in turler]))

    o = {"n": len(s)}
    for a in ads:
        o[a] = {"dogru_havuz": havuz(a, 0, GOKYUZU), "sifir_kabul": havuz(a, 1, ("sifir",)),
                "parazit_kabul": havuz(a, 1, PARAZIT), "bilinen": havuz(a, 0, ("bilinen",)),
                "tur": {t: havuz(a, 0, (t,)) for t in GOKYUZU}}
    k0, k2 = o["K0"]["dogru_havuz"], o["K2"]["dogru_havuz"]
    o["B1"] = {"K2": k2, "K0": k0, "tuttu": k2 >= 0.8 and k2 - k0 >= 0.15}
    o["B2"] = {"oran": o["K2"]["sifir_kabul"], "tuttu": o["K2"]["sifir_kabul"] <= 0.10}
    o["B3"] = {"oran": o["K2"]["parazit_kabul"], "tuttu": o["K2"]["parazit_kabul"] <= 0.10}
    if cevap is not None:
        fark = o["K3"]["dogru_havuz"] - k0
        o["B4"] = {"fark": fark, "tuttu": fark >= 0.15}
        g = float(np.mean([x["K3_gecerli"] for x in s]))
        o["B5"] = {"gecerli": g, "tuttu": g >= 0.9}
    else:
        o["B4"] = o["B5"] = {"durum": "dil modeli cevabi yok"}
    kor = max(k["korunum"] for r in sonuclar for k in r["kapilar"])
    o["B6"] = {"en_buyuk": kor, "tuttu": kor <= 1e-9}
    return o


def cevap_oku(yol_cevap, yol_anahtar):
    """{bölge no: ham metin} + {bölge no: tohum} → {tohum: seçim ya da None}."""
    with open(yol_cevap, encoding="utf-8") as f:
        ham = json.load(f)
    with open(yol_anahtar, encoding="utf-8") as f:
        anahtar = json.load(f)
    return {int(anahtar[str(no)]): secim_ayristir(metin, ANAHTARLAR, 2) for no, metin in ham.items()}


if __name__ == "__main__":
    if sys.argv[1] == "istek":
        istek, anahtar = dil_istegi(yukle(sys.argv[2]), tohum=4402)
        with open(os.path.join(F, "dil_istek_44b.json"), "w", encoding="utf-8") as f:
            json.dump(istek, f, ensure_ascii=False, indent=1)
        with open(os.path.join(F, "dil_anahtar_44b.json"), "w", encoding="utf-8") as f:
            json.dump({str(k): v for k, v in anahtar.items()}, f)
        print(os.path.join(F, "dil_istek_44b.json"), len(istek["bolgeler"]))
    else:
        yc = os.path.join(F, "dil_cevap_44b.json")
        cevap = cevap_oku(yc, os.path.join(F, "dil_anahtar_44b.json")) if os.path.exists(yc) else None
        o = degerlendir(yukle(sys.argv[1]), cevap)
        with open(os.path.join(F, "ozet_44b.json"), "w", encoding="utf-8") as f:
            json.dump(o, f, ensure_ascii=False, indent=1)
        print(json.dumps(o, ensure_ascii=False, indent=1))
