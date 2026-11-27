"""47a çok dönemli değişim (ön kayıt docs/superpowers/specs/2026-11-24-zaman-degisim-onkayit.md): nesne başına dönem
serisinde "varlık değişti mi?" — DerSimonian–Laird saçılma, en güçlü basamak istatistiği, dönem permütasyonu p'si; reddedilen
serilerde biçim yarışı (basamak / tümsek / sürüklenme / sabit, BIC) ve "bilinmiyor". Alana bağımsız; seriyi modül verir.
Bağlı: numpy, scipy.stats.
"""
from __future__ import annotations

import numpy as np
from scipy.stats import chi2

P0 = 0.01      # doluluk varlık eşiği
EN_AZ = 3      # basamağın iki yanında en az dönem


def dl_tau2(y, se) -> float:
    """DerSimonian–Laird dönemler arası saçılma kestirimi."""
    y, w = np.asarray(y, float), 1.0 / np.maximum(np.asarray(se, float), 1e-12) ** 2
    m = (w * y).sum() / w.sum()
    Q = (w * (y - m) ** 2).sum()
    C = w.sum() - (w ** 2).sum() / w.sum()
    return float(max(0.0, (Q - (len(y) - 1)) / C)) if C > 0 else 0.0


def _basamak_coklu(Y, SE, tau2):
    """Y, SE: (P, E). Döner: S (P,), c (P,) — c = değişimden önceki dönem sayısı."""
    W = 1.0 / (SE ** 2 + tau2)
    E = Y.shape[1]
    cw, cwy = np.cumsum(W, 1), np.cumsum(W * Y, 1)
    tw, twy = cw[:, -1:], cwy[:, -1:]
    k = np.arange(EN_AZ, E - EN_AZ + 1)           # sol taraf k dönem
    w1, wy1 = cw[:, k - 1], cwy[:, k - 1]
    w2, wy2 = tw - w1, twy - wy1
    z2 = (wy1 / w1 - wy2 / w2) ** 2 / (1 / w1 + 1 / w2)
    j = z2.argmax(1)
    return z2[np.arange(len(Y)), j], k[j]


def tau2_grup(ys, ses) -> float:
    """48: grup içi DL saçılması — her grup kendi ağırlıklı ortalamasına göre; sd = Σ(n_g) − G. Tek grupta dl_tau2."""
    Q = C = 0.0
    n = 0
    for y, se in zip(ys, ses):
        y, w = np.asarray(y, float), 1.0 / np.maximum(np.asarray(se, float), 1e-12) ** 2
        m = (w * y).sum() / w.sum()
        Q += (w * (y - m) ** 2).sum()
        C += w.sum() - (w ** 2).sum() / w.sum()
        n += len(y) - 1
    return float(max(0.0, (Q - n) / C)) if C > 0 else 0.0


def _basamak_coklu_ic(Y, SE):
    """48: her bölme c için τ²_c iki yanın içinden. Y, SE: (P, E). Döner: S (P,), c (P,), τ²_c (P,)."""
    Y, SE = np.asarray(Y, float), np.asarray(SE, float)
    P, E = Y.shape
    w = 1.0 / np.maximum(SE, 1e-12) ** 2
    cw, cwy, cwy2, cw2 = (np.cumsum(a, 1) for a in (w, w * Y, w * Y ** 2, w ** 2))
    en_S, en_c, en_t = np.full(P, -np.inf), np.zeros(P, int), np.zeros(P)
    for c in range(EN_AZ, E - EN_AZ + 1):
        a = [cw[:, c - 1], cwy[:, c - 1], cwy2[:, c - 1], cw2[:, c - 1]]
        b = [cw[:, -1] - a[0], cwy[:, -1] - a[1], cwy2[:, -1] - a[2], cw2[:, -1] - a[3]]
        Q = (a[2] - a[1] ** 2 / a[0]) + (b[2] - b[1] ** 2 / b[0])
        C = (a[0] - a[3] / a[0]) + (b[0] - b[3] / b[0])
        t2 = np.maximum(0.0, (Q - (E - 2)) / C)
        W = 1.0 / (SE ** 2 + t2[:, None])
        w1, w2 = W[:, :c].sum(1), W[:, c:].sum(1)
        m1, m2 = (W * Y)[:, :c].sum(1) / w1, (W * Y)[:, c:].sum(1) / w2
        z2 = (m1 - m2) ** 2 / (1 / w1 + 1 / w2)
        iyi = z2 > en_S
        en_S[iyi], en_c[iyi], en_t[iyi] = z2[iyi], c, t2[iyi]
    return en_S, en_c, en_t


