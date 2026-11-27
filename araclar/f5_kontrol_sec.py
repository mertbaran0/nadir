"""F5 (65. dal): olay istatistiği için olaysız kontrol yıldızlarını, veri indirilmeden yalnız katalogdan seçer.
Neden: hakem raporu B4/F5 — tek kör yıldızdaki "tam eşleşme" genellenemez; gerçek ışık eğrilerinde yanlış işaret oranı
ölçülmedi. Kaynak: NASA Exoplanet Archive TAP, KEPLERSTELLAR (q1_q17_dr25_stellar). Ölçüt kör yıldıza (KIC 3542116) benzer
F tipi, parlak, 17 çeyreğin hepsi gözlenmiş, KOI ve TCE yok. Bilinen ekzokuyruklu yıldız adayları ve KIC 8462852 dışlanır.
Çıktı: data/f5/kontrol_listesi.json. Bağlı: yalnız standart kitaplık + numpy.
"""
import csv
import io
import json
import os
import urllib.parse
import urllib.request

import numpy as np

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KOSUL = ("st_delivname='q1_q17_dr25_stellar' and teff between 6400 and 7000 and logg>=3.9 and kepmag between 9.5 and 10.5 "
         "and nkoi=0 and ntce=0 and st_quarters='11111111111111111'")
DISLA = {3542116, 11084727, 8462852}          # Rappaport ve ark. 2018 ekzokuyruklu yıldızları; Boyajian yıldızı
N = 20
TOHUM = 6503


def main() -> dict:
    q = f"select kepid,teff,logg,kepmag from keplerstellar where {KOSUL} order by kepid"
    url = "https://exoplanetarchive.ipac.caltech.edu/TAP/sync?" + urllib.parse.urlencode({"query": q, "format": "csv"})
    istek = urllib.request.Request(url, headers={"User-Agent": "nadir-catalog/1.0"})
    with urllib.request.urlopen(istek, timeout=60) as r:
        sat = list(csv.DictReader(io.StringIO(r.read().decode("utf-8"))))
    aday = sorted({int(s["kepid"]) for s in sat} - DISLA)
    sec = sorted(int(k) for k in np.random.default_rng(TOHUM).choice(aday, N, replace=False))
    out = {"kosul": KOSUL, "dislanan": sorted(DISLA), "n_aday": len(aday), "tohum": TOHUM, "secilen": sec,
           "katalog": {s["kepid"]: {k: s[k] for k in ("teff", "logg", "kepmag")} for s in sat if int(s["kepid"]) in sec}}
    os.makedirs(os.path.join(KOK, "data", "f5"), exist_ok=True)
    with open(os.path.join(KOK, "data", "f5", "kontrol_listesi.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    return out


if __name__ == "__main__":
    o = main()
    print(o["n_aday"], o["secilen"])
