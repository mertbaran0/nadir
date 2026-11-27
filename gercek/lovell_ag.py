"""40. dal (ön kayıt docs/superpowers/specs/2026-11-19-ag-lovell-design.md): öğrenen görüntü ağının (18. dal) Lovell'e
taşınması için aday resimleri. Ek 1 kuralıyla tarama (tam kanal, seyreltme 3, Gram SVD prizma), dünyalar (eğitim d1–d4, eşik
d9–d16, denetim d21–d24) ve d1–d4'e eklenen darbeler; resim 18. dal tanımı, 64'ten çok kanal 64 satıra gruplanır.
Çıktı data/lovell/ag/resimler_lovell.npz (Colab: colab/ag_lovell_tek_hucre.py). Bağlı: gercek (goruntu, lovell, pencere_lovell,
hizli_pencere, dunya, tarama, bilinmeyen_tur), moduller.rf.
"""
from __future__ import annotations

import json
import os
import sys

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CIKTI = os.path.join(KOK, "data", "lovell", "ag")
DM_ARALIK = (450.0, 650.0)
ROL = {**{d: "egitim" for d in (1, 2, 3, 4)}, **{d: "esik" for d in range(9, 17)}, **{d: "denetim" for d in (21, 22, 23, 24)},
       **{d: "s2" for d in range(25, 33)}, "R": "R"}   # 41. dal: S2 sınama dünyaları ve R ailesi (zaman tersi)
EKLEME_ADET = 6
TOHUM = 40


