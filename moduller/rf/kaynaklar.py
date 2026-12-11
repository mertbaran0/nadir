"""77. dal — RF kaynak tablosu (A8): bilinen kaynakların konumu, köken kaydıyla. Başlıktaki SIGPROC konumu (src_raj
hhmmss.s, src_dej ±ddmmss.s) dereceye çevrilir ve konumla (ad değil) bağlanır: ayrım ≤ yarıçap → eşleşme, yoksa yeni.
DM bu tabloda yoktur; kaynağın darbe kataloğundan gelir (gercek.zincir_a8). Bağlı: numpy, cekirdek.katalog_bag.
"""
from __future__ import annotations

import numpy as np

# Kodda sabit tablo (güven: belgelenmiş). Konum: Chatterjee ve ark. 2017, Nature 541, 58 (VLA kesin konumu).
TABLO = {"FRB 121102": {"diger_ad": ["FRB 20121102A"], "ra_saat": "05:31:58.70", "dec_derece": "+33:08:52.5",
                        "atif": "Chatterjee et al. 2017, Nature 541, 58",
                        "dm_katalogu": "Aggarwal et al. 2021 (Arecibo 57644-57645), data/gercek/katalog/all_bursts_bary.csv"}}
YARICAP_YAY_DK = 6.0   # Lovell 1.4 GHz ana hüzmesinin yarı genişliği (≈ 12′ / 2)


def _sgs(s: str) -> float:
    isaret = -1.0 if s.strip().startswith("-") else 1.0
    a, b, c = (abs(float(x)) for x in s.strip().lstrip("+-").split(":"))
    return isaret * (a + b / 60 + c / 3600)


def sigproc_derece(x: float, saat: bool = False) -> float:
    """SIGPROC ±ddmmss.s (ya da hhmmss.s) → derece. saat=True ise sağ açıklık (×15)."""
    isaret = -1.0 if x < 0 else 1.0
    v = abs(float(x))
    a = int(v // 10000)
    b = int((v - a * 10000) // 100)
    c = v - a * 10000 - b * 100
    d = a + b / 60 + c / 3600
    return isaret * d * (15.0 if saat else 1.0)


def ayrim_yay_dk(ra1: float, de1: float, ra2: float, de2: float) -> float:
    """İki konum arasındaki açısal ayrım (yay dakikası); haversine."""
    r1, d1, r2, d2 = map(np.radians, (ra1, de1, ra2, de2))
    h = np.sin((d2 - d1) / 2) ** 2 + np.cos(d1) * np.cos(d2) * np.sin((r2 - r1) / 2) ** 2
    return float(np.degrees(2 * np.arcsin(min(1.0, np.sqrt(h)))) * 60)


def koken() -> dict:
    from dataclasses import asdict
    from cekirdek.katalog_bag import kaynak_tablodan
    return asdict(kaynak_tablodan(TABLO, "NADIR RF kaynak tablosu", "77", "moduller/rf/kaynaklar.py", "belgelenmis"))


def bagla_konum(ra_der: float, dec_der: float, yaricap: float = YARICAP_YAY_DK) -> dict:
    """En yakın tablo kaynağı yarıçap içindeyse eşleşme; değilse yeni (kaynak yok, tahmin yapılmaz)."""
    en, ad = np.inf, None
    for k, v in TABLO.items():
        s = ayrim_yay_dk(ra_der, dec_der, _sgs(v["ra_saat"]) * 15, _sgs(v["dec_derece"]))
        if s < en:
            en, ad = s, k
    ok = en <= yaricap
    return {"durum": "eslesme" if ok else "yeni", "kaynak": ad if ok else None, "en_yakin": ad,
            "ayrim_yay_dk": float(en), "yaricap_yay_dk": yaricap, "koken": koken()}
