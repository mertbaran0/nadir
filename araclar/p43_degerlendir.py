"""43. dal ön kayıtlı kapılarını (P1–P6) Colab'ın iş başına JSON çıktılarından hesaplar ve tek özete yazar. Neden: kapı
tanımları ön kayıttan birebir; değerlendirme elle yapılmaz. Bağlı: gercek.periyodiklik, cekirdek.kalibrasyon_denetci.
Kullanım: python araclar/p43_degerlendir.py <p43 ya da p43b klasörü> [özet adı]   Çıktı: data/periyodiklik/<özet>.json
"""
import glob
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np  # noqa: E402
from scipy.stats import norm  # noqa: E402

from cekirdek.kalibrasyon_denetci import ks_iki_ornek  # noqa: E402
from gercek.periyodiklik import NZ, SURE, TS, analitik_deneme_sayisi  # noqa: E402

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def oku(k):
    d = {}
    for f in glob.glob(os.path.join(k, "*.json")):
        tur = os.path.basename(f).split("_")[0]
        with open(f) as g:
            d.setdefault(tur, []).append(json.load(g))
    return d


def degerlendir(k):
    d = oku(k)
    P1, P2, P3, P6 = d.get("P1", []), d.get("P2", []), d.get("P3", []), d.get("P6", [])
    o = {"n": {t: len(v) for t, v in d.items()}}
    # P1
    p = np.array([r["genel_p"] for r in P1])
    u = np.ceil(np.random.default_rng(0).uniform(size=20000) * (NZ + 1)) / (NZ + 1)
    nt = analitik_deneme_sayisi(int(SURE / TS))
    esik = float(norm.isf(0.05 / nt))
    o["P1"] = {"oran": float(np.mean(p < 0.05)), "ks_p": float(ks_iki_ornek(p, u)),
               "analitik_esik": esik, "analitik_deneme": nt,
               "analitik_far": float(np.mean([r["veri_en_snr"] > esik for r in P1]))}
    o["P1"]["tuttu"] = o["P1"]["oran"] <= 0.08 and o["P1"]["ks_p"] >= 0.01
    # P2
    o["P2"] = {"oran": float(np.mean([r["buldu"] for r in P2])), "fft_oran": float(np.mean([r["fft_buldu"] for r in P2])),
               "harmonik_dogru": float(np.mean([r["harmonik_dogru"] for r in P2])),
               "genel_p_005": float(np.mean([r["genel_p"] < 0.05 for r in P2])),
               "kararlar": {k_: sum(r["karar"] == k_ for r in P2) for k_ in ("periyodik", "tek parlak darbe", "periyodik degil")}}
    o["P2"]["tuttu"] = o["P2"]["oran"] >= 0.8
    # P3
    bul = [r for r in P2 if r["genel_p"] < 0.05 and r["harmonik_dogru"]]
    o["P3"] = {"tek_darbede_periyodik": float(np.mean([r["karar"] == "periyodik" for r in P3])),
               "dizide_tek_darbe": float(np.mean([r["karar"] == "tek parlak darbe" for r in bul])) if bul else float("nan"),
               "n_dizi": len(bul)}
    o["P3"]["tuttu"] = o["P3"]["tek_darbede_periyodik"] <= 0.1 and o["P3"]["dizide_tek_darbe"] <= 0.1
    # P4
    kor = max(r["korunum"] for r in P1 + P2 + P3)
    o["P4"] = {"en_buyuk": float(kor), "tuttu": kor <= 1e-9}
    # P5
    oran = [r["gercek_snr_z_medyan"] / r["gercek_snr_veri"] for r in P2 if r["gercek_snr_veri"] > 0]
    tv = np.array([r["tek_darbe_veri"] for r in P1])
    tz = np.concatenate([r["tek_darbe_z"] for r in P1])
    o["P5"] = {"a_oran": float(np.mean(np.array(oran) <= 0.5)), "a_medyan": float(np.median(oran)),
               "b_ks_p": float(ks_iki_ornek(tv, tz))}
    o["P5"]["tuttu"] = o["P5"]["a_oran"] >= 0.9 and o["P5"]["b_ks_p"] >= 0.01
    # P6 (43: 4 dosya, ≥ 3; 43b: "kor" dosyalar 8, ≥ 6; eski dosyalar betimleyici)
    alan = ("i", "kor", "ad", "periyot_s", "genel_p", "dm", "karar", "snr", "crab_harmonik")
    o["P6"] = {"dosyalar": [dict({k_: r.get(k_) for k_ in alan},
                                 parazit=[round(a["periyot_s"], 5) for x in r["oktavlar"] for a in x.get("parazitler", [])])
                            for r in sorted(P6, key=lambda r: r.get("i", 0))]}
    kor = [r for r in P6 if r.get("kor")]
    hedef = kor if kor else P6
    o["P6"]["sayi"] = sum(r["crab_harmonik"] and r["genel_p"] < 0.05 for r in hedef)
    o["P6"]["n"] = len(hedef)
    o["P6"]["tuttu"] = o["P6"]["sayi"] >= (6 if kor else 3)
    if kor:
        eski = [r for r in P6 if not r.get("kor")]
        o["P6"]["eski_betimleyici"] = sum(r["crab_harmonik"] and r["genel_p"] < 0.05 for r in eski)
    return o


if __name__ == "__main__":
    o = degerlendir(sys.argv[1])
    yol = os.path.join(KOK, "data", "periyodiklik", (sys.argv[2] if len(sys.argv) > 2 else "ozet") + ".json")
    with open(yol, "w", encoding="utf-8") as f:
        json.dump(o, f, ensure_ascii=False, indent=1, default=float)
    print(json.dumps(o, ensure_ascii=False, indent=1, default=float))
