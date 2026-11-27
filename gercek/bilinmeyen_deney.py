"""30. dal Aşama 1 deneyi: bilinmeyen dedektörü (PCA temel çizgi; cekirdek.bilinmeyen) FRB 121102 verisinde. Normal model
YALNIZ A sıfır dünyalarının (d1–d8) aday görüntüleriyle eğitilir, B (d9–d20) ile kalibre edilir (saatte ≤ 1 FAR eşiği), C
(d21–d24) denetimdir. N1 kalibrasyon, N2 katalog darbeleri, N3 eğitimde olmayan türler (gercek.bilinmeyen_tur) zorunlu
pencerelerle + klasik aramayla karşılaştırma. Ön ölçüm günü 57644, sınama günü 57645 (ön kayıt:
docs/superpowers/specs/2026-11-12-bilinmeyen-asama1-design.md). Bağlı: cekirdek.bilinmeyen, gercek (goruntu, kesit, dunya,
tarama, katalog, kiyas, ogrenen_puanlayici, dunya_analiz, geri_bulma), moduller.rf.
"""
from __future__ import annotations

import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np

from cekirdek.bilinmeyen import Kalibrasyon, PCANormal

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CIKTI = os.path.join(KOK, "data", "gercek", "bilinmeyen")
A = [f"d{k}" for k in range(1, 9)]
B = [f"d{k}" for k in range(9, 21)]
C = [f"d{k}" for k in range(21, 25)]
N3_TURLER = ("trombon", "dizi", "ters", "ton", "bilinen")
N3_ADET = 40
N3_SNR = 15.0
ALFA_ZORUNLU = 0.01
REVIZYON = 1            # 0: küresel puanlar (ön ölçüm 1, yetersiz); 1: + yerel kalıntı puanı (pencere 4 × 4)


def p_esigi(p_B: np.ndarray, saat: float, saatte: float = 1.0) -> float:
    """B örneklerinde en çok saatte·saat kadarının altında kalacağı en büyük p eşiği (eşitler dışarıda)."""
    izin = int(np.floor(saatte * saat))
    s = np.sort(np.asarray(p_B, float))
    if s.size <= izin:
        return 1.0
    return float(np.nextafter(s[izin], -np.inf))


def _veri(gun: str):
    R = np.load(os.path.join(KOK, "data", "gercek", "derin_ag", "resimler.npz"))
    g = R["gun"] == gun
    yon, kay = R["yon"], R["kaynak"]
    idx = {"A": np.flatnonzero(g & (kay == "dunya_aday") & np.isin(yon, A)),
           "B": np.flatnonzero(g & (kay == "dunya_aday") & np.isin(yon, B)),
           "C": np.flatnonzero(g & (kay == "dunya_aday") & np.isin(yon, C)),
           "ileri": np.flatnonzero(g & (kay == "ileri_aday")),
           "ekleme": np.flatnonzero(g & (kay == "ekleme"))}
    X = R["X"]
    meta = {k: R[k] for k in ("t_s", "dm", "w_s", "snr")}
    return X, idx, meta


def _katalog_eslesen(gun: str, meta, ileri) -> np.ndarray:
    from gercek.katalog import katalog_oku
    from gercek.kiyas import Aday, eslestir
    ad = [Aday(float(meta["t_s"][i]), float(meta["dm"][i]), float(meta["w_s"][i]), float(meta["snr"][i])) for i in ileri]
    es = {id(v) for v in eslestir([d for d in katalog_oku() if d.gun == gun], ad).values()}
    return np.array([id(a) in es for a in ad], bool)


def _duz(X, i) -> np.ndarray:
    return np.asarray(X[i], np.float32).reshape(len(i), -1)


def model_kur(gun: str):
    from gercek.ogrenen_puanlayici import veri_yukle
    X, idx, meta = _veri(gun)
    XA = _duz(X, idx["A"])
    m = PCANormal(aciklanan=0.95, en_cok_k=300).uydur(XA)
    if REVIZYON >= 1:
        m.yerel_ayarla(XA, sekil=(2, 64, 64), pencere=4)
    saat_g = veri_yukle()["saat"][gun]
    k = Kalibrasyon().uydur(m, _duz(X, idx["B"]), saat=len(B) * saat_g)
    return m, k, X, idx, meta, saat_g


# ---------------------------------------------------------------- N3: zorunlu pencere eklemeleri


def _zorunlu(a):
    """Bir C dünyasında rastgele konuma desen ekler; eklemeli ve eklemesiz görüntü + klasik arama sonucu döner."""
    gun, tur, i = a
    from gercek import bilinmeyen_tur as BT
    from gercek.dunya import uygula
    from gercek.dunya_deney import _yollar
    from gercek.egitim_kumesi import YARIM_PENCERE_S
    from gercek.goruntu import goruntu
    from gercek.kesit import ham_kesit
    from gercek.tarama import dm_listesi, normallestir
    from kiyas.yontemler import YONTEMLER
    from moduller.rf.arama import aday_ara
    from moduller.rf.okuyucu import FilDosyasi
    rng = np.random.default_rng([int(gun), N3_TURLER.index(tur), i, 30])
    d = FilDosyasi(_yollar()[gun])
    dunya = int(rng.integers(21, 25))
    tau = float(rng.uniform(YARIM_PENCERE_S + 1, d.sure_s - YARIM_PENCERE_S - 1))
    x, geo = ham_kesit(d, tau - YARIM_PENCERE_S, tau + YARIM_PENCERE_S)
    z0, m = normallestir(x)
    z0, m = uygula(z0, m, geo.f, dunya, True)
    merkez = z0.shape[1] // 2 - 1300 if tur != "ters" else z0.shape[1] // 2 - 1300
    if tur == "bilinen":
        P = BT._darbe(geo, m, merkez, 565.0, 0.002, float(np.mean(geo.f[m])), 2 * float(np.ptp(geo.f[m])), z0.shape[1])
        P = P * (N3_SNR / np.sqrt(np.sum(P ** 2)))
    else:
        P = BT.desen(tur, z0.shape, geo, m, merkez=merkez, snr=N3_SNR, dm=565.0, tohum=i)
    out = {}
    for ad, z in (("ekli", z0 + P), ("saf", z0)):
        zt = np.array(YONTEMLER["svd_prizma"](z, geo), dtype=np.float64)
        zt[~m] = 0.0
        out[ad] = goruntu(zt, m, geo, 565.0, merkez, 4)
        if ad == "ekli":
            out["arama"] = any(abs(b.t0_ornek + b.w_ornek / 2 - merkez) <= max(b.w_ornek, 80)
                               for b in aday_ara(zt, geo, dm_listesi(geo, m), esik=6.0, kanal_maske=m))
    return tur, i, out


