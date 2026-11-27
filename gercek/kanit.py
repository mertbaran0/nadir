"""Dava dosyası kanıtları (14. dal, ön kayıt: docs/superpowers/specs/2026-11-10-dava-dosyasi-design.md). Bir adayın ham
(normalleştirilmiş, temizlenmemiş) kesitinden birbirine olabildiğince bağımsız kanıtlar: K1 kesilmemiş kayıt (ham S/N, SVD
bileşenindeki pay), K2 parmak izi (alt bant varışlarından dağılım üssü α; ν⁻² ile karşılaştırma), K3 eşkal (tayf merkezi
ve genişliği), K4 ses teşhisi (hizalı alt bant × zaman resmi), K5 mazeret (DM 0, negatif DM, tek kanal payı). Kanıtların
gücü burada değil, gercek/dava.py'de kontrol gruplarında ölçülür. Bağlı: moduller.rf.zemin, sentetik.fizik.
"""
from __future__ import annotations

import numpy as np

from moduller.rf.zemin import ayir
from sentetik.fizik import dm_gecikme_s

KUTULAR = (1, 2, 3, 4, 6, 9, 14, 20, 30, 45, 68, 100, 150, 225, 340)
ALTBANT = 8
ALTBANT_EN_AZ_SNR = 4.0
ALFA_IZGARA = np.round(np.arange(-4.0, 0.0001, 0.01), 2)
SES_BIN = 64
TS_SATIR = ("snr_ham", "bilesen_orani", "alfa_sapma", "dchi2", "f_merkez", "bant_fwhm", "dm0_orani",
            "negatif_dm_snr", "en_parlak_kanal_payi")


def _kaymalar(geo, dm: float) -> np.ndarray:
    return np.rint(dm_gecikme_s(dm, geo.f, geo.f[0]) / geo.tsamp_s).astype(int)


def kaydir_topla(x: np.ndarray, m: np.ndarray, geo, dm: float, kanallar=None):
    """Σ_c x[c, t + kay_c] (negatif DM de olur). Döner: (seri, (a, b)); [a, b) tüm seçili kanalların katkı verdiği bölge."""
    n = x.shape[1]
    kay = _kaymalar(geo, dm)
    sec = np.flatnonzero(m) if kanallar is None else np.asarray(kanallar)
    out = np.zeros(n)
    for c in sec:
        s = int(kay[c])
        if s >= 0:
            if s < n:
                out[: n - s] += x[c, s:]
        elif -s < n:
            out[-s:] += x[c, : n + s]
    k = kay[sec] if sec.size else np.zeros(1, int)
    return out, (max(0, -int(k.min())), n - max(0, int(k.max())))


def _taban(seri: np.ndarray, merkez: int, w: int) -> tuple[float, float]:
    disari = np.ones(seri.size, bool)
    disari[max(merkez - 6 * w - 50, 0): merkez + 6 * w + 50] = False
    if disari.sum() < 20:
        disari[:] = True
    v = seri[disari]
    med = float(np.median(v))
    return med, max(1.4826 * float(np.median(np.abs(v - med))), 1e-12)


