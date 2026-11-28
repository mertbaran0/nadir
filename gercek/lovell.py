"""28. dal: donmuş hattın (hat-v2) yeni bir teleskopta sınanması — Lovell, FRB 121102 (Rajwade ve ark. 2020; ön kayıt
docs/superpowers/specs/2026-11-12-lovell-dogrulama-design.md). Güvenilmeyen arşivi açmadan listeler, yalnız düz .fil
dosyalarını sabit adlarla çıkarır; başlıktan uyarlama kurallarını (seyreltme, kanal indirme) uygular ve dosyaları Arecibo'daki
ön uçla (normalleştirme, SVD prizma, tek darbe araması; isteğe bağlı sıfır dünya) tarar. Öğrenen modeller kullanılmaz.
Bağlı: gercek.tarama, gercek.dunya, moduller.rf (okuyucu, zemin, arama, modul).
"""
from __future__ import annotations

import json
import os
import re
import tarfile

import numpy as np

HEDEF_TSAMP = 8.192e-05 * 8      # Arecibo hattının seyreltilmiş örneklemi (0.655 ms)
EN_COK_KANAL = 64


# ---------------------------------------------------------------- arşiv (güvenilmeyen veri)


def arsiv_listele(tar_yol: str) -> list[dict]:
    """Arşivi AÇMADAN üyelerini listeler (tarfile başlıkları akış hâlinde okunur; hiçbir şey diske yazılmaz)."""
    out = []
    with tarfile.open(tar_yol, "r:*") as t:
        for m in t:
            tur = "dosya" if m.isfile() else "klasor" if m.isdir() else "baglanti" if (m.issym() or m.islnk()) else "diger"
            out.append({"ad": m.name, "boyut": int(m.size), "tur": tur})
    return out


def guvenli_ac(tar_yol: str, hedef: str) -> list[dict]:
    """Yalnız düz (regular) .fil üyelerini, arşivdeki ada güvenmeden lovell_NNN.fil adıyla çıkarır; eşlemeyi yazar."""
    os.makedirs(hedef, exist_ok=True)
    es = []
    with tarfile.open(tar_yol, "r:*") as t:
        for m in t:
            if not (m.isfile() and m.name.lower().endswith(".fil")):
                continue
            yol = os.path.join(hedef, f"lovell_{len(es):03d}.fil")
            kaynak = t.extractfile(m)
            with open(yol, "xb") as f:
                while True:
                    p = kaynak.read(1 << 22)
                    if not p:
                        break
                    f.write(p)
            es.append({"sira": len(es), "ozgun_ad": m.name, "yol": os.path.basename(yol), "boyut": int(m.size)})
    with open(os.path.join(hedef, "eslesme.json"), "w", encoding="utf-8") as f:
        json.dump(es, f, ensure_ascii=False, indent=1)
    return es


def liste_oku(yol: str) -> list[dict]:
    """Darbe listesi: her satırda dosya adı ve dosya içindeki zaman (s). Boş ve # ile başlayan satırlar atlanır."""
    out = []
    with open(yol, encoding="utf-8", errors="replace") as f:
        for s in f:
            s = s.strip()
            if not s or s.startswith("#"):
                continue
            p = [x for x in re.split(r"[\s,;]+", s) if x]
            if len(p) < 2:
                continue
            try:
                out.append({"dosya": os.path.basename(p[0]), "t_s": float(p[-1])})
            except ValueError:
                continue
    return out


# ---------------------------------------------------------------- uyarlama (ön kayıttaki kurallar)


