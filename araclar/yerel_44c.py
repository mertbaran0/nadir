"""44c koşularını yerelde, çok işlemli ve en düşük öncelikte yürütür (Colab hücresiyle aynı işler ve aynı çıktı biçimi;
bitenler atlanır). Kullanım: python araclar/yerel_44c.py [işlem sayısı]   Çıktı: data/fikir/p44c/. Bağlı: gercek.fikir_motoru.
"""
import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
O = os.path.join(KOK, "data", "fikir", "p44c")


def calis(is_):
    import gercek.fikir_motoru as fm
    ad, tur, t = is_
    r = fm.bolge_isi_44c(tur, t)
    with open(os.path.join(O, f"{ad}_{t}.json"), "w") as f:
        json.dump(r, f, default=float)
    return ad, t, None if r["karar"] is None else r["karar"]["sablon"]


if __name__ == "__main__":
    import gercek.fikir_motoru as fm
    os.makedirs(O, exist_ok=True)
    kalan = [i for i in fm.isler_44c() if not os.path.exists(os.path.join(O, f"{i[0]}_{i[2]}.json"))]
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 7
    print(f"islem: {n} | kalan is: {len(kalan)} / 190 | {time.strftime('%H:%M:%S')}", flush=True)
    with ProcessPoolExecutor(n) as ex:
        fs = [ex.submit(calis, i) for i in kalan]
        for j, f in enumerate(as_completed(fs), 1):
            ad, t, k = f.result()
            print(f"{j}/{len(kalan)} {ad} {t} karar={k} {time.strftime('%H:%M:%S')}", flush=True)
    print("BITTI", time.strftime("%H:%M:%S"), flush=True)
