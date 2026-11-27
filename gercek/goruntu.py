"""Aday resimleri (18. dal, ön kayıt: docs/superpowers/specs/2026-11-11-derin-ag-design.md): her aday için 2 × 64 × 64
resim — (0) frekans–zaman (adayın DM'iyle hizalı) ve (1) DM–zaman "röntgen" (±50 pc/cm³). Olumlular da olumsuzlar gibi
ARAMANIN bulduğu konuma ortalanır. Dışa aktarılan .npz, Colab'daki evrişimli ağın girdisidir.
Bağlı: gercek.kesit, gercek.kanit (negatif DM'e izin veren kaydırma), gercek.dunya_deney, gercek.egitim_kumesi.
"""
from __future__ import annotations

import csv
import os
import sys

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np

from gercek.kanit import kaydir_topla

KANAL, BIN, DM_YARI = 64, 64, 50.0
YONTEM = "svd_prizma"


def _binle(seri: np.ndarray, i0: int, bw: int) -> np.ndarray:
    bas = i0 - (BIN // 2) * bw
    out = np.zeros(BIN, np.float64)
    for k in range(BIN):
        a = bas + k * bw
        if 0 <= a and a + bw <= seri.size:
            out[k] = seri[a:a + bw].sum()
    return out


def _olcekle(satir: np.ndarray) -> np.ndarray:
    """Dışı-darbe (merkezin ±8 kutusu hariç) ortanca ve MAD ile ölçek."""
    dis = np.r_[satir[:BIN // 2 - 8], satir[BIN // 2 + 8:]]
    med = float(np.median(dis))
    mad = 1.4826 * float(np.median(np.abs(dis - med)))
    return (satir - med) / mad if mad > 0 else satir - med


def goruntu(z: np.ndarray, m: np.ndarray, geo, dm: float, i0: int, w: int) -> np.ndarray:
    """z: temizlenmiş kesit (kanal × örnek, maskeli kanallar 0); i0: adayın en üst kanaldaki kutu MERKEZİ (örnek)."""
    bw = max(int(w) // 2, 1)
    f = np.asarray(geo.f)
    from sentetik.fizik import dm_gecikme_s
    kay = np.rint(dm_gecikme_s(dm, f, f[0]) / geo.tsamp_s).astype(int)
    ft = np.zeros((KANAL, BIN))
    for c in range(min(KANAL, z.shape[0])):
        if not m[c]:
            continue
        seri = np.zeros(z.shape[1])
        s = int(kay[c])
        if 0 <= s < z.shape[1]:
            seri[: z.shape[1] - s] = z[c, s:]
        ft[c] = _olcekle(_binle(seri, i0, bw))
    dt = np.zeros((KANAL, BIN))
    for j, d in enumerate(np.linspace(dm - DM_YARI, dm + DM_YARI, KANAL)):
        seri, _ = kaydir_topla(z, m, geo, float(d))
        dt[j] = _binle(seri, i0, bw)
    dt = (dt - np.median(dt)) / max(1.4826 * float(np.median(np.abs(dt - np.median(dt)))), 1e-9)
    return np.stack([ft, dt]).astype(np.float32)


# ---------------------------------------------------------------- gerçek veri


def _aday_resmi(dosya, gun: str, t_s: float, dm: float, w_s: float, yon: str):
    from gercek.egitim_kumesi import YARIM_PENCERE_S
    from gercek.dunya import yon_coz
    from gercek.kesit import ham_kesit, hazirla
    t0, t1 = t_s - YARIM_PENCERE_S, t_s + YARIM_PENCERE_S
    if t0 < 0 or t1 > dosya.sure_s:
        return None
    x, geo = ham_kesit(dosya, t0, t1)
    z, m = hazirla(x, geo, yon, yontem=YONTEM)
    o = int(round(YARIM_PENCERE_S / geo.tsamp_s))
    if yon_coz(yon)[0]:
        o = z.shape[1] - 1 - o
    return goruntu(z, m, geo, dm, o, max(int(round(w_s / geo.tsamp_s)), 1))


def _ekleme_resmi(dosya, gun: str, i: int, yon: str, tohum: int):
    """egitim_kumesi.ekleme_satiri'yi aynen tekrarlar (aynı tohum → aynı darbe), aramanın bulduğu konumda resim."""
    from gercek.egitim_kumesi import EN_AZ_SNR, F_ALT_AKTIF, F_UST, YARIM_PENCERE_S
    from gercek.kesit import EklenenDarbe, ham_kesit, hazirla
    from gercek.tarama import dm_listesi
    from moduller.rf.arama import aday_ara
    from sentetik.fizik import K_DM
    rng = np.random.default_rng([int(gun), i, tohum])
    tau = float(rng.uniform(YARIM_PENCERE_S + 1, dosya.sure_s - YARIM_PENCERE_S - 1))
    x, geo = ham_kesit(dosya, tau - YARIM_PENCERE_S, tau + YARIM_PENCERE_S)
    dm = float(rng.uniform(455, 645))
    supurme = K_DM * dm * (F_ALT_AKTIF ** -2 - F_UST ** -2) / geo.tsamp_s
    merkez = int(x.shape[1] // 2 - supurme // 2)
    d = EklenenDarbe(dm, merkez, float(np.exp(rng.uniform(np.log(5e-4), np.log(0.015)))),
                     float(rng.uniform(1150, 1775)), float(np.exp(rng.uniform(np.log(80), np.log(1000)))),
                     float(np.exp(rng.uniform(np.log(6), np.log(30)))))
    z, m = hazirla(x, geo, yon, ekle=d, yontem=YONTEM)
    ad = [a for a in aday_ara(z, geo, dm_listesi(geo, m), esik=EN_AZ_SNR, kanal_maske=m)
          if abs(a.t0_ornek + a.w_ornek / 2 - merkez) <= max(a.w_ornek, 10)]
    if not ad:
        return None
    b = max(ad, key=lambda a: a.snr)
    return goruntu(z, m, geo, b.dm, int(round(b.t0_ornek + b.w_ornek / 2)), b.w_ornek)


def _is(a):
    from moduller.rf.okuyucu import FilDosyasi
    yol, r = a
    d = FilDosyasi(yol)
    if r["kaynak"] == "ekleme":
        from gercek.dunya_deney import EKLEME_TOHUM
        g = _ekleme_resmi(d, r["gun"], int(r["anahtar"][1:]), r["yon"], EKLEME_TOHUM)
    else:
        g = _aday_resmi(d, r["gun"], float(r["t_s"]), float(r["dm"]), float(r["w_s"]), r["yon"] or "ileri")
    return r["_kimlik"], (None if g is None else g.astype(np.float16))


def disa_aktar(cikti: str, isci: int) -> dict:
    """15. dalın dünya kümesi (d1–d24 adayları ve A eklemeleri) + 12. dalın ileri adayları → tek .npz."""
    from gercek.dunya_deney import _yollar
    kok = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    rows = []
    with open(os.path.join(kok, "data", "gercek", "dunya", "kume.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["kaynak"] == "ekleme" or (r["kaynak"] == "dunya_aday" and r["yon"].startswith("d") and r["t_s"]):
                rows.append(r)
    with open(os.path.join(kok, "data", "gercek", "siniflandirici_svd_prizma", "kume.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["kaynak"] == "ileri_aday" and r["t_s"]:
                rows.append({**r, "yon": "ileri"})
    for k, r in enumerate(rows):
        r["_kimlik"] = k
    yollar = _yollar()
    from concurrent.futures import ProcessPoolExecutor
    X = np.zeros((len(rows), 2, KANAL, BIN), np.float16)
    ok = np.zeros(len(rows), bool)
    with ProcessPoolExecutor(isci) as ex:
        for k, g in ex.map(_is, [(yollar[r["gun"]], r) for r in rows], chunksize=16):
            if g is not None:
                X[k], ok[k] = g, True
    sutun = lambda ad, t=str: np.array([t(r[ad]) if r.get(ad, "") != "" else t(0) for r in rows])
    np.savez_compressed(cikti, X=X[ok], gun=sutun("gun")[ok], kaynak=sutun("kaynak")[ok], yon=sutun("yon")[ok],
                        sinif=np.array([1 if r["kaynak"] == "ekleme" else 0 for r in rows])[ok],
                        t_s=sutun("t_s", float)[ok], dm=sutun("dm", float)[ok], w_s=sutun("w_s", float)[ok],
                        snr=sutun("snr", float)[ok], anahtar=sutun("anahtar")[ok])
    return {"toplam": len(rows), "resim": int(ok.sum()), "eksik": int((~ok).sum())}


if __name__ == "__main__":
    kok = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    yol = os.path.join(kok, "data", "gercek", "derin_ag", "resimler.npz")
    os.makedirs(os.path.dirname(yol), exist_ok=True)
    print(disa_aktar(yol, max((os.cpu_count() or 4) - 2, 1)), flush=True)