def uyarlama(nchans: int, tsamp_s: float) -> dict:
    """Kural 1: seyreltme = HEDEF_TSAMP'a en yakın tamsayı kat (≥ 1). Kural 5: kanal sayısı 64'ten büyükse 64'e eşit ya da
    küçük en büyük bölene indirilir (komşu ortalama)."""
    k = max(1, int(round(HEDEF_TSAMP / tsamp_s)))
    cikis = nchans if nchans <= EN_COK_KANAL else max(d for d in range(1, EN_COK_KANAL + 1) if nchans % d == 0)
    return {"seyreltme": k, "kanal_cikis": cikis, "kanal_kat": nchans // cikis}


def dagilma_kanal_kati(nchans: int, foff_mhz: float, f_alt_mhz: float, tsamp_seyrek_s: float, dm: float = 650.0,
                       kat_sinir: float = 2.0) -> int:
    """Ek 1 kuralı (28. dal): kanal içi dağılma Δt = 2·K·DM·Δf / f³, arama aralığının en kötü durumunda (DM üst sınırı, en alt
    frekans) seyreltilmiş örneklemin kat_sinir katını geçmeyecek en büyük kanal birleştirme katı (kanal sayısının böleni; ≥ 1)."""
    from sentetik.fizik import K_DM
    tavan = kat_sinir * tsamp_seyrek_s
    iyi = [k for k in range(1, nchans + 1) if nchans % k == 0
           and 2 * K_DM * dm * abs(foff_mhz) * k / f_alt_mhz ** 3 <= tavan]
    return max(iyi) if iyi else 1


def parca_indir(d, bas: int, n: int, kat: int, dilim: int = 4096) -> np.ndarray:
    """kanal_indir(d.parca(bas, n).astype(float64), kat) ile aynı sonuç (kanal, örnek), ama ham baytları zaman dilimleri
    hâlinde okuyup birleştirir: çok kanallı dosyalarda (ör. GBT 4–8 GHz, ~11 000 kanal) bellek dilim boyuyla sınırlı kalır.
    d: moduller.rf.okuyucu.FilDosyasi."""
    if kat == 1:
        return d.parca(bas, n)
    bas = max(int(bas), 0)
    son = min(bas + int(n), d.n_ornek)
    out = np.empty((d.n_kanal // kat, son - bas), np.float64)
    for a in range(bas, son, dilim):
        b = min(a + dilim, son)
        x = np.asarray(d._mm[a:b], dtype=np.float64).T              # (kanal, örnek), dosya sırası
        if d.ters:
            x = x[::-1]
        out[:, a - bas:b - bas] = x.reshape(x.shape[0] // kat, kat, -1).mean(axis=1)
    return out


def kanal_indir(x: np.ndarray, kat: int) -> np.ndarray:
    if kat == 1:
        return x
    return x.reshape(x.shape[0] // kat, kat, *x.shape[1:]).mean(axis=1)


# ---------------------------------------------------------------- tarama


def tara_dosya(yol: str, esik: float = 6.0, dunya: int | None = None, dm_aralik=(450.0, 650.0),
               yontem: str = "svd_prizma", kanal_kural: str = "64") -> dict:
    """Tüm dosyayı 8 s'lik parçalar (+ örtüşme) hâlinde Arecibo ön ucuyla tarar. Aday zamanı bandın tepesine göre (s).
    kanal_kural: "64" (ön kayıt kuralı 5: ≤ 64 kanala indir) ya da "dagilma" (Ek 1: kanal içi dağılma sınırı)."""
    from gercek.dunya import permutasyon
    from gercek.tarama import PARCA_S, dm_listesi, normallestir, ortusme_ornek, seyrelt
    from moduller.rf.arama import aday_ara
    from moduller.rf.modul import RFGeometri
    from moduller.rf.okuyucu import FilDosyasi
    from moduller.rf.zemin import ayir
    d = FilDosyasi(yol)
    u = uyarlama(d.n_kanal, d.geometri.tsamp_s)
    if kanal_kural == "dagilma":
        f0 = np.asarray(d.geometri.f_mhz, float)
        kat = dagilma_kanal_kati(d.n_kanal, float(abs(f0[1] - f0[0])) if f0.size > 1 else 1.0, float(f0.min()),
                                 d.geometri.tsamp_s * u["seyreltme"], dm=dm_aralik[1])
        u = {**u, "kanal_kat": kat, "kanal_cikis": d.n_kanal // kat}
    f = kanal_indir(np.asarray(d.geometri.f_mhz, float), u["kanal_kat"])
    geo = RFGeometri(d.geometri.tsamp_s * u["seyreltme"], f)
    kendi = int(round(PARCA_S / geo.tsamp_s))
    ovl = ortusme_ornek(geo, dm_aralik)
    n_top = d.n_ornek // u["seyreltme"]
    adaylar, aktif_say, kip = [], 0, []
    bas = 0
    while bas < n_top:
        n = min(kendi + ovl, n_top - bas)
        if n < 64:
            break
        x = d.parca(bas * u["seyreltme"], n * u["seyreltme"]).astype(np.float64)
        x = seyrelt(kanal_indir(x, u["kanal_kat"]), u["seyreltme"])
        z, m = normallestir(x)
        aktif_say = max(aktif_say, int(m.sum()))
        if dunya is not None:                       # kural 3: aktif kanallar (maskeden) 5 bloğa
            p = permutasyon(z.shape[0], np.flatnonzero(m), int(dunya), True)
            z, m = z[p], m[p]
        if yontem == "svd_prizma":
            z, b = ayir("svd_prizma", z, geo)
            kip.append(int(np.linalg.matrix_rank(b[m])) if np.any(b) else 0)
        z = np.where(m[:, None], z, 0.0)
        for a in aday_ara(z, geo, dm_listesi(geo, m, dm_aralik), esik=esik, kanal_maske=m):
            if 0 <= a.t0_ornek < kendi or (bas + kendi >= n_top and a.t0_ornek >= 0):
                adaylar.append({"t_s": round((bas + a.t0_ornek + a.w_ornek / 2) * geo.tsamp_s, 4), "dm": round(float(a.dm), 2),
                                "w_s": a.w_ornek * geo.tsamp_s, "snr": round(float(a.snr), 2)})
        bas += kendi
    return {"sure_s": d.sure_s, "adaylar": adaylar, "aktif": aktif_say, "kip": kip, **u,
            "tsamp_s": d.geometri.tsamp_s, "n_kanal": d.n_kanal, "f_ust": float(f.max()), "f_alt": float(f.min())}