def n3(gun: str, isci: int = 4) -> dict:
    isler = [(gun, t, i) for t in N3_TURLER for i in range(N3_ADET)]
    with ProcessPoolExecutor(isci) as ex:
        return {(t, i): o for t, i, o in ex.map(_zorunlu, isler)}


# ---------------------------------------------------------------- ölçüm


def olc(gun: str, isci: int = 4) -> dict:
    from gercek.dunya_analiz import binom_cift_yonlu
    from gercek.geri_bulma import mcnemar_tek_yonlu
    from gercek.ogrenen_puanlayici import wilson
    m, k, X, idx, meta, saat_g = model_kur(gun)
    pB = k.p(m, _duz(X, idx["B"]))
    sB = len(B) * saat_g
    esik = p_esigi(pB, sB)
    pC = k.p(m, _duz(X, idx["C"]))
    nB, nC = int(np.sum(pB <= esik)), int(np.sum(pC <= esik))
    sC = len(C) * saat_g
    out = {"gun": gun, "revizyon": REVIZYON, "k": m.k, "n_A": int(idx["A"].size), "n_B": int(idx["B"].size), "n_C": int(idx["C"].size),
           "saat_B": sB, "saat_C": sC, "p_esik": esik}
    out["N1"] = {"B_ustu": nB, "C_ustu": nC, "B_hiz": nB / sB, "C_hiz": nC / sC,
                 "p": binom_cift_yonlu(nC, nB + nC, sC / (sB + sC)) if nB + nC else 1.0}
    pI = k.p(m, _duz(X, idx["ileri"]))
    kat = _katalog_eslesen(gun, meta, idx["ileri"])
    pE = k.p(m, _duz(X, idx["ekleme"]))
    out["N2"] = {"katalog_n": int(kat.sum()), "katalog_bulunan": int(np.sum(pI[kat] <= esik)),
                 "katalog_wilson": list(wilson(int(np.sum(pI[kat] <= esik)), int(kat.sum()))),
                 "ekleme_n": int(pE.size), "ekleme_bulunan": int(np.sum(pE <= esik)),
                 "katalog_disi_n": int((~kat).sum()), "katalog_disi_bulunan": int(np.sum(pI[~kat] <= esik))}
    z = n3(gun, isci)
    p_saf = np.array([k.p(m, z[(t, i)]["saf"].reshape(1, -1))[0] for t in N3_TURLER for i in range(N3_ADET)])
    q = float(np.quantile(p_saf, ALFA_ZORUNLU))
    tur = {}
    nk_u, ar_u = [], []
    for t in N3_TURLER:
        p_ekli = np.array([k.p(m, z[(t, i)]["ekli"].reshape(1, -1))[0] for i in range(N3_ADET)])
        nk = p_ekli <= q
        ar = np.array([z[(t, i)]["arama"] for i in range(N3_ADET)])
        tur[t] = {"nk": int(nk.sum()), "arama": int(ar.sum()), "n": N3_ADET, "nk_wilson": list(wilson(int(nk.sum()), N3_ADET)),
                  "p_medyan": float(np.median(p_ekli))}
        if t != "bilinen":
            nk_u.append(nk)
            ar_u.append(ar)
    nk_u, ar_u = np.concatenate(nk_u), np.concatenate(ar_u)
    out["N3"] = {"q_saf": q, "turler": tur, "bilinmeyen_nk": int(nk_u.sum()), "bilinmeyen_arama": int(ar_u.sum()),
                 "bilinmeyen_n": int(nk_u.size), "bilinmeyen_wilson": list(wilson(int(nk_u.sum()), int(nk_u.size))),
                 "yalniz_nk": int(np.sum(nk_u & ~ar_u)), "yalniz_arama": int(np.sum(ar_u & ~nk_u)),
                 "mcnemar_p": mcnemar_tek_yonlu(ar_u, nk_u)}
    ornek = {t: {a: z[(t, 0)][a].tolist() for a in ("ekli", "saf")} for t in N3_TURLER}
    os.makedirs(CIKTI, exist_ok=True)
    with open(os.path.join(CIKTI, f"olcum_{gun}_r{REVIZYON}.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1, default=float)
    np.savez_compressed(os.path.join(CIKTI, f"ornek_{gun}_r{REVIZYON}.npz"),
                        **{f"{t}_{a}": np.array(v[a], np.float32) for t, v in ornek.items() for a in v})
    return out


if __name__ == "__main__":
    print(json.dumps(olc(sys.argv[1] if len(sys.argv) > 1 else "57644"), ensure_ascii=False, indent=1, default=float))
