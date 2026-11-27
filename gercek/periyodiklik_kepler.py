"""57 koşucusu (ön kayıt docs/superpowers/specs/2026-11-25-periyodiklik-kepler-57-onkayit.md): Kepler'de bilinen geçiş
yapan gezegenleri değiştirilmemiş 43c periyodiklik muayenesiyle kör arar. Seri: çeyrek medyanına bölünmüş, işareti
çevrilmiş (sönüm pozitif) PDCSAP; kadans ızgarası, boşluklar 0. Bağlı: gercek.periyodiklik, moduller.isik.modul.
Kullanım: py -I gercek/periyodiklik_kepler.py kapilar
"""
import glob
import json
import os
import sys

import numpy as np

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, KOK)
import gercek.periyodiklik as P  # noqa: E402

TS = 1765.5                       # uzun kadans (s)
PMIN, PMAX = 0.5 * 86400, 8.0 * 86400
GEZEGEN = {"11446443": ("Kepler-1 b", 2.470613), "10666592": ("Kepler-2 b", 2.204735), "6922244": ("Kepler-8 b", 3.522498),
           "9818381": ("Kepler-43 b", 3.024093), "8191672": ("Kepler-5 b", 3.548465), "10874614": ("Kepler-6 b", 3.234699),
           "11804465": ("Kepler-12 b", 4.437963), "9410930": ("Kepler-41 b", 1.855558), "10619192": ("Kepler-17 b", 1.485711),
           "11904151": ("Kepler-10 b", 0.837491), "11853905": ("Kepler-4 b", 3.213669), "5780885": ("Kepler-7 b", 4.885489)}


def izgara(ceyrekler) -> np.ndarray:
    """[(kadans no, akı)] → kadans ızgarasında −(f/medyan − 1); boşluklar 0."""
    k0 = min(int(np.min(k)) for k, _ in ceyrekler)
    k1 = max(int(np.max(k)) for k, _ in ceyrekler)
    x = np.zeros(k1 - k0 + 1)
    for k, f in ceyrekler:
        f = np.asarray(f, float)
        x[np.asarray(k, int) - k0] = -(f / np.median(f) - 1.0)
    return x


def oku(klasor: str):
    from astropy.io import fits
    out = []
    for yol in sorted(glob.glob(os.path.join(klasor, "*_llc.fits"))):
        with fits.open(yol, memmap=True) as h:
            d = h[1].data
            f = np.array(d["PDCSAP_FLUX"], float)
            iyi = (np.asarray(d["SAP_QUALITY"]) == 0) & np.isfinite(f)
            out.append((np.asarray(d["CADENCENO"], int)[iyi], f[iyi]))
    return out


def ara(x: np.ndarray, tohum: int, n_z: int = 40, gercek_P=None) -> dict:
    P.BIRLESTIRME = "simetrik"
    return P.muayene(x, ts=TS, Pmin=PMIN, Pmax=PMAX, n_z=n_z, tohum=tohum, gercek_P=gercek_P)


def kapilar() -> dict:
    sat = []
    for i, (kic, (ad, per)) in enumerate(GEZEGEN.items()):
        klasor = os.path.join(KOK, "data", f"kepler_{kic}", "indirilen")
        c = oku(klasor)
        if not c:
            sat.append({"kic": kic, "ad": ad, "hata": "veri yok"})
            continue
        k = ara(izgara(c), tohum=57000 + i, gercek_P=per * 86400)
        dogru = k["karar"] == "periyodik" and k["genel_p"] < 0.05 and P.harmonik_mi(k["periyot_s"], per * 86400, 0.01)
        sat.append({"kic": kic, "ad": ad, "P_gun": per, "n_ceyrek": len(c), "genel_p": k["genel_p"], "karar": k["karar"],
                    "bulunan_gun": k["periyot_s"] / 86400, "dogru": bool(dogru), "korunum": k["korunum"],
                    "oktavlar": [{"P_gun": o["P"] / 86400, "p": o["p"], "snr": o["snr"]} for o in k["oktavlar"]],
                    "gercek_snr_veri": k.get("gercek_snr_veri"), "gercek_snr_z": k.get("gercek_snr_z_medyan")})
        print(ad, sat[-1]["karar"], round(sat[-1]["genel_p"], 3), round(sat[-1]["bulunan_gun"], 4), sat[-1]["dogru"], flush=True)
    n = sum(s.get("dogru", False) for s in sat)
    kor = max(s.get("korunum", 0.0) for s in sat)
    o = {"K1": {"dogru": n, "n": len(sat), "tuttu": n >= 10}, "K2": {"en_buyuk": kor, "tuttu": kor <= 1e-9}, "yildizlar": sat}
    os.makedirs(os.path.join(KOK, "data", "periyodiklik"), exist_ok=True)
    json.dump(o, open(os.path.join(KOK, "data", "periyodiklik", "ozet_57.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1, default=float)
    return o


if __name__ == "__main__":
    o = kapilar()
    print(json.dumps({k: v for k, v in o.items() if k != "yildizlar"}, ensure_ascii=False, indent=1, default=float))