def _kutu_en(seri: np.ndarray, merkez: int, w: int, ara: int, gen_kat: int = 4) -> tuple[float, float, int]:
    """merkez ± ara içinde, genişliği ≤ gen_kat·w kutularda en büyük S/N; (S/N, konum, genişlik)."""
    med, sig = _taban(seri, merkez, w)
    S = np.concatenate([[0.0], np.cumsum(seri - med)])
    en, yer, ww_en = -np.inf, float(merkez), w
    for ww in (k for k in KUTULAR if k <= gen_kat * max(w, 1)):
        a, b = max(merkez - ara - ww // 2, 0), min(merkez + ara - ww // 2, seri.size - ww)
        if b <= a:
            continue
        v = (S[a + ww:b + ww] - S[a:b]) / (sig * np.sqrt(ww))
        j = int(np.argmax(v))
        if v[j] > en:
            en, yer, ww_en = float(v[j]), a + j + ww / 2, ww
    return en, yer, ww_en


def snr_dm(x, m, geo, dm: float, i0: int, w: int, ara: int | None = None) -> float:
    seri, (a, b) = kaydir_topla(x, m, geo, dm)
    if b - a < 4 * w + 40 or not (a <= i0 < b):
        return float("nan")
    return _kutu_en(seri[a:b], i0 - a, w, max(2 * w, 10) if ara is None else ara)[0]


def _altbantlar(m: np.ndarray):
    return [g for g in np.array_split(np.flatnonzero(m), ALTBANT) if g.size]


def parmak_izi(x, m, geo, dm: float, i0: int, w: int) -> dict:
    """K2: her alt bantta (kanallar adayın DM'iyle hizalı) varış sapması; mutlak varış t_b = D(ν_b) + δ_b ile
    t = t0 + k(ν^α − ν_ref^α) ağırlıklı EKK, α ızgarada; σ_α Δχ² = 1 aralığından."""
    f = np.asarray(geo.f)
    kay = dm_gecikme_s(dm, f, f[0]) / geo.tsamp_s
    supurme = float(kay[m].max())
    ara = int(0.2 * supurme) + 4 * w
    nu, t, s = [], [], []
    for g in _altbantlar(m):
        seri, (a, b) = kaydir_topla(x, m, geo, dm, kanallar=g)
        if not (a <= i0 < b):
            continue
        snr, yer, ww = _kutu_en(seri[a:b], i0 - a, w, ara)
        if snr >= ALTBANT_EN_AZ_SNR:
            nu.append(float(f[g].mean()))
            t.append(float(np.mean(kay[g])) + (yer + a - i0))
            s.append(max(ww / snr, 0.5))
    out = {"alfa": float("nan"), "alfa_sigma": float("nan"), "alfa_sapma": float("nan"), "dchi2": float("nan"),
           "n_altbant": len(nu)}
    if len(nu) < 3:
        return out
    nu, t, wt = np.array(nu), np.array(t), 1.0 / np.array(s) ** 2
    chi = []
    for al in ALFA_IZGARA:
        g = nu ** al - f[0] ** al
        g = g / (np.abs(g).max() or 1.0)
        A = np.vstack([np.ones_like(g), g]).T
        W = np.sqrt(wt)[:, None]
        coef, *_ = np.linalg.lstsq(A * W, t * W[:, 0], rcond=None)
        chi.append(float(np.sum(wt * (t - A @ coef) ** 2)))
    chi = np.array(chi)
    j = int(np.argmin(chi))
    ic = ALFA_IZGARA[chi <= chi[j] + 1.0]
    sig = max((ic.max() - ic.min()) / 2, 0.01)
    al = float(ALFA_IZGARA[j])
    out.update(alfa=al, alfa_sigma=float(sig), alfa_sapma=abs(al + 2) / sig,
               dchi2=float(chi[int(np.argmin(np.abs(ALFA_IZGARA + 2)))] - chi[j]))
    return out


def _kanal_enerji(x, m, geo, dm, i0, w) -> np.ndarray:
    kay = _kaymalar(geo, dm)
    e = np.zeros(x.shape[0])
    for c in np.flatnonzero(m):
        a = i0 + int(kay[c]) - w // 2
        if 0 <= a and a + w <= x.shape[1]:
            e[c] = x[c, a:a + w].sum()
    return e


def eskal(e: np.ndarray, m: np.ndarray, geo) -> dict:
    """K3: kanal enerjilerine Gauss tayf zarfı (merkez, FWHM) ızgarada; genlik EKK."""
    f = np.asarray(geo.f)[m]
    y = e[m]
    en, iyi = np.inf, (float("nan"), float("nan"))
    for fw in np.exp(np.linspace(np.log(30), np.log(3000), 80)):
        for fc in np.arange(1100.0, 1800.1, 5.0):
            g = np.exp(-0.5 * ((f - fc) / (fw / 2.3548)) ** 2)
            gg = float(g @ g)
            if gg <= 0:
                continue
            A = max(float(g @ y) / gg, 0.0)
            r = float(np.sum((y - A * g) ** 2))
            if r < en:
                en, iyi = r, (float(fc), float(fw))
    return {"f_merkez": iyi[0], "bant_fwhm": iyi[1]}


def ses_vektoru(x, m, geo, dm, i0, w) -> np.ndarray:
    """K4: ALTBANT × SES_BIN resim (adaya hizalı, bin = max(w//2, 1) örnek), alt bant başına taban σ ile, sonra tümü
    z-normalleştirilmiş düz vektör."""
    bw = max(w // 2, 1)
    satir = []
    for g in _altbantlar(m):
        seri, _ = kaydir_topla(x, m, geo, dm, kanallar=g)
        med, sig = _taban(seri, i0, w)
        bas = i0 - (SES_BIN // 2) * bw
        v = np.zeros(SES_BIN)
        for k in range(SES_BIN):
            a = bas + k * bw
            if 0 <= a and a + bw <= seri.size:
                v[k] = (seri[a:a + bw].sum() - med * bw) / (sig * np.sqrt(bw))
        satir.append(v)
    while len(satir) < ALTBANT:
        satir.append(np.zeros(SES_BIN))
    v = np.concatenate(satir)
    s = v.std()
    return (v - v.mean()) / s if s > 0 else v - v.mean()


def kanitlar(z_ham: np.ndarray, m: np.ndarray, geo, dm: float, i0: int, w: int) -> dict:
    """z_ham: normalleştirilmiş, temizlenmemiş kesit (maskeli kanallar 0); i0: adayın en üst kanaldaki indeksi; w: örnek."""
    x = np.where(m[:, None], np.asarray(z_ham, dtype=np.float64), 0.0)
    temiz, bilesen = ayir("svd_prizma", x, geo)
    k = {"snr_ham": snr_dm(x, m, geo, dm, i0, w), "snr_temiz": snr_dm(temiz, m, geo, dm, i0, w)}
    k["snr_bilesen"] = snr_dm(bilesen, m, geo, dm, i0, w)
    k["bilesen_orani"] = k["snr_bilesen"] / max(k["snr_temiz"], 1.0)
    k.update(parmak_izi(temiz, m, geo, dm, i0, w))
    e = _kanal_enerji(temiz, m, geo, dm, i0, w)
    k.update(eskal(e, m, geo))
    ep = np.clip(e[m], 0, None)
    k["en_parlak_kanal_payi"] = float(ep.max() / ep.sum()) if ep.sum() > 0 else 1.0
    k["dm0_orani"] = snr_dm(x, m, geo, 0.0, i0, w) / max(k["snr_ham"], 1.0)
    k["negatif_dm_snr"] = snr_dm(x, m, geo, -dm, i0, w)
    k["ses"] = ses_vektoru(temiz, m, geo, dm, i0, w)
    return k
