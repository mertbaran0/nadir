"""Periyodiklik ayrıştırıcısı (43. dal; tasarım docs/superpowers/specs/2026-11-20-periyodiklik-design.md): kendi numpy
FFA'mız (Staelin), dairesel kutu S/N'si, oktav oktav arama, bir-darbe-çıkar sınaması ve korunumlu ayrıştırma
x = taban + periyodik + kalan. Neden: uzun periyot ve dar darbede FFT'den duyarlı; yanlış alarm Z sıfır dünyalarıyla ölçülür.
Bağlı: numpy.
"""
from __future__ import annotations

import numpy as np

KALIBRASYON = "sentetik"   # 43c: simetrik birleştirmeyle P1 tuttu (sentetik kırmızı gürültü); gerçek veride ölçülmedi
B_TABAN = 64                       # oktav başına en küçük taban periyodu (örnek, seyreltilmiş)
GENISLIKLER = (1, 2, 4, 8, 16)     # kutu genişlikleri (profil bini)


# ---------------------------------------------------------------- temel işlemler

def taban_cikar(x: np.ndarray, pencere: int) -> np.ndarray:
    """Kayan medyan taban: pencere/16 adımlı merkezlerde (vektörleştirilmiş) hesaplanıp doğrusal aradeğerlenir."""
    x = np.asarray(x, float)
    n = x.size
    pencere = int(max(3, min(pencere, n)))
    adim = max(1, pencere // 16)
    yari = pencere // 2
    ek = np.pad(x, (yari, pencere - yari - 1), mode="reflect")
    merkez = np.arange(0, n, adim)
    deger = np.median(np.lib.stride_tricks.sliding_window_view(ek, pencere)[merkez], axis=1)
    return np.interp(np.arange(n), merkez, deger)


def normalle(r: np.ndarray) -> np.ndarray:
    """Sağlam z: (r − medyan) / (1.4826·MAD)."""
    r = np.asarray(r, float)
    med = np.median(r)
    s = 1.4826 * np.median(np.abs(r - med))
    return (r - med) / (s if s > 0 else 1.0)


def seyrelt(x: np.ndarray, f: int) -> np.ndarray:
    """Komşu f örneğin toplamı / sqrt(f) (beyaz gürültüde birim varyans korunur)."""
    if f <= 1:
        return np.asarray(x, float)
    n = (x.size // f) * f
    return x[:n].reshape(-1, f).sum(1) / np.sqrt(f)


def ffa(X: np.ndarray) -> np.ndarray:
    """Staelin FFA. X: (M, p), M ikinin kuvveti. Çıktı (M, p): deneme k, satır i'yi s(i, k) örnek kaydırarak toplar;
    son satırın kayması tam k'dir (deneme periyodu p + k/(M−1))."""
    X = np.asarray(X, float)
    M, p = X.shape
    if M & (M - 1):
        raise ValueError("M ikinin kuvveti olmalı")
    Y = X[:, None, :]                         # (blok, g=1, p)
    g = 1
    while g < M:
        bas, son = Y[0::2], Y[1::2]           # (nb, g, p)
        k = np.arange(2 * g)
        h = k // 2
        kay = k - h
        cift = np.concatenate([son, son], 2)                           # (nb, g, 2p): dairesel kaydırma = dilim
        pen = np.lib.stride_tricks.sliding_window_view(cift, p, axis=2)    # (nb, g, p+1, p)
        Y = bas[:, h, :] + pen[:, h, kay % p, :]
        g *= 2
    return Y[0]


def _kutu_toplam(prof: np.ndarray, w: int) -> np.ndarray:
    """Dairesel kutu toplamı: (…, p) → (…, p), çıktı[j] = prof[j … j+w−1]."""
    p = prof.shape[-1]
    ek = np.concatenate([prof, prof[..., :w]], -1)
    c = np.concatenate([np.zeros(prof.shape[:-1] + (1,)), np.cumsum(ek, -1)], -1)
    return c[..., w:w + p] - c[..., :p]


def profil_snr(prof: np.ndarray, m: int, genislikler=GENISLIKLER) -> tuple[np.ndarray, np.ndarray]:
    """Her profil için en büyük kutu S/N'si ve genişliği. m: profile katkı veren (gerçek) satır sayısı."""
    prof = np.asarray(prof, float)
    p = prof.shape[-1]
    ort = prof.mean(-1, keepdims=True)
    en = np.full(prof.shape[:-1], -np.inf)
    ew = np.ones(prof.shape[:-1], int)
    for w in genislikler:
        if w >= p:
            break
        s = (_kutu_toplam(prof, w) - w * ort).max(-1) / np.sqrt(m * w * (1 - w / p))
        b = s > en
        en[b], ew[b] = s[b], w
    return en, ew


def _ffa_taban(z: np.ndarray, p: int):
    """Seriyi p örneklik satırlara katlayıp (sıfır satırla ikinin kuvvetine tamamlar) FFA uygular."""
    m = z.size // p
    M = 1 << int(np.ceil(np.log2(max(m, 1))))
    X = np.zeros((M, p))
    X[:m] = z[:m * p].reshape(m, p)
    return ffa(X), m, M


def oktavlar(tsamp: float, Pmin: float, Pmax: float, b: int = B_TABAN) -> list[dict]:
    """Oktav tanımları: [P, 2P) için seyreltme f = ⌊P/(b·tsamp)⌋ ve taban periyot aralığı (seyreltilmiş örnek)."""
    out = []
    P = Pmin
    while P < Pmax * (1 - 1e-9):
        f = max(1, int(P / (b * tsamp)))
        out.append({"P": P, "f": f, "p0": int(np.floor(P / (f * tsamp))), "p1": int(np.ceil(2 * P / (f * tsamp)))})
        P *= 2
    return out


def oktav_hazirla(z: np.ndarray, tsamp: float, okt: dict) -> np.ndarray:
    """Oktav hazırlığı (43b): seyreltme, P_asgari/2 pencereli kayan medyan çıkarma, yeniden normalleme. 2B girdide
    (DM × zaman) her satıra ayrı uygulanır. Z karıştırması bu hazırlanmış seriye uygulanır (sıçramasız)."""
    z = np.asarray(z, float)
    if z.ndim == 2:
        return np.stack([oktav_hazirla(r, tsamp, okt) for r in z])
    y = seyrelt(z, okt["f"])
    return normalle(y - taban_cikar(y, okt["p0"] // 2))


def oktav_adaylar(Y: np.ndarray, tsamp: float, okt: dict, k: int = 10, genislikler=GENISLIKLER) -> list[dict]:
    """Hazırlanmış seride (1B ya da DM × zaman) oktavın en yüksek S/N'li k adayı (periyotları %0.5'ten yakın olanlardan
    yalnız en güçlüsü). Her taban periyodu ve satır için en iyi deneme aday olur."""
    Y = np.asarray(Y, float)
    satirlar = Y if Y.ndim == 2 else Y[None, :]
    ts = tsamp * okt["f"]
    ham = []
    for ri, y in enumerate(satirlar):
        for p in range(okt["p0"], okt["p1"]):
            if y.size // p < 2:
                break
            F, m, M = _ffa_taban(y, p)
            s, w = profil_snr(F, m, genislikler)
            kk = int(np.argmax(s))
            Pk = (p + kk / (M - 1)) * ts if M > 1 else p * ts
            if okt["P"] <= Pk < 2 * okt["P"]:
                ham.append({"snr": float(s[kk]), "periyot_s": float(Pk), "genislik": int(w[kk]) * okt["f"],
                            "oktav": okt["P"], "dm_i": ri})
    ham.sort(key=lambda a: -a["snr"])
    out = []
    for a in ham:
        if all(abs(a["periyot_s"] / b["periyot_s"] - 1) >= 0.005 for b in out):
            out.append(a)
        if len(out) == k:
            break
    return out


def parazit_mi(Y: np.ndarray, P_ornek: float) -> bool:
    """Periyodik parazit (dağılmamış): doğrudan katlama S/N'si DM satırları arasında en büyük DM = 0 satırında (satır 0)."""
    Y = np.asarray(Y, float)
    if Y.ndim == 1:
        return False
    return int(np.argmax([katla_snr(r, P_ornek) for r in Y])) == 0


def oktav_en(Y: np.ndarray, tsamp: float, okt: dict) -> dict:
    """Hazırlanmış seride oktavın parazit olmayan en iyi adayı; parazit adaylar silinmez, "parazitler" altında listelenir."""
    ad = oktav_adaylar(Y, tsamp, okt)
    if not ad:
        return {"snr": -np.inf, "periyot_s": float("nan"), "parazitler": []}
    ts = tsamp * okt["f"]
    parazit = [a for a in ad if parazit_mi(Y, a["periyot_s"] / ts)] if np.ndim(Y) == 2 else []
    temiz = [a for a in ad if a not in parazit]
    en = dict(temiz[0]) if temiz else {"snr": -np.inf, "periyot_s": float("nan")}
    en["parazitler"] = [{"periyot_s": a["periyot_s"], "snr": a["snr"]} for a in parazit]
    return en


def oktav_ara(z: np.ndarray, tsamp: float, okt: dict, genislikler=GENISLIKLER) -> dict:
    """Bir oktavda en büyük S/N ve periyodu (1B; hazırlık dahil). 43'teki arayüz."""
    ad = oktav_adaylar(oktav_hazirla(z, tsamp, okt), tsamp, okt, 1, genislikler)
    return ad[0] if ad else {"snr": -np.inf, "periyot_s": float("nan")}


def ffa_ara(z: np.ndarray, tsamp: float, Pmin: float, Pmax: float) -> list[dict]:
    """Oktav başına en iyi aday (P, S/N, genişlik). Girdi önceden normallenmiş olmalı."""
    return [oktav_ara(z, tsamp, o) for o in oktavlar(tsamp, Pmin, Pmax)]


# ---------------------------------------------------------------- doğrudan katlama, bir-darbe-çıkar

def katla_snr(z: np.ndarray, P_ornek: float, nb: int = B_TABAN, genislikler=GENISLIKLER) -> float:
    """Kesirli periyotta (örnek) nb binlik doğrudan katlama ve kutu S/N'si (aynı formül; m = bin başına örnek)."""
    z = np.asarray(z, float)
    nb = int(min(nb, max(int(P_ornek), 2)))
    b = (np.floor((np.arange(z.size) / P_ornek % 1.0) * nb)).astype(int)
    prof = np.bincount(b, z, nb)
    say = np.bincount(b, minlength=nb)
    m = float(say.mean())
    return float(profil_snr(prof[None, :], m, [w for w in genislikler if w < nb])[0][0])


def en_parlak_olay(z: np.ndarray, genislikler=(1, 2, 4, 8, 16, 32, 64, 128)) -> tuple[int, int, float]:
    """En büyük kutu S/N'li tek olay: (başlangıç, genişlik, S/N)."""
    c = np.concatenate([[0.0], np.cumsum(z)])
    en = (0, 1, -np.inf)
    for w in genislikler:
        if w > z.size:
            break
        v = (c[w:] - c[:-w]) / np.sqrt(w)
        i = int(np.argmax(v))
        if v[i] > en[2]:
            en = (i, w, float(v[i]))
    return en


def bir_darbe_orani(z: np.ndarray, P_ornek: float, tsamp: float = None) -> float:
    """En parlak tek olay (iki yanında birer genişlik payla) sıfırlanınca katlanmış S/N'nin önceye oranı."""
    z = np.asarray(z, float)
    once = katla_snr(z, P_ornek)
    i, w, _ = en_parlak_olay(z)
    y = z.copy()
    y[max(0, i - w):i + 2 * w] = 0.0
    sonra = katla_snr(y, P_ornek)
    return float(sonra / once) if once > 0 else 0.0


# ---------------------------------------------------------------- korunumlu ayrıştırma

def periyodik_bilesen(r: np.ndarray, P_ornek: float, nb: int = B_TABAN) -> np.ndarray:
    """r'nin P'de katlanmış ortalama profilinin zamana geri yerleştirilmesi (sıfır ortalamalı)."""
    r = np.asarray(r, float)
    nb = int(min(nb, max(int(P_ornek), 2)))
    b = (np.floor((np.arange(r.size) / P_ornek % 1.0) * nb)).astype(int)
    say = np.maximum(np.bincount(b, minlength=nb), 1)
    prof = np.bincount(b, r, nb) / say
    prof = prof - prof.mean()
    return prof[b]


def ayristir(x: np.ndarray, tsamp: float, periyot_s: float | None, Pmax: float = 12.8) -> dict:
    """x = taban + periyodik + kalan. periyot_s None ise periyodik bileşen sıfırdır. Korunum tanım gereği tamdır."""
    x = np.asarray(x, float)
    taban = taban_cikar(x, int(4 * Pmax / tsamp))
    r = x - taban
    per = periyodik_bilesen(r, periyot_s / tsamp) if periyot_s else np.zeros_like(r)
    kalan = x - taban - per
    return {"taban": taban, "periyodik": per, "kalan": kalan,
            "korunum": float(np.max(np.abs(x - (taban + per + kalan))))}
