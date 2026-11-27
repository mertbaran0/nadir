"""30. dal Aşama 2 analizi (bu bilgisayarda): Colab'ın ürettiği pencere puanlarından (küresel hata e, yerel kalıntı l, gizil
uzaklık d) kalibrasyon ve N1–N3 kararları. Aynı fonksiyon PCA temel çizgisine (aynı pencereler) de uygulanır. Rol: A eğitim,
B kalibrasyon (saatte ≤ 1 eşik; süre = B pencere sayısı × 2 s), C denetim; N2 katalog pencereleri; N3 eklemeli/eklemesiz
pencereler ve klasik arama bayrağı (etiket "i:arama"). Bağlı: gercek (dunya_analiz, geri_bulma, ogrenen_puanlayici),
cekirdek.bilinmeyen.
"""
from __future__ import annotations

import json
import os
import sys

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KLASOR = os.path.join(KOK, "data", "gercek", "pencere")
TURLER = ("trombon", "dizi", "ters", "ton", "bilinen")
PENCERE_S = 2.0
ALFA = 0.01


def p_degerleri(puan: dict, rol: np.ndarray) -> np.ndarray:
    """B'deki yüzdelik sıralarla birleşik puan s = max(F_e, F_l, F_d); p = B'de s'yi aşan pay (+1 düzeltmesi)."""
    B = rol == "B"
    F = []
    for k in ("e", "l", "d"):
        b = np.sort(np.asarray(puan[k], float)[B])
        # F(x) = B'de x'ten KESİN küçüklerin payı: B'nin hepsini aşan değer, B'nin en büyüğünden daha nadir sayılır (bağ yok)
        F.append(np.searchsorted(b, np.asarray(puan[k], float), side="left") / b.size)
    s = np.max(F, axis=0)
    sb = np.sort(s[B])
    return (1 + sb.size - np.searchsorted(sb, s, side="left")) / (sb.size + 1)


def karar(puan: dict, rol: np.ndarray, etiket: np.ndarray) -> dict:
    from gercek.bilinmeyen_deney import p_esigi
    from gercek.dunya_analiz import binom_cift_yonlu
    from gercek.geri_bulma import mcnemar_tek_yonlu
    from gercek.ogrenen_puanlayici import wilson
    p = p_degerleri(puan, rol)
    sB = np.sum(rol == "B") * PENCERE_S / 3600
    sC = np.sum(rol == "C") * PENCERE_S / 3600
    esik = p_esigi(p[rol == "B"], sB)
    nB, nC = int(np.sum(p[rol == "B"] <= esik)), int(np.sum(p[rol == "C"] <= esik))
    out = {"p_esik": esik, "saat_B": sB, "saat_C": sC,
           "N1": {"B_ustu": nB, "C_ustu": nC, "p": binom_cift_yonlu(nC, nB + nC, sC / (sB + sC)) if nB + nC else 1.0}}
    kat = rol == "katalog"
    out["N2"] = {"n": int(kat.sum()), "bulunan": int(np.sum(p[kat] <= esik)),
                 "wilson": list(wilson(int(np.sum(p[kat] <= esik)), int(kat.sum())))}
    saf = np.isin(rol, [f"n3_{t}_saf" for t in TURLER])
    q = float(np.quantile(p[saf], ALFA)) if saf.any() else 0.0
    tur, nk_u, ar_u = {}, [], []
    for t in TURLER:
        i = rol == f"n3_{t}_ekli"
        nk = p[i] <= q
        ar = np.array([int(str(e).split(":")[1]) == 1 for e in etiket[i]], bool)
        tur[t] = {"n": int(i.sum()), "nk": int(nk.sum()), "arama": int(ar.sum())}
        if t != "bilinen":
            nk_u.append(nk)
            ar_u.append(ar)
    nk_u = np.concatenate(nk_u) if nk_u else np.zeros(0, bool)
    ar_u = np.concatenate(ar_u) if ar_u else np.zeros(0, bool)
    out["N3"] = {"q_saf": q, "turler": tur, "bilinmeyen_nk": int(nk_u.sum()), "bilinmeyen_n": int(nk_u.size),
                 "bilinmeyen_wilson": list(wilson(int(nk_u.sum()), int(nk_u.size))),
                 "yalniz_nk": int(np.sum(nk_u & ~ar_u)), "yalniz_arama": int(np.sum(ar_u & ~nk_u)),
                 "mcnemar_p": mcnemar_tek_yonlu(ar_u, nk_u)}
    ileri = rol == "ileri"
    out["ileri"] = {"n": int(ileri.sum()), "esik_alti": int(np.sum(p[ileri] <= esik))}
    return out


def pca_puanlari(V) -> dict:
    """Aynı pencerelerde PCA temel çizgisi (Aşama 1 Revizyon 1 tanımı) — derin modelle karşılaştırma için."""
    from cekirdek.bilinmeyen import PCANormal
    X = np.asarray(V["X"], np.float32).reshape(len(V["X"]), -1)
    rol = V["rol"]
    m = PCANormal(aciklanan=0.95, en_cok_k=300).uydur(X[rol == "A"])
    m.yerel_ayarla(X[rol == "A"], sekil=(3, 64, 64), pencere=4)
    return {"e": m.hata(X), "l": m.yerel_puan(X), "d": m.gizil_uzaklik(X)}


def calistir(gun: str) -> dict:
    V = np.load(os.path.join(KLASOR, f"pencere_{gun}.npz"))
    out = {"gun": gun, "pca": karar(pca_puanlari(V), V["rol"], V["etiket"])}
    ae = os.path.join(KLASOR, f"puanlar_ae_{gun}.npz")
    if os.path.isfile(ae):
        P = np.load(ae)
        assert np.array_equal(P["rol"], V["rol"]), "puan dosyası pencere dosyasıyla uyuşmuyor"
        out["ae"] = karar({k: P[k] for k in ("e", "l", "d")}, V["rol"], V["etiket"])
    with open(os.path.join(KLASOR, f"analiz_{gun}.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1, default=float)
    return out


if __name__ == "__main__":
    for g in (sys.argv[1:] or ["57644"]):
        print(json.dumps(calistir(g), ensure_ascii=False, indent=1, default=float))
