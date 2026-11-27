"""33. dal: bilinmeyen dedektörünün Lovell girdisi (ön kayıt docs/superpowers/specs/2026-11-13-bilinmeyen-lovell-design.md).
Aşama 3'ün iki kademesi (ham çok ölçekli + DM −1000…+1000 DM–zaman) Lovell kesitlerinde: tam kanal (28. dal Ek 1 kuralı),
seyreltme 3. Roller dosya × dünya (A d1–d8, B d9–d20, C d21–d24; dünya başına rastgele 3 parça), ileri veri, liste darbeleri
ve N3 eklemeleri (beş tür × S/N 30/60/120 × 40; ön ölçüm grubu = ilk 8 dosya, sınama grubu = kalan 23). Çıktı
data/lovell/pencere/pencere_lovell.npz. Bağlı: gercek (lovell, lovell_deney, pencere, pencere_disa, dunya, tarama),
kiyas.yontemler, moduller.rf.
"""
from __future__ import annotations

import os
import sys
from concurrent.futures import ProcessPoolExecutor

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CIKTI = os.path.join(KOK, "data", "lovell", "pencere")
ROLLER = {"A": range(1, 9), "B": range(9, 21), "C": range(21, 25)}
PARCA_DUNYA = 3
TURLER = ("trombon", "dizi", "ters", "ton", "bilinen")
SNR_DUZEYLERI = (30.0, 60.0, 120.0)
N3_ADET = 40
TOHUM = 33
# Arka uç kancaları (gercek.hizli_pencere.kullan): None = donmuş işlemci sürümleri. Yalnız hesap düzeni değişir, yöntem aynı.
ARKA = {"svd": None, "dms": None}


def _dms(z, m, geo):
    from gercek.pencere import dm_serileri
    return ARKA["dms"](z, m, geo) if ARKA["dms"] else dm_serileri(z, m, geo)


