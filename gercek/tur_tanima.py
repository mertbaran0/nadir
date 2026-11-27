"""2a değerlendirmesi: varsayılan kayıt defteri, elimizdeki bütün gerçek veri dosyaları ve tuzak dosyalar üzerinde.
Beklenen etiket klasörden gelir; tuzaklar (MATLAB CSV, JSON, şekil, sha256, içi rastgele .fil/.h5/.fits/.csv) "bilinmiyor"
olmalı. Çıktı data/tur_tanima/sonuc.json. Bağlı: moduller.kayit. Kullanım: py -I gercek/tur_tanima.py
"""
import glob
import json
import os
import sys
import tempfile
from collections import Counter

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, KOK)
from moduller.kayit import varsayilan_kayit  # noqa: E402

GERCEK = {"rf": ["data/lovell/acik/*.fil", "data/gercek2/acik/*.fil"],
          "parcacik_iki_muon": ["data/parcacik/indirilen/*.csv"],
          "bl": ["data/bl/indirilen/*.h5"],
          "isik_kepler": ["data/kepler/indirilen/*.fits", "data/kepler_3542116/indirilen/*.fits"]}
TUZAK = ["data/matlab_*/*.csv", "data/*/*.json", "data/*/*/*.json", "docs/makale/sekiller/*.png",
         "data/*/indirilen/sha256.txt", "data/matlab_*/*.txt"]


def rastgele_tuzaklar(d: str) -> list[str]:
    out = []
    for i, uz in enumerate((".fil", ".h5", ".fits", ".csv", ".npz", ".txt")):
        p = os.path.join(d, f"rastgele_{i}{uz}")
        with open(p, "wb") as f:
            f.write(os.urandom(20000))
        out.append(p)
    p = os.path.join(d, "yanlis_sutun.csv")
    with open(p, "w") as f:
        f.write("a,b,c\n1,2,3\n")
    return out + [p]


def main() -> dict:
    kd = varsayilan_kayit()
    satir = []
    with tempfile.TemporaryDirectory() as td:
        isler = [(p, beklenen) for beklenen, desen in GERCEK.items() for g in desen for p in sorted(glob.glob(os.path.join(KOK, g)))]
        tz = sorted({p for g in TUZAK for p in glob.glob(os.path.join(KOK, g))})
        isler += [(p, "bilinmiyor") for p in tz] + [(p, "bilinmiyor") for p in rastgele_tuzaklar(td)]
        for p, bek in isler:
            t = kd.recognize(p)
            ad = t.module.name if t.module else "bilinmiyor"
            en = max(t.scores.items(), key=lambda kv: kv[1].score)
            satir.append({"dosya": os.path.relpath(p, KOK) if p.startswith(KOK) else os.path.basename(p), "beklenen": bek,
                          "karar": ad, "durum": t.status, "en_iyi": en[0], "puan": en[1].score, "gerekce": en[1].reason})
    kar = Counter((s["beklenen"], s["karar"]) for s in satir)
    yanlis_kabul = [s for s in satir if s["karar"] != "bilinmiyor" and s["karar"] != s["beklenen"]]
    kacan = [s for s in satir if s["beklenen"] != "bilinmiyor" and s["karar"] == "bilinmiyor"]
    o = {"n": len(satir), "dogru": sum(s["karar"] == s["beklenen"] for s in satir),
         "yanlis_kabul": len(yanlis_kabul), "kacan": len(kacan),
         "karisiklik": {f"{a} → {b}": n for (a, b), n in sorted(kar.items())},
         "yanlis_kabul_ornek": yanlis_kabul[:10], "kacan_ornek": kacan[:10], "satirlar": satir}
    os.makedirs(os.path.join(KOK, "data", "tur_tanima"), exist_ok=True)
    json.dump(o, open(os.path.join(KOK, "data", "tur_tanima", "sonuc.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return o


if __name__ == "__main__":
    o = main()
    print(json.dumps({k: v for k, v in o.items() if k != "satirlar"}, ensure_ascii=False, indent=1))
