"""46b koşucusu (yerel, çok işlemli; bitenler atlanır). Aşamalar sırayla: kal → a → p1 → (python araclar/p46b_degerlendir.py
oneri) → b. Kullanım: python araclar/yerel_46b.py <kal|a|p1|b> [işlem sayısı]   Çıktı: data/terfi/<aşama>/.
Bağlı: gercek.terfi.
"""
import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
T = os.path.join(KOK, "data", "terfi")


def calis(asama, is_, bicim):
    import gercek.terfi as tf
    ad, tur, t = is_
    if asama == "kal":
        r = tf.kalibrasyon_isi(t)
    elif asama == "b":
        r = tf.b_isi(tur, t, bicim)
    else:
        r = tf.gozlem_isi(tur, t)
    with open(os.path.join(T, asama, f"{ad}_{t}.json"), "w") as f:
        json.dump(r, f, default=float)
    return ad, t, r.get("K4", r.get("T5", {}).get("kabul"))


if __name__ == "__main__":
    import gercek.terfi as tf
    asama = sys.argv[1]
    n = int(sys.argv[2]) if len(sys.argv) > 2 else 6
    os.makedirs(os.path.join(T, asama), exist_ok=True)
    bicim = None
    if asama == "b":
        with open(os.path.join(T, "oneri.json"), encoding="utf-8") as f:
            o = json.load(f)
        if o.get("bicim") is None:
            sys.exit("A kampanyasında terfi önerisi yok: B aşaması koşulmaz (P3–P4 'koşulmadı').")
        bicim = o["bicim"]
    isler = tf.isler(asama)
    kalan = [i for i in isler if not os.path.exists(os.path.join(T, asama, f"{i[0]}_{i[2]}.json"))]
    print(f"asama: {asama} | islem: {n} | kalan is: {len(kalan)} / {len(isler)} | {time.strftime('%H:%M:%S')}", flush=True)
    with ProcessPoolExecutor(n) as ex:
        fs = [ex.submit(calis, asama, i, bicim) for i in kalan]
        for j, f in enumerate(as_completed(fs), 1):
            ad, t, k = f.result()
            print(f"{j}/{len(kalan)} {ad} {t} {k} {time.strftime('%H:%M:%S')}", flush=True)
    print("BITTI", time.strftime("%H:%M:%S"), flush=True)
