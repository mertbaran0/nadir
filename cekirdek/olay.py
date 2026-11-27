"""49 tek/iki dönemlik olay (ön kayıt docs/superpowers/specs/2026-11-24-olay-49-onkayit.md): dönem başına sayım (k_e, n_e)
serisinde bir ya da iki komşu dönemin fazlası. Referans beta-binom blok dışındaki dönemlerden kestirilir (olay kendi
referansını şişirmesin); genel p parametrik önyüklemeyle. Alana bağımsız. Bağlı: numpy, scipy.stats, cekirdek.zaman_degisim.bh.
"""
from __future__ import annotations

import numpy as np
from scipy.special import gammaln, logsumexp
from scipy.stats import binom  # noqa: F401  (testlerde karşılaştırma)

from cekirdek.zaman_degisim import bh

Q = 0.10


def bb_moment(k, n) -> tuple[float, float]:
    """Beta-binom momentleri: p̂ (taban 0.5/Σn) ve ρ̂ ≥ 0."""
    k, n = np.asarray(k, float), np.asarray(n, float)
    E = len(k)
    p = max(k.sum() / n.sum(), 0.5 / n.sum())
    if E < 2:
        return p, 0.0
    R = ((k - n * p) ** 2 / (n * p * (1 - p))).sum() / (E - 1)
    n0 = (n.sum() - (n ** 2).sum() / n.sum()) / (E - 1)
    rho = max(0.0, (R - 1) / (n0 - 1)) if n0 > 1 else 0.0
    return float(p), float(min(rho, 0.999))


def _log_pmf(j, n, p, rho):
    if rho <= 0:
        return gammaln(n + 1) - gammaln(j + 1) - gammaln(n - j + 1) + j * np.log(p) + (n - j) * np.log1p(-p)
    a, b = p * (1 - rho) / rho, (1 - p) * (1 - rho) / rho
    return (gammaln(n + 1) - gammaln(j + 1) - gammaln(n - j + 1) + gammaln(j + a) + gammaln(n - j + b)
            - gammaln(n + a + b) - gammaln(a) - gammaln(b) + gammaln(a + b))


def bb_sf(k: int, n: int, p: float, rho: float) -> float:
    """P(K ≥ k), kuyruk log-toplamıyla (scipy betabinom.sf 1 − cdf iptalinde ≈ 8.5e-12 tabanına takılıyordu; 49 hata
    düzeltmesi). Ortalamanın altında 1 − Σ_{j<k} kullanılır (kuyruk küçük değil)."""
    if k <= 0:
        return 1.0
    if k > n:
        return 0.0
    if k <= n * p:
        return float(max(0.0, 1.0 - np.exp(logsumexp(_log_pmf(np.arange(0, k), n, p, rho)))))
    toplam, j0 = -np.inf, k
    while j0 <= n:
        j = np.arange(j0, min(n, j0 + 255) + 1)
        lp = _log_pmf(j, n, p, rho)
        toplam = np.logaddexp(toplam, logsumexp(lp))
        if lp[-1] < toplam - 40:
            break
        j0 = j[-1] + 1
    return float(min(1.0, np.exp(toplam)))


def bb_uret(n, p: float, rho: float, rng) -> np.ndarray:
    n = np.asarray(n, int)
    if rho <= 0:
        return rng.binomial(n, p)
    a, b = p * (1 - rho) / rho, (1 - p) * (1 - rho) / rho
    return rng.binomial(n, rng.beta(a, b, len(n)))


def bloklar(E: int) -> list[tuple[int, int]]:
    """(başlangıç, uzunluk): L = 1 ve L = 2 komşu bloklar."""
    return [(e, 1) for e in range(E)] + [(e, 2) for e in range(E - 1)]


def kirp(k, n, esik: float | None = None, n_tur: int = 5) -> np.ndarray:
    """Yinelemeli kırpma: L = 1 leave-one-out p'si esik'ten (varsayılan 0.01/E) küçük dönemler sıfır kestiriminden çıkar."""
    k, n = np.asarray(k, int), np.asarray(n, int)
    E = len(k)
    esik = 0.01 / E if esik is None else esik
    oran = k / n
    T = oran > np.median(oran)          # sağlam başlangıç: maskelemeyi önlemek için üst yarı önce dışarıda
    for _ in range(n_tur):
        yeni = np.zeros(E, bool)
        for e in range(E):
            dis = ~T
            dis[e] = False
            if dis.sum() < 3:
                continue
            p, rho = bb_moment(k[dis], n[dis])
            yeni[e] = bb_sf(int(k[e]), int(n[e]), p, rho) < esik
        if (yeni == T).all():
            break
        T = yeni
    return T


def _blok_p(k, n, T):
    E = len(k)
    out = {}
    for s, L in bloklar(E):
        dis = ~T
        dis[s:s + L] = False
        if dis.sum() < 3:
            dis = np.ones(E, bool)
            dis[s:s + L] = False
        p, rho = bb_moment(k[dis], n[dis])
        out[(s, L)] = bb_sf(int(k[s:s + L].sum()), int(n[s:s + L].sum()), p, rho)
    return out


def olay_O(k, n) -> dict:
    """O = max_B −log10 p_B (referans: blok ve kırpılan dönemler dışı); L = 1 p'leri, argmax blok, korunum."""
    k, n = np.asarray(k, int), np.asarray(n, int)
    T = kirp(k, n)
    pb = _blok_p(k, n, T)
    blok = max(pb, key=lambda b: -np.log10(max(pb[b], 1e-300)))
    O = float(-np.log10(max(pb[blok], 1e-300)))
    E = len(k)
    bek = np.empty(E)
    for e in range(E):
        dis = ~T
        dis[e] = False
        if dis.sum() < 3:
            dis = np.arange(E) != e
        bek[e] = n[e] * bb_moment(k[dis], n[dis])[0]
    fazla = k - bek
    return {"O": O, "blok": blok, "p_tek": np.array([pb[(e, 1)] for e in range(E)]), "kirpilan": T,
            "beklenen": bek, "fazla": fazla, "korunum": float(np.abs(k - (bek + fazla)).max())}


def sina_olay(k, n, rng, n_boot: int = 999, ref_esik: float | None = 1e-6) -> dict:
    """Genel p: k* ~ BetaBinom(p̂₀, ρ̂₀); her önyükleme serisine aynı O yordamı (0.01/E kırpma dahil).
    Önyükleme referansı (49b): ref_esik (1e-6) eşikli kırpmadan kalan dönemler. 0.01/E kırpması sıfırda en uç dönemleri
    çıkarıp ρ̂'yi aşağı çekiyordu (49 E1). ref_esik=None 49 davranışını verir (O'nun kırptığı dönemler dışarıda).
    Olay dönemleri: L = 1 p'lerinde BH (q = 0.10), yalnız genel p ≤ 0.05 ise."""
    k, n = np.asarray(k, int), np.asarray(n, int)
    o = olay_O(k, n)
    T = o["kirpilan"] if ref_esik is None else kirp(k, n, esik=ref_esik)
    p0, r0 = bb_moment(k[~T], n[~T]) if (~T).sum() >= 3 else bb_moment(k, n)
    Ob = np.array([olay_O(bb_uret(n, p0, r0, rng), n)["O"] for _ in range(n_boot)])
    p = float((1 + (Ob >= o["O"] - 1e-12).sum()) / (n_boot + 1))
    isaret = bh(o["p_tek"], Q) if p <= 0.05 else np.zeros(len(k), bool)
    return {**o, "p": p, "isaret": isaret, "p0": p0, "rho0": r0}
