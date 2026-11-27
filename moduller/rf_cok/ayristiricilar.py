"""Çok hüzmeli ayrıştırıcılar: x_k = g_k·r + G_k(θ)·s + n_k modeliyle en küçük kareler.
- Aday izlerinde [g, G(θ)] ile r ve s birlikte çözülür; ayrıştırılamayan (kör nokta) izde HİÇBİR ŞEY çıkarılmaz, rapor edilir.
- İz dışında ortak bileşen r = gᵀx/gᵀg yalnız ANLAMLI olduğu yerde (|r| > ORTAK_SIGMA·σ_r) parazit sayılır; böylece aday
  olarak bulunamayan zayıf bir gök sinyali sessizce "parazit" diye çıkarılmaz.
Bağlı: moduller.rf_cok.{kazanc, gok_aday, ayrisabilirlik}.
"""
from __future__ import annotations

import numpy as np

from cekirdek.modul_arayuzu import Component, Decomposer, Provenance
from moduller.rf_cok.ayrisabilirlik import ayrisabilirlik, oneri_konum
from moduller.rf_cok.gok_aday import gok_adaylari
from moduller.rf_cok.kazanc import parazit_kazanci

ORTAK_SIGMA = 3.0  # iz dışında ortak bileşenin parazit sayılma eşiği (keyfi, kalibre edilecek)


def _oneri(geo, g, theta):
    lo = geo.konumlar.min(axis=0) - 3 * geo.sigma_b
    hi = geo.konumlar.max(axis=0) + 3 * geo.sigma_b
    adaylar = np.array([[a, b] for a in np.linspace(lo[0], hi[0], 25) for b in np.linspace(lo[1], hi[1], 25)])
    konum, aci = oneri_konum(g, geo.G(theta), np.asarray(theta, float), geo.sigma_b, adaylar)
    return konum, aci


def ortak_ekk(x: np.ndarray, geo, adaylar, g: np.ndarray | None = None):
    """Dönüş: R (kanal, örnek) parazit; S[i] (kanal, örnek) aday i'nin gök bileşeni; raporlar (aday başına)."""
    x = np.asarray(x, dtype=np.float64)
    n_h, n_c, n_s = x.shape
    g = parazit_kazanci(x) if g is None else np.asarray(g, float)
    X = x.reshape(n_h, -1)
    r = (g @ X) / float(g @ g)
    r_iz_disi = r.reshape(n_c, n_s).copy()
    med = np.median(r)
    sig = 1.4826 * float(np.median(np.abs(r - med)))
    anlamli = (np.abs(r - med) > ORTAK_SIGMA * sig).reshape(n_c, n_s) if sig > 0 else np.zeros((n_c, n_s), bool)
    R = np.where(anlamli, r_iz_disi, 0.0)
    S, raporlar = [], []
    kullanildi = np.zeros((n_c, n_s), bool)
    for a in adaylar:
        iz = a.iz & ~kullanildi
        kullanildi |= a.iz
        G = geo.G(a.theta)
        rap = ayrisabilirlik(g, G)
        rap.update({"theta": [float(v) for v in a.theta], "dm": a.dm, "t0": a.t0, "w": a.w, "oneri_konum": None})
        Si = np.zeros((n_c, n_s))
        if rap["ayrisabilir"]:
            A = np.column_stack([g, G])
            coef = np.linalg.pinv(A) @ x[:, iz]          # (2, iz örnek sayısı)
            R[iz] = coef[0]
            Si[iz] = coef[1]
        else:
            R[iz] = 0.0                                   # kör nokta: parazit ile gök ayrılamaz → dokunma, raporla
            konum, aci = _oneri(geo, g, a.theta)
            rap["oneri_konum"], rap["oneri_aci_derece"] = [float(v) for v in konum], aci
        S.append(Si)
        raporlar.append(rap)
    return R, S, raporlar


class OrtakParazit(Decomposer):
    name = "ortak_parazit"
    scope = "global"

    def __init__(self, geo):
        self.geo = geo

    def _coz(self, x):
        x = np.asarray(x, dtype=np.float64)
        adaylar = gok_adaylari(x, self.geo)
        g = parazit_kazanci(x)
        R, S, rap = ortak_ekk(x, self.geo, adaylar, g=g)
        return g, R, rap

    def applicable(self, residual):
        _, R, _ = self._coz(residual)
        return bool(np.any(R)), "anlamlı ortak bileşen" if np.any(R) else "ortak bileşen yok"

    def extract(self, residual, params):
        g, R, rap = self._coz(residual)
        return Component(params={"kazanclar": g.tolist(), "adaylar": rap},
                         provenance=Provenance(self.name, 0, 0, None), data=g[:, None, None] * R[None])


class GokDarbe(Decomposer):
    name = "gok_darbe"
    scope = "global"

    def __init__(self, geo):
        self.geo = geo

    def _coz(self, x):
        x = np.asarray(x, dtype=np.float64)
        adaylar = gok_adaylari(x, self.geo)
        _, S, rap = ortak_ekk(x, self.geo, adaylar)
        return adaylar, S, rap

    def applicable(self, residual):
        _, _, rap = self._coz(residual)
        ok = any(r["ayrisabilir"] for r in rap)
        return ok, f"{len(rap)} aday, ayrıştırılabilir: {sum(r['ayrisabilir'] for r in rap)}"

    def extract(self, residual, params):
        adaylar, S, rap = self._coz(residual)
        veri = np.zeros_like(np.asarray(residual, dtype=np.float64))
        for a, Si, r in zip(adaylar, S, rap):
            if r["ayrisabilir"]:
                veri += self.geo.G(a.theta)[:, None, None] * Si[None]
        ilk = rap[0] if rap else {}
        return Component(params={"dm": ilk.get("dm"), "adaylar": rap}, provenance=Provenance(self.name, 0, 0, None),
                         data=veri)