def basamak(y, se, tau2: float) -> tuple[float, int]:
    S, c = _basamak_coklu(np.asarray(y, float)[None], np.asarray(se, float)[None], tau2)
    return float(S[0]), int(c[0])


def perm_sayisi(m: int, q: float, secenek=(999, 9999, 99999)) -> int:
    """48b: en küçük ulaşılabilir p, BH'nin tek red eşiğinin (q/m) en az 10 kat altında olsun: 1/(B+1) ≤ q/(10 m).
    Sağlayan en küçük B; hiçbiri sağlamazsa en büyüğü."""
    for B in secenek:
        if 1 / (B + 1) <= q / (10 * m):
            return B
    return secenek[-1]


def sina(y, se, rng, n_perm: int = 999, tau: str = "dl") -> dict:
    """Dönem sırası permütasyonuyla p (y ve se birlikte taşınır). tau="dl": τ² tüm seriden, bir kez (47a);
    tau="ic": bölme başına grup içi τ²_c, her permütasyonda yeniden (48)."""
    y, se = np.asarray(y, float), np.asarray(se, float)
    idx = np.argsort(rng.random((n_perm, len(y))), 1)
    if tau == "ic":
        S, c, t2 = (v[0] for v in _basamak_coklu_ic(y[None], se[None]))
        Sp = _basamak_coklu_ic(y[idx], se[idx])[0]
        return {"S": float(S), "donem": int(c), "tau2": float(t2),
                "p": float((1 + (Sp >= S - 1e-12).sum()) / (n_perm + 1))}
    t2 = dl_tau2(y, se)
    S, c = basamak(y, se, t2)
    Sp, _ = _basamak_coklu(y[idx], se[idx], t2)
    return {"S": S, "donem": c, "tau2": t2, "p": float((1 + (Sp >= S - 1e-12).sum()) / (n_perm + 1))}


def _wls(y, w, X):
    Xw = X * np.sqrt(w)[:, None]
    b, *_ = np.linalg.lstsq(Xw, y * np.sqrt(w), rcond=None)
    f = X @ b
    return f, float((w * (y - f) ** 2).sum())


def _r1(z) -> float:
    z = z - z.mean()
    return float((z[1:] * z[:-1]).sum() / max(float((z ** 2).sum()), 1e-300))


def oz_iliski_p(y, se, tau2: float, X, rng, n: int = 999) -> float:
    """48c: sabit tasarım X için ağırlıklı kalıntının gecikme-1 öz-ilişkisi; Monte Carlo sıfırı z* = M·ε (tek yönlü, pozitif)."""
    y, se = np.asarray(y, float), np.asarray(se, float)
    sw = np.sqrt(1.0 / (se ** 2 + tau2))
    Xw = np.asarray(X, float) * sw[:, None]
    M = np.eye(len(y)) - Xw @ np.linalg.pinv(Xw)
    r = _r1(M @ (y * sw))
    Z = rng.normal(size=(n, len(y))) @ M.T
    rs = np.array([_r1(q) for q in Z])
    return float((1 + (rs >= r - 1e-12).sum()) / (n + 1))


