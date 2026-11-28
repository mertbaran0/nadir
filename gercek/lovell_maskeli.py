"""Hakem raporu 4 (Ö4), sonradan ve betimleyici: 28. dal Ek 1'in (dağılma kanal kuralı) sıfır dünya kalibrasyonu, 40. dalın
parlak darbe maskesiyle (ileri S/N ≥ 15 adayların ±2 s'si) yeniden. Ön ölçüm dosyaları d1–d20 (eşik), sınama dosyaları
d21–d24 (denetim). Maskesiz sayılar kayıtlı sonuçları yeniden üretmeli (eşdeğerlik). Bağlı: gercek.lovell_deney, gercek.lovell,
gercek.siniflandirici, gercek.dunya_analiz. Çalıştırma: py -I -X utf8 gercek/lovell_maskeli.py [isçi]
"""
from __future__ import annotations

import json
import os
import sys

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CIKTI = os.path.join(KOK, "data", "lovell", "maskeli_r4")
D_ON, D_C = list(range(1, 21)), [21, 22, 23, 24]


def degerlendir(rows: list[dict], sureler: dict, on_dosya: list, sin_dosya: list, n_on: int = 20, n_C: int = 4,
                maskeli: bool = True) -> dict:
    """rows: rol (ileri / on_dunya / C), dosya, t_s, snr. Eşik ön ölçüm dosyalarının dünyalarında saatte 1 (≥ 6);
    denetim sınama dosyalarının dünyalarında; iki yönlü binom (28. dal L2 ile aynı)."""
    from gercek.dunya_analiz import binom_cift_yonlu, icinde, maskeli_sure
    from gercek.f4_standart import maske
    from gercek.siniflandirici import puan_esigi
    ar = maske([dict(r, kaynak="aday") for r in rows], sureler) if maskeli else {f: [] for f in sureler}
    acik = lambda r: not icinde(r["t_s"], ar[r["dosya"]])
    s_on = sum(maskeli_sure(sureler[f], ar[f]) for f in on_dosya) * n_on / 3600
    s_C = sum(maskeli_sure(sureler[f], ar[f]) for f in sin_dosya) * n_C / 3600
    p_on = np.array([r["snr"] for r in rows if r["rol"] == "on_dunya" and acik(r)], float)
    esik = max(puan_esigi(p_on, s_on, 1.0), 6.0)
    k_on = int(np.sum(p_on >= esik))
    kC = sum(1 for r in rows if r["rol"] == "C" and acik(r) and r["snr"] >= esik)
    p = binom_cift_yonlu(kC, kC + k_on, s_C / (s_C + s_on)) if kC + k_on else 1.0
    return {"esik": float(esik), "on_ustu": k_on, "C_ustu": kC, "on_saat": s_on, "C_saat": s_C, "p": float(p),
            "karar": "TUTTU" if p >= 0.01 else "TUTMADI"}


def _is(a):
    """Tek iş (dosya, dünya): sonucu is/ klasörüne yazar; varsa atlar (kaldığı yerden devam)."""
    from gercek import lovell as L
    yol, d, hedef = a
    if not os.path.exists(hedef):
        r = L.tara_dosya(yol, esik=6.0, dunya=d, yontem="svd_prizma", kanal_kural="dagilma")
        with open(hedef + ".yarim", "w", encoding="utf-8") as f:
            json.dump(r, f)
        os.replace(hedef + ".yarim", hedef)
    return hedef


def kos(isci: int = 6) -> dict:
    """Her (dosya, dünya) işi ayrı JSON'a yazılır (data/lovell/maskeli_r4/is/); yarıda kalırsa yeniden çalıştırınca devam eder."""
    from concurrent.futures import ProcessPoolExecutor
    from gercek import lovell_deney as D
    on, sin = D.bolustur(D.dosyalar())
    klasor = os.path.join(CIKTI, "is")
    os.makedirs(klasor, exist_ok=True)
    isler = [(e["tam"], d, os.path.join(klasor, f"{os.path.basename(e['tam'])}_{'ileri' if d is None else d}.json"))
             for es, D_ in ((on, D_ON), (sin, D_C)) for e in es for d in [None] + D_]
    kalan = [i for i in isler if not os.path.exists(i[2])]
    print(f"{len(isler)} iş, {len(isler) - len(kalan)} hazır, {len(kalan)} kalan", flush=True)
    import time
    t0 = time.time()
    with ProcessPoolExecutor(isci) as ex:
        for j, _ in enumerate(ex.map(_is, kalan), 1):
            g = time.time() - t0
            print(f"[{j}/{len(kalan)}] {g / 60:.0f} dk; tahmini kalan {g / j * (len(kalan) - j) / 60:.0f} dk", flush=True)
    s = {}
    for yol, d, hedef in isler:
        s[(os.path.basename(yol), d, "svd_prizma")] = json.load(open(hedef, encoding="utf-8"))
    ad = {os.path.basename(e["tam"]): e["ad"] for e in on + sin}
    rows, sureler = [], {}
    for (yol, d, _), r in s.items():
        f = ad[yol]
        sureler[f] = r["sure_s"]
        rol = "ileri" if d is None else ("on_dunya" if d in D_ON else "C")
        rows += [{"rol": rol, "dosya": f, "t_s": a["t_s"], "snr": a["snr"], "dm": a["dm"]} for a in r["adaylar"]]
    on_ad, sin_ad = [e["ad"] for e in on], [e["ad"] for e in sin]
    out = {"maskesiz": degerlendir(rows, sureler, on_ad, sin_ad, maskeli=False),
           "maskeli": degerlendir(rows, sureler, on_ad, sin_ad, maskeli=True)}
    os.makedirs(CIKTI, exist_ok=True)
    json.dump(rows, open(os.path.join(CIKTI, "adaylar.json"), "w", encoding="utf-8"), indent=0)
    json.dump({"sureler": sureler, "on": on_ad, "sinama": sin_ad}, open(os.path.join(CIKTI, "dosyalar.json"), "w",
              encoding="utf-8"), indent=1)
    json.dump(out, open(os.path.join(CIKTI, "sonuc.json"), "w", encoding="utf-8"), indent=1)
    return out


if __name__ == "__main__":
    print(json.dumps(kos(int(sys.argv[1]) if len(sys.argv) > 1 else 6), indent=1))