def hazirla(yol: str):
    from gercek.lovell import dagilma_kanal_kati, uyarlama
    from moduller.rf.modul import RFGeometri
    from moduller.rf.okuyucu import FilDosyasi
    d = FilDosyasi(yol)
    u = uyarlama(d.n_kanal, d.geometri.tsamp_s)
    f0 = np.asarray(d.geometri.f_mhz, float)
    kat = dagilma_kanal_kati(d.n_kanal, float(abs(f0[1] - f0[0])), float(f0.min()), d.geometri.tsamp_s * u["seyreltme"], dm=650.0)
    u = {**u, "kanal_kat": kat, "kanal_cikis": d.n_kanal // kat}
    from gercek.lovell import kanal_indir
    geo = RFGeometri(d.geometri.tsamp_s * u["seyreltme"], kanal_indir(f0, kat))
    return d, geo, u


def _oku(d, u, bas_s: float, sure_s: float):
    from gercek.lovell import kanal_indir
    from gercek.tarama import normallestir, seyrelt
    t = d.geometri.tsamp_s
    a = max(int(bas_s / t), 0)
    n = min(int(sure_s / t), d.n_ornek - a)
    x = d.parca(a, n).astype(np.float64)
    return normallestir(seyrelt(kanal_indir(x, u["kanal_kat"]), u["seyreltme"]))


def _temizle(z, m, geo, dunya=None, ekle=None):
    from gercek.dunya import permutasyon
    from kiyas.yontemler import YONTEMLER
    if dunya is not None:
        p = permutasyon(z.shape[0], np.flatnonzero(m), int(dunya), True)
        z, m = z[p], m[p]
    if ekle is not None:
        z = z + ekle
    if ARKA["svd"]:
        z = np.asarray(z, np.float64)
        z = z - ARKA["svd"](z, geo)
    else:
        z = np.array(YONTEMLER["svd_prizma"](z, geo), dtype=np.float64)
    z[~m] = 0.0
    return z, m


def _iki(z, m, geo, c_ham, c_dmt):
    from gercek.pencere import cok_olcekli, dmt_cok_olcekli
    return cok_olcekli(z, m, geo, c_ham), dmt_cok_olcekli(_dms(z, m, geo), geo, c_dmt)


def parca_pencereleri(yol: str, i: int, dunya=None):
    """i. 8 s'lik parça → örtüşmeyen 2 s pencereleri (iki temsil)."""
    from gercek.pencere import cok_olcekli, dmt_cok_olcekli, merkezler
    d, geo, u = hazirla(yol)
    z, m = _oku(d, u, i * 8.0, 8.0)
    z, m = _temizle(z, m, geo, dunya)
    s = _dms(z, m, geo)
    return [(cok_olcekli(z, m, geo, c), dmt_cok_olcekli(s, geo, c), i * 8.0 + c * geo.tsamp_s) for c in merkezler(z.shape[1], geo.tsamp_s)]


def odak(yol: str, t_s: float, dunya=None, desen=None, snr=60.0, tohum=0, ayna: bool = False) -> dict:
    """t_s merkezli 8 s kesit (Aşama 3 ile aynı yerleştirme kuralları); desen varsa eklemeli + eklemesiz + arama bayrağı."""
    from gercek.dunya import permutasyon
    from gercek.pencere import dmt_merkezi
    from gercek.pencere_disa import _desen
    d, geo, u = hazirla(yol)
    z, m = _oku(d, u, t_s - 4.0, 8.0)
    if desen is None:
        zz, mm = _temizle(z, m, geo, dunya)
        c = z.shape[1] // 2
        return {"ekli": _iki(zz, mm, geo, c, c)}
    if dunya is not None:
        p = permutasyon(z.shape[0], np.flatnonzero(m), int(dunya), True)
        z, m = z[p], m[p]
    bas = z.shape[1] // 2 - int(0.3 / geo.tsamp_s)
    P = _desen(desen, z, m, geo, bas, snr, tohum)
    ag = np.abs(P).sum(0)
    c_ham = int(round(np.sum(np.arange(z.shape[1]) * ag) / max(ag.sum(), 1e-12)))
    c_dmt = dmt_merkezi(P, m, geo)
    ekli, m2 = _temizle(z, m, geo, None, P)
    arama = _bayrak(ekli, m2, geo, ag)
    saf, m3 = _temizle(z, m, geo, None)
    out = {"ekli": _iki(ekli, m2, geo, c_ham, c_dmt), "saf": _iki(saf, m3, geo, c_ham, c_dmt), "arama": arama}
    if ayna:                                     # 34. dal: zaman-ters klasik arama (negatif DM), ekli ve saf kesitte
        out["ayna"] = _bayrak(ekli, m2, geo, ag, ayna=True)
        out["ayna_saf"] = _bayrak(saf, m3, geo, ag, ayna=True)
    return out


def _bayrak(veri, m, geo, ag, ayna: bool = False) -> bool:
    """Klasik arama bayrağı (tam kanal, DM 450–650, S/N ≥ 6): desen enerjisinin %5 üstü bölge ± 80 örnekte aday var mı.
    ayna=True: veri zamanda ters çevrilir (negatif DM → pozitif DM), bölge aynalanır; arama aynı donmuş fonksiyon."""
    from gercek.tarama import dm_listesi
    from moduller.rf.arama import aday_ara
    e = 0.05 * ag.max()
    ilk, son = int(np.argmax(ag > e)), int(len(ag) - np.argmax((ag > e)[::-1]))
    if ayna:
        veri = np.ascontiguousarray(np.asarray(veri)[:, ::-1])
        ilk, son = len(ag) - son, len(ag) - ilk
    return any(ilk - 80 <= b.t0_ornek + b.w_ornek / 2 <= son + 80
               for b in aday_ara(veri, geo, dm_listesi(geo, m, (450.0, 650.0)), esik=6.0, kanal_maske=m))


def _is(a):
    tur = a[0]
    if tur == "parca":
        _, yol, i, dunya, rol, grup, ad = a
        return [(rol, f"d{dunya}" if dunya else "ileri", grup, ad, t, wx, wy, np.nan) for wx, wy, t in parca_pencereleri(yol, i, dunya)]
    if tur == "katalog":
        _, yol, t, grup, ad = a
        from sentetik.fizik import dm_gecikme_s
        d, geo, _ = hazirla(yol)
        f = np.asarray(geo.f)
        orta = t + 0.5 * float(dm_gecikme_s(565.0, np.array([f.min()]), f.max())[0])
        wx, _ = odak(yol, orta)["ekli"]
        _, wy = odak(yol, t)["ekli"]
        return [("katalog", "liste", grup, ad, t, wx, wy, np.nan)]
    _, yol, desen, snr, i, grup, ad, sure = a
    rng = np.random.default_rng([TOHUM, TURLER.index(desen), int(snr), i, 0 if grup == "on" else 1])
    t = float(rng.uniform(4.5, sure - 4.5))
    o = odak(yol, t, dunya=int(rng.integers(21, 25)), desen=desen, snr=snr, tohum=i)
    return [(f"n3_{desen}_ekli", f"{i}:{int(o['arama'])}", grup, ad, t, *o["ekli"], snr),
            (f"n3_{desen}_saf", str(i), grup, ad, t, *o["saf"], snr)]


def isler() -> list[tuple]:
    from gercek.lovell import liste_oku
    from gercek.lovell_deney import LISTE, bolustur, dosyalar
    on, sin = bolustur(dosyalar())
    rng = np.random.default_rng(TOHUM)
    out = []
    for grup, es in (("on", on), ("sinama", sin)):
        for e in es:
            for rol, ks in ROLLER.items():
                for k in ks:
                    for i in sorted(rng.choice(7, PARCA_DUNYA, replace=False)):
                        out.append(("parca", e["tam"], int(i), k, rol, grup, e["ad"]))
            out += [("parca", e["tam"], i, None, "ileri", grup, e["ad"]) for i in range(7)]
        ad2yol = {e["ad"]: e["tam"] for e in es}
        out += [("katalog", ad2yol[b["dosya"]], b["t_s"], grup, b["dosya"]) for b in liste_oku(LISTE) if b["dosya"] in ad2yol
                and 4.5 < b["t_s"] < 55.5]
        for t in TURLER:
            for s in SNR_DUZEYLERI:
                for i in range(N3_ADET):
                    e = es[int(rng.integers(len(es)))]
                    out.append(("n3", e["tam"], t, s, i, grup, e["ad"], 60.0))
    return out


ALANLAR = ("rol", "etiket", "grup", "dosya", "t_s", "X", "Y", "n3_snr")


def _kaydet(yol, kol):
    gecici = yol + ".tmp.npz"
    np.savez_compressed(gecici, X=np.stack(kol["X"]), Y=np.stack(kol["Y"]), rol=np.array(kol["rol"]), etiket=np.array(kol["etiket"]),
                        grup=np.array(kol["grup"]), dosya=np.array(kol["dosya"]), t_s=np.array(kol["t_s"]),
                        n3_snr=np.array(kol["n3_snr"]), pencere_s=np.array(2.0))
    os.replace(gecici, yol)               # yarım yazılmış dosya kalmasın


def bloklar_isle(tum: list, is_fn, klasor: str, blok: int = 100, isci: int = 4, birlestir_yol: str | None = None,
                 havuz: str = "surec") -> str | None:
    """İş listesini blok blok işler; her blok ayrı dosyaya yazılır, var olan bloklar atlanır (bilgisayar kapanırsa kaldığı
    yerden devam). Bütün bloklar hazırsa ve birlestir_yol verilmişse sırayla birleştirir. isci ≤ 1: sıralı (test için).
    havuz="is_parcacigi": tek süreç, iş parçacıkları (GPU sürümü; numpy medyanları ve torch GIL'i bırakır, süreç kilitlenmesi
    olmaz)."""
    import time
    os.makedirs(klasor, exist_ok=True)
    n_blok = (len(tum) + blok - 1) // blok
    bas = time.time()
    yapilan = 0
    import multiprocessing
    # "spawn": Linux'ta (Colab) matris kitaplığı iş parçacıkları başladıktan sonra fork edilen süreçler kilitlenebiliyor
    # (Colab'da 27 dk hiç blok bitmedi); Windows zaten spawn kullanır.
    from concurrent.futures import ThreadPoolExecutor
    if isci <= 1:
        ex = None
    elif havuz == "is_parcacigi":
        ex = ThreadPoolExecutor(isci)
    else:
        ex = ProcessPoolExecutor(isci, mp_context=multiprocessing.get_context("spawn"))
    try:
        for b in range(n_blok):
            yol = os.path.join(klasor, f"blok_{b:03d}.npz")
            if os.path.isfile(yol):
                continue
            parca = tum[b * blok:(b + 1) * blok]
            kol = {k: [] for k in ALANLAR}
            for sonuc in (ex.map(is_fn, parca) if ex else map(is_fn, parca)):
                for r, e, g, ad, t, wx, wy, s in sonuc:
                    for k, v in zip(ALANLAR, (r, e, g, ad, float(t), wx.astype(np.float16), wy.astype(np.float16), float(s))):
                        kol[k].append(v)
            _kaydet(yol, kol)
            yapilan += 1
            kalan = sum(not os.path.isfile(os.path.join(klasor, f"blok_{i:03d}.npz")) for i in range(n_blok))
            gecen = time.time() - bas
            print(f"blok {b + 1}/{n_blok} bitti · bu oturumda {gecen / 60:.1f} dk · kalan {kalan} blok, ~{gecen / yapilan * kalan / 60:.0f} dk",
                  flush=True)
    finally:
        if ex:
            ex.shutdown()
    if birlestir_yol is None or any(not os.path.isfile(os.path.join(klasor, f"blok_{i:03d}.npz")) for i in range(n_blok)):
        return None
    kol = {k: [] for k in ALANLAR}
    for b in range(n_blok):
        V = np.load(os.path.join(klasor, f"blok_{b:03d}.npz"))
        for k in ALANLAR:
            kol[k].extend(list(V[k]))
    _kaydet(birlestir_yol, kol)
    return birlestir_yol


def disa_aktar(isci: int = 4, is_parcacigi: int = 2) -> str | None:
    """İşçi başına matris kitaplığı iş parçacığı sınırlanır (4 işçi × 8 iş parçacığı 8 çekirdekte birbirini ~10 kat
    yavaşlatıyordu; ölçüldü). Kaldığı yerden devam eder (data/lovell/pencere/bloklar/)."""
    for k in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
        os.environ[k] = str(is_parcacigi)
    return bloklar_isle(isler(), _is, os.path.join(CIKTI, "bloklar"), isci=isci,
                        birlestir_yol=os.path.join(CIKTI, "pencere_lovell.npz"))


def disa_aktar_gpu(isci: int = 6) -> str | None:
    """GPU sürümü (Colab): SVD prizma Gram yoluyla ve DM–zaman serileri torch ile GPU'da (gercek.hizli_pencere; eşdeğerlik
    testli); tek süreç, iş parçacığı havuzu. Aynı bloklar klasörü: işlemci sürümünün yarım bıraktığı yerden de devam eder."""
    from gercek import hizli_pencere as H
    H.kullan("torch")
    try:
        return bloklar_isle(isler(), _is, os.path.join(CIKTI, "bloklar"), isci=isci, havuz="is_parcacigi",
                            birlestir_yol=os.path.join(CIKTI, "pencere_lovell.npz"))
    finally:
        H.kullan(None)


if __name__ == "__main__":
    print(disa_aktar())