def goruntu_genel(z, m, geo, dm: float, i0: int, w: int) -> np.ndarray:
    """18. dal resmi; 64 kanalda gercek.goruntu.goruntu ile birebir. Fazla kanalda frekans–zaman satırları: kanal başına hizalı
    ve kutulanmış seriler bitişik 64 gruba (aktif kanallar) ortalanır, sonra satır başına aynı sağlam ölçek."""
    from gercek.goruntu import BIN, DM_YARI, KANAL, _binle, _olcekle, goruntu
    from gercek.kanit import kaydir_topla
    from sentetik.fizik import dm_gecikme_s
    if z.shape[0] <= KANAL:
        return goruntu(z, m, geo, dm, i0, w)
    bw = max(int(w) // 2, 1)
    f = np.asarray(geo.f)
    kay = np.rint(dm_gecikme_s(dm, f, f[0]) / geo.tsamp_s).astype(int)
    n = z.shape[1]
    kutu = np.zeros((z.shape[0], BIN))
    for c in np.flatnonzero(m):
        seri = np.zeros(n)
        s = int(kay[c])
        if 0 <= s < n:
            seri[: n - s] = z[c, s:]
        kutu[c] = _binle(seri, i0, bw)
    ft = np.zeros((KANAL, BIN))
    for j, g in enumerate(np.array_split(np.arange(z.shape[0]), KANAL)):
        a = g[m[g]]
        if a.size:
            ft[j] = _olcekle(kutu[a].mean(0))
    dt = np.zeros((KANAL, BIN))
    for j, d in enumerate(np.linspace(dm - DM_YARI, dm + DM_YARI, KANAL)):
        seri, _ = kaydir_topla(z, m, geo, float(d))
        dt[j] = _binle(seri, i0, bw)
    dt = (dt - np.median(dt)) / max(1.4826 * float(np.median(np.abs(dt - np.median(dt)))), 1e-9)
    return np.stack([ft, dt]).astype(np.float32)


def _temizle(z, m, geo):
    from gercek.hizli_pencere import svd_prizma_gram
    t = np.asarray(z, np.float64) - svd_prizma_gram(z, geo)
    return np.where(m[:, None], t, 0.0)


def parca_adaylari(z, m, geo, esik: float = 6.0):
    """Normalleştirilmiş parça → [(Bulgu, resim)]: Gram SVD temizleme + donmuş tek darbe araması (tara_dosya ile aynı)."""
    from gercek.tarama import dm_listesi
    from moduller.rf.arama import aday_ara
    t = _temizle(z, m, geo)
    return [(a, goruntu_genel(t, m, geo, a.dm, int(round(a.t0_ornek + a.w_ornek / 2)), a.w_ornek))
            for a in aday_ara(t, geo, dm_listesi(geo, m, DM_ARALIK), esik=esik, kanal_maske=m)]


def ekle_ve_bul(z, m, geo, merkez: int, dm: float, snr: float, tohum: int):
    """Darbe eklenir ("bilinen" deseni, 30. dal gercek.pencere_disa._desen ile aynı: 2 ms, geniş bant), toplam S/N = snr;
    temizlenir, aranır; merkeze en yakın en güçlü aday resmi ya da None."""
    from gercek import bilinmeyen_tur as BT
    P = BT._darbe(geo, m, int(merkez), float(dm), 0.002, float(np.mean(np.asarray(geo.f)[m])), 2 * float(np.ptp(np.asarray(geo.f)[m])),
                  z.shape[1])
    P = P * (float(snr) / np.sqrt(np.sum(P ** 2)))
    ad = [(a, r) for a, r in parca_adaylari(np.asarray(z, np.float64) + P, m, geo, 6.0)
          if abs(a.t0_ornek + a.w_ornek / 2 - merkez) <= max(a.w_ornek, 10)]
    return max(ad, key=lambda x: x[0].snr)[1] if ad else None


def _is(a) -> dict:
    """Bir iş: ("tara", yol, ad, dunya) ya da ("ekle", yol, ad, dunya)."""
    from gercek.dunya import permutasyon
    from gercek.pencere_lovell import _oku, hazirla
    from gercek.tarama import PARCA_S, normallestir, ortusme_ornek, seyrelt
    from gercek.lovell import kanal_indir
    tur, yol, ad, dunya = a
    d, geo, u = hazirla(yol)
    kayit = []

    def dunyala(z, m):
        if dunya is None:
            return z, m
        if dunya == "R":                                   # 41. dal R ailesi: yalnız zaman tersi, kanallar yerinde
            return np.asarray(z)[:, ::-1], m
        p = permutasyon(z.shape[0], np.flatnonzero(m), int(dunya), True)
        return z[p], m[p]
    if tur == "tara":
        kendi = int(round(PARCA_S / geo.tsamp_s))
        ovl = ortusme_ornek(geo, DM_ARALIK)
        n_top = d.n_ornek // u["seyreltme"]
        bas = 0
        while bas < n_top:
            n = min(kendi + ovl, n_top - bas)
            if n < 64:
                break
            x = seyrelt(kanal_indir(d.parca(bas * u["seyreltme"], n * u["seyreltme"]).astype(np.float64), u["kanal_kat"]),
                        u["seyreltme"])
            z, m = dunyala(*normallestir(x))
            for b, r in parca_adaylari(z, m, geo, 6.0):
                if 0 <= b.t0_ornek < kendi or (bas + kendi >= n_top and b.t0_ornek >= 0):
                    kayit.append({"kaynak": "aday", "t_s": round((bas + b.t0_ornek + b.w_ornek / 2) * geo.tsamp_s, 4),
                                  "dm": float(b.dm), "w_s": b.w_ornek * geo.tsamp_s, "snr": float(b.snr), "X": r})
            bas += kendi
    else:
        sure = d.sure_s
        for k in range(EKLEME_ADET):
            rng = np.random.default_rng([TOHUM, int(dunya), k, sum(map(ord, ad))])
            t = float(rng.uniform(4.5, sure - 4.5))
            dm = float(rng.uniform(455.0, 645.0))
            snr = float(np.exp(rng.uniform(np.log(6.0), np.log(30.0))))
            z, m = dunyala(*_oku(d, u, t - 4.0, 8.0))
            r = ekle_ve_bul(z, m, geo, z.shape[1] // 2, dm, snr, k)
            if r is not None:
                kayit.append({"kaynak": "ekleme", "t_s": t, "dm": dm, "w_s": 0.0, "snr": snr, "X": r})
    return {"is": [tur, ad, dunya], "kayit": kayit}


def R_zamani_ileriye(t_s: float, w_s: float, tsamp: float, kendi: int, ovl: int, n_top: int) -> float:
    """R ailesi (41. dal): `_is` adayın zamanını ters çevrilmiş parçanın İÇİNDEN yazar (t = bas + t0 + w/2). Parlak ileri
    maskesi ileri zamanda uygulandığı için zaman ileriye çevrilir: parça başı bas (kendi katı; son parça sınırlı), parça
    uzunluğu n = min(kendi + ovl, n_top − bas), ileri zaman = bas + (n − (x − bas))."""
    x, w = t_s / tsamp, w_s / tsamp
    son_bas = ((n_top - 1) // kendi) * kendi
    bas = min(int(np.floor((x - w / 2) / kendi)) * kendi, son_bas)
    n = min(kendi + ovl, n_top - bas)
    return float((2 * bas + n - x) * tsamp)


def R_ileri_zamanlar(dosya: np.ndarray, t_s: np.ndarray, w_s: np.ndarray) -> np.ndarray:
    """R satırları için ileri zamanlar (dosya başına geometri `hazirla` ile, tarama kuralı `_is` ile aynı)."""
    from gercek.lovell_deney import dosyalar
    from gercek.pencere_lovell import hazirla
    from gercek.tarama import PARCA_S, ortusme_ornek
    tam = {e["ad"]: e["tam"] for e in dosyalar()}
    geo_onbellek = {}
    out = np.empty(len(t_s))
    for i, (f, t, w) in enumerate(zip(dosya, t_s, w_s)):
        f = str(f)
        if f not in geo_onbellek:
            d, geo, u = hazirla(tam[f])
            geo_onbellek[f] = (geo.tsamp_s, int(round(PARCA_S / geo.tsamp_s)), ortusme_ornek(geo, DM_ARALIK),
                               d.n_ornek // u["seyreltme"])
        out[i] = R_zamani_ileriye(float(t), float(w), *geo_onbellek[f])
    return out


def isler() -> list[tuple]:
    from gercek.lovell_deney import dosyalar
    out = []
    for e in dosyalar():
        out += [("tara", e["tam"], e["ad"], d) for d in (None, *ROL)]
        out += [("ekle", e["tam"], e["ad"], d) for d, r in ROL.items() if r == "egitim"]
    return out


def topla(isci: int = 3) -> str:
    """İş başına .npz (kaldığı yerden devam); hepsi bitince data/lovell/ag/resimler_lovell.npz. İşçi başına 1 iş parçacığı."""
    import multiprocessing
    from concurrent.futures import ProcessPoolExecutor
    from gercek.lovell_deney import bolustur, dosyalar
    for k in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
        os.environ[k] = "1"
    kl = os.path.join(CIKTI, "is")
    os.makedirs(kl, exist_ok=True)
    tum = isler()
    yol = lambda a: os.path.join(kl, f"{a[0]}_{a[2]}_{a[3] or 'ileri'}.json")
    kalan = [a for a in tum if not os.path.isfile(yol(a))]
    if kalan:
        with ProcessPoolExecutor(isci, mp_context=multiprocessing.get_context("spawn")) as ex:
            for j, (a, r) in enumerate(zip(kalan, ex.map(_is, kalan))):
                np.save(yol(a)[:-5] + ".npy", np.stack([k["X"] for k in r["kayit"]]).astype(np.float16) if r["kayit"]
                        else np.zeros((0, 2, 64, 64), np.float16))
                with open(yol(a), "w", encoding="utf-8") as f:
                    json.dump([{k: v for k, v in x.items() if k != "X"} for x in r["kayit"]], f, default=float)
                print(f"{j + 1}/{len(kalan)} {a[0]} {a[2]} {a[3] or 'ileri'}: {len(r['kayit'])}", flush=True)
    on, _ = bolustur(dosyalar())
    on_ad = {e["ad"] for e in on}
    X, meta = [], {k: [] for k in ("dosya", "dunya", "rol", "kaynak", "t_s", "dm", "w_s", "snr", "grup")}
    for a in tum:
        with open(yol(a), encoding="utf-8") as f:
            ks = json.load(f)
        X.append(np.load(yol(a)[:-5] + ".npy"))
        for k in ks:
            for c, v in (("dosya", a[2]), ("dunya", -1 if a[3] is None else (-2 if a[3] == "R" else int(a[3]))),
                         ("rol", "ileri" if a[3] is None else ROL[a[3]]), ("kaynak", k["kaynak"]), ("t_s", k["t_s"]),
                         ("dm", k["dm"]), ("w_s", k["w_s"]), ("snr", k["snr"]), ("grup", "on" if a[2] in on_ad else "sinama")):
                meta[c].append(v)
    hedef = os.path.join(CIKTI, "resimler_lovell.npz")
    np.savez_compressed(hedef, X=np.concatenate(X), sinif=(np.array(meta["kaynak"]) == "ekleme").astype(np.int64),
                        **{k: np.array(v) for k, v in meta.items()})
    return hedef


if __name__ == "__main__":
    print(topla(int(sys.argv[1]) if len(sys.argv) > 1 else 3))