def bicim(y, se, tau2: float, doluluk: bool, oz_rng=None, oz_alfa: float = 0.05) -> dict:
    """Biçim yarışı (BIC = ağırlıklı SSE + k ln E). Döner: sinif, model, uydurma, kalıntı, korunum, ayrıntı.
    48c: oz_rng verilirse seçilen modelin kalıntısında öz-ilişki sınanır; p_oz < oz_alfa ise sinif "bilinmiyor" (model
    ve uydurma korunur). oz_rng=None 47a/48 davranışı."""
    y, se = np.asarray(y, float), np.asarray(se, float)
    E = len(y)
    w = 1.0 / (se ** 2 + tau2)
    t = np.arange(E)
    adaylar = []
    f, s = _wls(y, w, np.ones((E, 1)))
    adaylar.append((s + 1 * np.log(E), "sabit", f, 1, {}))
    f, s = _wls(y, w, np.c_[np.ones(E), t])
    adaylar.append((s + 2 * np.log(E), "suruklenme", f, 2, {}))
    en = None
    for c in range(EN_AZ, E - EN_AZ + 1):
        f, s = _wls(y, w, np.c_[t < c, t >= c].astype(float))
        if en is None or s < en[0]:
            en = (s, f, c)
    adaylar.append((en[0] + 3 * np.log(E), "basamak", en[1], 3, {"donem": en[2]}))
    en = None
    for a in range(1, E - 2):
        for b in range(a + 2, E):
            ic = (t >= a) & (t < b)
            f, s = _wls(y, w, np.c_[~ic, ic].astype(float))
            if en is None or s < en[0]:
                en = (s, f, (a, b))
    adaylar.append((en[0] + 4 * np.log(E), "tumsek", en[1], 4, {"aralik": en[2]}))
    adaylar.sort(key=lambda a: a[0])
    bic, model, f, k, ek = adaylar[0]
    kal = y - f
    sse = float((w * kal ** 2).sum())
    uyum_p = float(chi2.sf(sse, max(E - k, 1)))
    if uyum_p < 0.01 or adaylar[1][0] - bic < 2 or model == "sabit":
        sinif = "bilinmiyor"
    elif model == "suruklenme":
        sinif = "suruklenme"
    elif model == "tumsek":
        sinif = "gecici"
    else:
        c = ek["donem"]
        sinif = "seviye"
        if doluluk:
            m1, m2 = f[0], f[-1]
            v1, v2 = 1 / w[:c].sum(), 1 / w[c:].sum()
            var1, var2 = m1 >= max(P0, 2 * np.sqrt(v1)), m2 >= max(P0, 2 * np.sqrt(v2))
            if var1 and not var2:
                sinif = "kaybolan"
            elif var2 and not var1:
                sinif = "beliren"
    if oz_rng is not None:
        if model == "sabit":
            X = np.ones((E, 1))
        elif model == "suruklenme":
            X = np.c_[np.ones(E), t]
        elif model == "basamak":
            X = np.c_[t < ek["donem"], t >= ek["donem"]].astype(float)
        else:
            ic = (t >= ek["aralik"][0]) & (t < ek["aralik"][1])
            X = np.c_[~ic, ic].astype(float)
        ek = {**ek, "oz_p": oz_iliski_p(y, se, tau2, X, oz_rng)}
        if sinif != "bilinmiyor" and ek["oz_p"] < oz_alfa:
            sinif = "bilinmiyor"
    return {"sinif": sinif, "model": model, "uydurma": f, "kalinti": kal, "uyum_p": uyum_p,
            "bic_farki": float(adaylar[1][0] - bic), "korunum": float(np.abs(y - (f + kal)).max()), **ek}


def bh(p, q: float) -> np.ndarray:
    p = np.asarray(p, float)
    n = len(p)
    o = np.argsort(p)
    gec = p[o] <= q * np.arange(1, n + 1) / n
    r = np.zeros(n, bool)
    if gec.any():
        r[o[: np.nonzero(gec)[0].max() + 1]] = True
    return r
