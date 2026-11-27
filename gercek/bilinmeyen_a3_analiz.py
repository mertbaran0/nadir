"""30. dal Aşama 3 analizi (bu bilgisayarda): iki kademe (X: ham çok ölçekli, Y: DM −1000…+1000 DM–zaman) için her
kademenin p'si sıfır dünyaların B rolüyle ayrı kalibre edilir; birleşik p = min(1, 2·min(p_X, p_Y)) (Bonferroni). Duyarlılık
eğrisi: tür × S/N yakalama (zorunlu pencere; saf pencerelerin %1 çeyreği). Asıl ölçütler S/N 30'da (ön kayıt:
docs/superpowers/specs/2026-11-12-bilinmeyen-asama3-design.md). PCA bu bilgisayarda; otokodlayıcı puanları Colab'dan
(puanlar_a3_<gün>.npz). Bağlı: gercek.bilinmeyen_ae_analiz (p_degerleri), gercek (bilinmeyen_deney, dunya_analiz, geri_bulma,
ogrenen_puanlayici), cekirdek.bilinmeyen.
"""
from __future__ import annotations

import json
import os
import sys

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np

from gercek.bilinmeyen_ae_analiz import p_degerleri

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KLASOR = os.path.join(KOK, "data", "gercek", "pencere")
TURLER = ("trombon", "dizi", "ters", "ton", "bilinen")
SNRLER = (15.0, 30.0, 60.0, 120.0)
ASIL_SNR = 30.0
PENCERE_S = 2.0
ALFA = 0.01


def birlesik_p(puanlar: dict, rol: np.ndarray) -> dict:
    """puanlar: {"X": {e,l,d}, "Y": {e,l,d}} → {"X": p, "Y": p, "birlesik": p}."""
    out = {k: p_degerleri(v, rol) for k, v in puanlar.items()}
    out["birlesik"] = np.minimum(1.0, 2.0 * np.minimum(out["X"], out["Y"]))
    return out


def egri_ve_karar(pler: dict, rol, etiket, snr, snrler=SNRLER, asil_snr: float = ASIL_SNR) -> dict:
    from gercek.bilinmeyen_deney import p_esigi
    from gercek.dunya_analiz import binom_cift_yonlu
    from gercek.geri_bulma import mcnemar_tek_yonlu
    from gercek.ogrenen_puanlayici import wilson
    rol, etiket, snr = np.asarray(rol), np.asarray(etiket), np.asarray(snr, float)
    out = {"egri": {}, "arama": {}}
    saf = np.char.endswith(rol.astype(str), "_saf")
    arama_bayrak = np.array([str(e).split(":")[1] == "1" if str(r).startswith("n3_") and str(r).endswith("_ekli") else False
                             for r, e in zip(rol, etiket)])
    for ad, p in pler.items():
        q = float(np.quantile(p[saf], ALFA)) if saf.any() else 0.0
        out["egri"][ad] = {t: {str(int(s)): int(np.sum(p[(rol == f"n3_{t}_ekli") & (snr == s)] <= q)) for s in snrler} for t in TURLER}
        out["egri"][ad]["_q_saf"] = q
    out["arama"] = {t: {str(int(s)): int(np.sum(arama_bayrak[(rol == f"n3_{t}_ekli") & (snr == s)])) for s in snrler} for t in TURLER}
    p = pler["birlesik"]
    sB, sC = np.sum(rol == "B") * PENCERE_S / 3600, np.sum(rol == "C") * PENCERE_S / 3600
    esik = p_esigi(p[rol == "B"], sB)
    nB, nC = int(np.sum(p[rol == "B"] <= esik)), int(np.sum(p[rol == "C"] <= esik))
    out["p_esik"] = esik
    out["N1"] = {"B_ustu": nB, "C_ustu": nC, "saat_B": sB, "saat_C": sC,
                 "p": binom_cift_yonlu(nC, nB + nC, sC / (sB + sC)) if nB + nC else 1.0}
    kat = rol == "katalog"
    out["N2"] = {"n": int(kat.sum()), "bulunan": int(np.sum(p[kat] <= esik))}
    q = out["egri"]["birlesik"]["_q_saf"]
    nk, ar = [], []
    for t in TURLER[:4]:
        i = (rol == f"n3_{t}_ekli") & (snr == asil_snr)
        nk.append(p[i] <= q)
        ar.append(arama_bayrak[i])
    nk, ar = np.concatenate(nk), np.concatenate(ar)
    i_t = (rol == "n3_ters_ekli") & (snr == asil_snr)                  # N3c (33. dal): en dar iddia, ters süpürme
    out["N3c"] = {"nk": int(np.sum(p[i_t] <= q)), "arama": int(np.sum(arama_bayrak[i_t])), "n": int(i_t.sum()),
                  "yalniz_nk": int(np.sum((p[i_t] <= q) & ~arama_bayrak[i_t])), "yalniz_arama": int(np.sum(arama_bayrak[i_t] & ~(p[i_t] <= q))),
                  "mcnemar_p": mcnemar_tek_yonlu(arama_bayrak[i_t], p[i_t] <= q)}
    out["N3"] = {"snr": asil_snr, "bilinmeyen_nk": int(nk.sum()), "bilinmeyen_n": int(nk.size),
                 "bilinmeyen_wilson": list(wilson(int(nk.sum()), int(nk.size))), "bilinmeyen_arama": int(ar.sum()),
                 "yalniz_nk": int(np.sum(nk & ~ar)), "yalniz_arama": int(np.sum(ar & ~nk)), "mcnemar_p": mcnemar_tek_yonlu(ar, nk)}
    ileri = rol == "ileri"
    out["ileri"] = {"n": int(ileri.sum()), "esik_alti": int(np.sum(p[ileri] <= esik))}
    return out


def _pca(V, anahtar: str) -> dict:
    from cekirdek.bilinmeyen import PCANormal
    Z = np.asarray(V[anahtar], np.float32).reshape(len(V[anahtar]), -1)
    A = V["rol"] == "A"
    m = PCANormal(aciklanan=0.95, en_cok_k=300).uydur(Z[A])
    m.yerel_ayarla(Z[A], sekil=(3, 64, 64), pencere=4)
    return {"e": m.hata(Z), "l": m.yerel_puan(Z), "d": m.gizil_uzaklik(Z)}


def calistir(gun: str) -> dict:
    V = np.load(os.path.join(KLASOR, f"pencere_{gun}_a3.npz"))
    rol, etiket, snr = V["rol"], V["etiket"], V["n3_snr"]
    out = {"gun": gun, "pca": egri_ve_karar(birlesik_p({"X": _pca(V, "X"), "Y": _pca(V, "Y")}, rol), rol, etiket, snr)}
    ae = os.path.join(KLASOR, f"puanlar_a3_{gun}.npz")
    if os.path.isfile(ae):
        P = np.load(ae)
        assert np.array_equal(P["rol"], rol), "puan dosyası pencere dosyasıyla uyuşmuyor"
        out["ae"] = egri_ve_karar(birlesik_p({"X": {k: P[k + "X"] for k in "eld"}, "Y": {k: P[k + "Y"] for k in "eld"}}, rol),
                                  rol, etiket, snr)
    with open(os.path.join(KLASOR, f"analiz_a3_{gun}.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1, default=float)
    return out


if __name__ == "__main__":
    for g in (sys.argv[1:] or ["57644"]):
        print(json.dumps(calistir(g), ensure_ascii=False, indent=1, default=float))
