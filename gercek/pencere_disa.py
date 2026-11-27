"""30. dal bilinmeyen dedektörünün Colab girdisi. Aşama 3 (iki kademe + duyarlılık eğrisi): her pencere için iki temsil —
X: türden bağımsız ham çok ölçekli pencereler (gercek.pencere.cok_olcekli), Y: DM −1000…+1000 DM–zaman kademesi
(gercek.pencere.dmt_cok_olcekli). Roller: A (d1–d8) eğitim, B (d9–d20) kalibrasyon, C (d21–d24) denetim; ileri veri; katalog
darbeleri; N3 eklemeleri beş türde ve dört parlaklıkta (S/N 15/30/60/120; C dünyalarında; eklemeli + eklemesiz; etiket
"i:arama", arama ∈ {0, 1} klasik tek darbe aramasının bulup bulmadığı). İşleme zinciri taramayla aynı (normalleştir → dünya →
[ekle] → SVD prizma). Ön kayıt: docs/superpowers/specs/2026-11-12-bilinmeyen-asama3-design.md.
Bağlı: gercek (pencere, bilinmeyen_tur, dunya, tarama, katalog, kesit, dunya_deney), kiyas.yontemler, moduller.rf.
"""
from __future__ import annotations

import os
import sys
from concurrent.futures import ProcessPoolExecutor

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CIKTI = os.path.join(KOK, "data", "gercek", "pencere")
ROLLER = {"A": range(1, 9), "B": range(9, 21), "C": range(21, 25)}
N_PARCA = 120                    # dünya başına rastgele 8 s'lik parça (her biri 3 pencere = 6 s)
N3_TURLER = ("trombon", "dizi", "ters", "ton", "bilinen")
N3_ADET = 40
SNR_DUZEYLERI = (15.0, 30.0, 60.0, 120.0)
TOHUM = 30


def _isle(z, m, geo, dunya=None, ekle=None):
    from gercek.dunya import uygula
    from kiyas.yontemler import YONTEMLER
    if dunya is not None:
        z, m = uygula(z, m, geo.f, int(dunya), True)
    if ekle is not None:
        z = z + ekle
    z = np.array(YONTEMLER["svd_prizma"](z, geo), dtype=np.float64)
    z[~m] = 0.0
    return z, m


def _iki(z, m, geo, merkez_ham, merkez_dmt=None):
    from gercek.pencere import cok_olcekli, dm_serileri, dmt_cok_olcekli
    return (cok_olcekli(z, m, geo, merkez_ham),
            dmt_cok_olcekli(dm_serileri(z, m, geo), geo, merkez_ham if merkez_dmt is None else merkez_dmt))


def _parca(gun, i, dunya):
    """8 s'lik parça i (taramadaki gibi) → örtüşmeyen 2 s pencereleri, iki temsil."""
    from gercek.dunya_deney import _yollar
    from gercek.pencere import cok_olcekli, dm_serileri, dmt_cok_olcekli, merkezler
    from gercek.tarama import PARCA_S, SEYRELTME, normallestir, seyrelt
    from moduller.rf.modul import RFGeometri
    from moduller.rf.okuyucu import FilDosyasi
    d = FilDosyasi(_yollar()[gun])
    geo = RFGeometri(d.geometri.tsamp_s * SEYRELTME, d.geometri.f_mhz)
    kendi = int(round(PARCA_S / geo.tsamp_s))
    x = seyrelt(d.parca(i * kendi * SEYRELTME, kendi * SEYRELTME), SEYRELTME)
    z, m = normallestir(x)
    z, m = _isle(z, m, geo, dunya)
    s = dm_serileri(z, m, geo)
    return [(cok_olcekli(z, m, geo, c), dmt_cok_olcekli(s, geo, c), (i * kendi + c) * geo.tsamp_s)
            for c in merkezler(z.shape[1], geo.tsamp_s)]


def _desen(tur, z, m, geo, bas, snr, tohum):
    from gercek import bilinmeyen_tur as BT
    if tur == "bilinen":
        P = BT._darbe(geo, m, bas, 565.0, 0.002, float(np.mean(geo.f[m])), 2 * float(np.ptp(geo.f[m])), z.shape[1])
        return P * (snr / np.sqrt(np.sum(P ** 2)))
    return BT.desen(tur, z.shape, geo, m, merkez=bas, snr=snr, dm=565.0, tohum=tohum)


def _odak(gun, t_s, dunya=None, desen=None, snr=15.0, tohum=0):
    """t_s merkezli 8 s kesit; isteğe bağlı desen; ham pencere desenin enerji merkezinde, DM–zaman penceresi desenin
    hizalanmış enerjisinin tepesinde (yoksa ikisi de t_s'de)."""
    from gercek.dunya_deney import _yollar
    from gercek.kesit import ham_kesit
    from gercek.pencere import dmt_merkezi
    from gercek.tarama import normallestir
    from moduller.rf.okuyucu import FilDosyasi
    d = FilDosyasi(_yollar()[gun])
    x, geo = ham_kesit(d, t_s - 4.0, t_s + 4.0)
    z, m = normallestir(x)
    if desen is None:
        zz, mm = _isle(z, m, geo, dunya)
        c = z.shape[1] // 2
        return {"ekli": _iki(zz, mm, geo, c)}
    if dunya is not None:
        from gercek.dunya import uygula
        z, m = uygula(z, m, geo.f, int(dunya), True)
    bas = z.shape[1] // 2 - int(0.8 / geo.tsamp_s)
    P = _desen(desen, z, m, geo, bas, snr, tohum)
    agirlik = np.abs(P).sum(0)
    c_ham = int(round(np.sum(np.arange(z.shape[1]) * agirlik) / max(agirlik.sum(), 1e-12)))
    c_dmt = dmt_merkezi(P, m, geo)
    ekli, m2 = _isle(z, m, geo, None, P)
    from gercek.tarama import dm_listesi
    from moduller.rf.arama import aday_ara
    esik_e = 0.05 * agirlik.max()
    ilk = int(np.argmax(agirlik > esik_e))
    son = int(len(agirlik) - np.argmax((agirlik > esik_e)[::-1]))
    arama = any(ilk - 80 <= b.t0_ornek + b.w_ornek / 2 <= son + 80
                for b in aday_ara(ekli, geo, dm_listesi(geo, m2), esik=6.0, kanal_maske=m2))
    saf, m3 = _isle(z, m, geo, None)
    return {"ekli": _iki(ekli, m2, geo, c_ham, c_dmt), "saf": _iki(saf, m3, geo, c_ham, c_dmt), "arama": arama}


def _is(a):
    tur = a[0]
    if tur == "parca":
        _, gun, i, dunya, rol, yon = a
        return [(rol, yon, t, wx, wy, np.nan) for wx, wy, t in _parca(gun, i, dunya)]
    if tur == "katalog":
        _, gun, t, kimlik = a
        from sentetik.fizik import dm_gecikme_s
        from gercek.egitim_kumesi import F_ALT_AKTIF, F_UST
        orta = t + 0.5 * float(dm_gecikme_s(565.0, np.array([F_ALT_AKTIF]), F_UST)[0])   # süpürmenin ortası (ham)
        wx, _ = _odak(gun, orta)["ekli"]
        _, wy = _odak(gun, t)["ekli"]                                                    # DM–zaman: varışta (t)
        return [("katalog", kimlik, t, wx, wy, np.nan)]
    _, gun, desen, snr, i = a
    rng = np.random.default_rng([int(gun), N3_TURLER.index(desen), int(snr), i, TOHUM])
    from gercek.dunya_deney import _yollar
    from moduller.rf.okuyucu import FilDosyasi
    sure = FilDosyasi(_yollar()[gun]).sure_s
    t = float(rng.uniform(6.0, sure - 6.0))
    o = _odak(gun, t, dunya=int(rng.integers(21, 25)), desen=desen, snr=snr, tohum=i)
    return [(f"n3_{desen}_ekli", f"{i}:{int(o['arama'])}", t, *o["ekli"], snr),
            (f"n3_{desen}_saf", str(i), t, *o["saf"], snr)]


def isler(gun: str, n_parca: int = N_PARCA) -> list[tuple]:
    from gercek.dunya_deney import _yollar
    from gercek.katalog import katalog_oku
    from gercek.tarama import PARCA_S, SEYRELTME
    from moduller.rf.okuyucu import FilDosyasi
    d = FilDosyasi(_yollar()[gun])
    n = int(d.sure_s // (round(PARCA_S / (d.geometri.tsamp_s * SEYRELTME)) * d.geometri.tsamp_s * SEYRELTME))
    rng = np.random.default_rng([int(gun), TOHUM])
    out = []
    for rol, ks in ROLLER.items():
        for k in ks:
            for i in sorted(rng.choice(n, min(n_parca, n), replace=False)):
                out.append(("parca", gun, int(i), k, rol, f"d{k}"))
    out += [("parca", gun, i, None, "ileri", "ileri") for i in range(n)]
    out += [("katalog", gun, k.t_s, k.kimlik) for k in katalog_oku() if k.gun == gun and 6.0 < k.t_s < d.sure_s - 6.0]
    out += [("n3", gun, t, s, i) for t in N3_TURLER for s in SNR_DUZEYLERI for i in range(N3_ADET)]
    return out


def disa_aktar(gun: str, isci: int = 4, n_parca: int = N_PARCA, ek: str = "_a3") -> str:
    X, Y, rol, etiket, t, snr = [], [], [], [], [], []
    with ProcessPoolExecutor(isci) as ex:
        for sonuc in ex.map(_is, isler(gun, n_parca), chunksize=4):
            for r, e, ts, wx, wy, s in sonuc:
                X.append(wx.astype(np.float16))
                Y.append(wy.astype(np.float16))
                rol.append(r)
                etiket.append(str(e))
                t.append(float(ts))
                snr.append(float(s))
    os.makedirs(CIKTI, exist_ok=True)
    yol = os.path.join(CIKTI, f"pencere_{gun}{ek}.npz")
    np.savez_compressed(yol, X=np.stack(X), Y=np.stack(Y), rol=np.array(rol), etiket=np.array(etiket), t_s=np.array(t),
                        n3_snr=np.array(snr), pencere_s=np.array(2.0), olcekler=np.array([0.1, 0.5, 2.0]))
    return yol


if __name__ == "__main__":
    for g in (sys.argv[1:] or ["57644", "57645"]):
        print(disa_aktar(g))
