"""RF şablon ayrıştırıcıları ve kural motoru (44. dal; ön kayıt docs/superpowers/specs/2026-11-20-fikir-motoru-onkayit.md).
Fikir motorunun dilbilgisi: T1 süpürme (ν⁻², işaretli), T2 doğrusal kayma, T3 dizi, T4 dar bant. Her şablon eşleşmiş süzgeç
araması + kanal başına negatif olmayan en küçük kareler genliğiyle bileşen üretir; korunum tam (kalan = x − bileşen).
Her şablon yok edici sıfır dünya ailesini bildirir (yoksa "sınanamaz"). Bağlı: numpy, sentetik.fizik,
moduller.rf.kalinti_karo, cekirdek.fikir.
"""
from __future__ import annotations

import numpy as np

from cekirdek.fikir import Fikir
from moduller.rf.kalinti_karo import DM_SIFIR, _dm_izgarasi

GENISLIK = (1, 2, 4, 8, 16)
B_AZAMI = 0.4            # s / bant (T2)
P_IZGARA = np.arange(0.020, 0.1001, 0.001)   # s (T3)
N_DIZI = 5
SABLON_TANIM = {
    "T1": "supurme: gecikme = a*(nu^-2 - nu_ust^-2), |a| = 30-1000 (DM); param {isaret: +1|-1} ya da {a: 0} (dagilmamis, sinanamaz)",
    "T2": "dogrusal kayma: gecikme = b*(nu_ust - nu)/bant, b in +/-0.4 s",
    "T3": "dizi: T1 supurmesinin P araliklı 5 kopyasi, P 20-100 ms",
    "T4": "dar bant: 1-3 komsu kanal, bolge boyunca surekli",
}


# ---------------------------------------------------------------- yardımcılar

def _sigma(x: np.ndarray) -> np.ndarray:
    med = np.median(x, 1, keepdims=True)
    s = 1.4826 * np.median(np.abs(x - med), 1)
    return np.where(s > 0, s, 1.0)


def _hizala_topla(xa: np.ndarray, d: np.ndarray) -> np.ndarray:
    """out[g, t] = Σ_c xa[c, (t + d[g, c]) mod T]  (d: (nG, nC) tamsayı).
    80. dal: satırlar 16'lık bloklarla toplanır; blok önbellekte kalır (tam çözünürlükte bellek trafiği ~15 kat azalır).
    Her öğede kanal toplama sırası eskisiyle aynıdır; sonuç bit bit aynı (testler/test_fikir_motoru.py)."""
    T = xa.shape[1]
    d = np.mod(d, T)
    out = np.zeros((d.shape[0], T))
    xx = np.concatenate([xa, xa], 1)
    for a in range(0, d.shape[0], 16):
        o = out[a:a + 16]
        for c in range(xa.shape[0]):
            o += np.lib.stride_tricks.sliding_window_view(xx[c], T)[d[a:a + 16, c]]
    return out


def _kutu(D: np.ndarray, genislikler=GENISLIK):
    """Her satır için en büyük kutu toplamı / sqrt(w): (değer, satır, t0, w)."""
    c = np.concatenate([np.zeros((D.shape[0], 1)), np.cumsum(D, 1)], 1)
    en = (-np.inf, 0, 0, 1)
    for w in genislikler:
        if w > D.shape[1]:
            break
        v = (c[:, w:] - c[:, :-w]) / np.sqrt(w)
        i = np.unravel_index(int(np.argmax(v)), v.shape)
        if v[i] > en[0]:
            en = (float(v[i]), int(i[0]), int(i[1]), w)
    return en


def _sekil(nc, T, aktif, gecikme, baslar, w):
    """S(kanal, zaman): her başlangıç t0 için kanal c'de [t0 + gecikme_c, +w) (dairesel) 1."""
    S = np.zeros((nc, T))
    for t0 in baslar:
        for j, c in enumerate(aktif):
            idx = (int(t0) + int(gecikme[j]) + np.arange(w)) % T
            S[c, idx] = 1.0
    return S


def _genlik(x, S, sig):
    """Kanal başına negatif olmayan en küçük kareler genliği; bileşen ve kazanç (Σ A²·ΣS²/σ²)."""
    ss = (S ** 2).sum(1)
    A = np.where(ss > 0, (x * S).sum(1) / np.where(ss > 0, ss, 1.0), 0.0)
    A = np.maximum(A, 0.0)
    B = A[:, None] * S
    return B, float(np.sum(A ** 2 * ss / sig ** 2))


def _dm_gecikmeleri(geo, aktif, dmler):
    from sentetik.fizik import dm_gecikme_s
    f = np.asarray(geo.f, float)[aktif]
    d = np.stack([dm_gecikme_s(abs(a), f, f.max()) / geo.tsamp_s for a in dmler])
    d = np.rint(d * np.where(np.asarray(dmler) >= 0, 1, -1)[:, None]).astype(int)
    neg = np.asarray(dmler) < 0
    d[neg] -= d[neg].min(1, keepdims=True)
    return d


def _dogrusal_gecikmeleri(geo, aktif, bler):
    f = np.asarray(geo.f, float)[aktif]
    kesir = (f.max() - f) / max(f.max() - f.min(), 1e-9)
    d = np.rint(np.asarray(bler)[:, None] * kesir[None, :] / geo.tsamp_s).astype(int)
    d -= d.min(1, keepdims=True)
    return d


# ---------------------------------------------------------------- şablonlar

_T1_ONBELLEK: dict = {}


def _t1_ara(xs, aktif, geo, m):
    """Tam DM ızgarasında (|a| ≥ 30) bir kez arama; işaret başına en iyi (a, t0, w). İçerik özetiyle önbellekte tutulur
    (T1+, T1− ve T3 aynı dünyada aramayı tekrarlamaz; sonuç önbelleksizle aynıdır)."""
    import hashlib
    anahtar = hashlib.md5(np.ascontiguousarray(xs).tobytes() + aktif.tobytes()).hexdigest()
    if anahtar in _T1_ONBELLEK:
        return _T1_ONBELLEK[anahtar]
    g = _dm_izgarasi(geo, m)
    g = g[np.abs(g) >= DM_SIFIR]                  # T1 dağılmış süpürmedir; a = 0 yalnız {a: 0} ile (sınanamaz)
    D = _hizala_topla(xs, _dm_gecikmeleri(geo, aktif, g))
    out = {}
    for ad, sec in (("+", g > 0), ("-", g < 0), ("*", np.ones(g.size, bool))):
        v, gi, t0, w = _kutu(D[sec])
        out[ad] = (float(g[sec][gi]), t0, w)
    if len(_T1_ONBELLEK) > 256:
        _T1_ONBELLEK.clear()
    _T1_ONBELLEK[anahtar] = out
    return out


def _t1(x, m, geo, param):
    aktif = np.flatnonzero(m)
    sig = _sigma(x)
    xs = x[aktif] / sig[aktif, None]
    if "a" in param:
        a = float(param["a"])
        d = _dm_gecikmeleri(geo, aktif, [a])
        _, _, t0, w = _kutu(_hizala_topla(xs, d))
    else:
        a, t0, w = _t1_ara(xs, aktif, geo, m)[{1: "+", -1: "-"}.get(param.get("isaret"), "*")]
        d = _dm_gecikmeleri(geo, aktif, [a])
    S = _sekil(*x.shape, aktif, d[0], [t0], w)
    B, kaz = _genlik(x, S, sig)
    return B, kaz, {"a": a, "t0": t0, "w": w}


def _t2(x, m, geo, param):
    aktif = np.flatnonzero(m)
    sig = _sigma(x)
    xs = x[aktif] / sig[aktif, None]
    adim = 2 * geo.tsamp_s
    bler = np.arange(-B_AZAMI, B_AZAMI + adim / 2, adim)
    if param.get("isaret") in (1, -1):
        bler = bler[np.sign(bler) == param["isaret"]]
    d = _dogrusal_gecikmeleri(geo, aktif, bler)
    v, gi, t0, w = _kutu(_hizala_topla(xs, d))
    S = _sekil(*x.shape, aktif, d[gi], [t0], w)
    B, kaz = _genlik(x, S, sig)
    return B, kaz, {"b": float(bler[gi]), "t0": t0, "w": w}


def _t3(x, m, geo, param):
    aktif = np.flatnonzero(m)
    sig = _sigma(x)
    _, _, p1 = _t1(x, m, geo, {k: v for k, v in param.items() if k in ("isaret", "a")})
    d = _dm_gecikmeleri(geo, aktif, [p1["a"]])[0]
    Dm = _hizala_topla(x[aktif] / sig[aktif, None], d[None, :])[0]
    T = Dm.size
    en = (-np.inf, 0.0, 0, 1)
    for P in P_IZGARA:
        Ps = P / geo.tsamp_s
        for w in GENISLIK:
            c = np.concatenate([[0.0], np.cumsum(np.concatenate([Dm, Dm[:w]]))])
            kutu = c[w:w + T] - c[:T]
            top = sum(np.roll(kutu, -int(round(k * Ps))) for k in range(N_DIZI)) / np.sqrt(N_DIZI * w)
            i = int(np.argmax(top))
            if top[i] > en[0]:
                en = (float(top[i]), float(P), i, w)
    _, P, t0, w = en
    baslar = [t0 + int(round(k * P / geo.tsamp_s)) for k in range(N_DIZI)]
    S = _sekil(*x.shape, aktif, d, baslar, w)
    B, kaz = _genlik(x, S, sig)
    return B, kaz, {"a": p1["a"], "P": P, "t0": t0, "w": w}


def _t4(x, m, geo, param):
    aktif = np.flatnonzero(m)
    sig = _sigma(x)
    r = x - np.median(x, 1, keepdims=True)
    fazla = np.where(m, (r ** 2).sum(1) / sig ** 2 - x.shape[1], -np.inf)
    en = (-np.inf, 0, 1)
    for k in (1, 2, 3):
        for i in range(len(fazla) - k + 1):
            v = float(np.sum(fazla[i:i + k]))
            if v > en[0]:
                en = (v, i, k)
    v, i, k = en
    B = np.zeros_like(x)
    B[i:i + k] = r[i:i + k]
    return B, max(v, 0.0), {"kanal": i, "k": k}


OLCEKLER = np.linspace(0.7, 1.4, 8)


def _t5(x, m, geo, param):
    """46b: terfi edilmiş biçim. param["bicim"]: bant gecikmeleri (s, ortalaması 0); kanallara doğrusal ara değerleme,
    ölçek 0.7–1.4 (8 değer), zaman serbest; kazanç T2 ile aynı yolla."""
    aktif = np.flatnonzero(m)
    sig = _sigma(x)
    xs = x[aktif] / sig[aktif, None]
    b = np.asarray(param["bicim"], float)
    konum = (np.arange(b.size) + 0.5) / b.size * aktif.size
    gec = np.interp(np.arange(aktif.size) + 0.5, konum, b)
    d = np.rint(OLCEKLER[:, None] * gec[None, :] / geo.tsamp_s).astype(int)
    d -= d.min(1, keepdims=True)
    v, gi, t0, w = _kutu(_hizala_topla(xs, d))
    S = _sekil(*x.shape, aktif, d[gi], [t0], w)
    B, kaz = _genlik(x, S, sig)
    return B, kaz, {"olcek": float(OLCEKLER[gi]), "t0": t0, "w": w}


_SABLON = {"T1": _t1, "T2": _t2, "T3": _t3, "T4": _t4, "T5": _t5}


def uydur(sablon: str, x, m, geo, param: dict | None = None) -> dict:
    """Şablonu bölgeye uydurur: bileşen, kalan (= x − bileşen), kazanç, bulunan parametreler, korunum."""
    x = np.asarray(x, float)
    m = np.asarray(m, bool)
    B, kaz, p = _SABLON[sablon](x, m, geo, dict(param or {}))
    kalan = x - B
    return {"sablon": sablon, "param": p, "bilesen": B, "kalan": kalan, "kazanc": float(kaz),
            "korunum": float(np.max(np.abs(x - (B + kalan))))}


def yok_edici(sablon: str, param: dict) -> str | None:
    """Şablonun sinyal sınıfını yok eden sıfır dünya ailesi; yoksa None (sınanamaz)."""
    if sablon == "T4":
        return None
    if sablon == "T1" and "a" in param and abs(float(param["a"])) < 1e-9:
        return None
    return "C"


# ---------------------------------------------------------------- kural motoru (bağlı değil)

SIRA = [("T1", {"isaret": 1}), ("T1", {"isaret": -1}), ("T2", {}), ("T3", {}), ("T4", {}), ("T1", {"a": 0.0})]


def kural_motoru(b: dict, butce: int = 2) -> list[Fikir]:
    """42. dal tahlil bulgularından öncelikli fikir listesi (ön kayıttaki sabit kurallar), bütçe kadar."""
    oncelik = []
    if b.get("periyodik") == "var":
        oncelik.append(("T3", {}, "periyodik: katlanınca guclenir"))
    if b.get("dm_isareti") == "pozitif":
        oncelik.append(("T1", {"isaret": 1}, "pozitif DM supurmesi"))
    elif b.get("dm_isareti") == "negatif":
        oncelik.append(("T1", {"isaret": -1}, "ters supurme"))
    desen = b.get("desen", "????")
    if desen[:1] == "b" and b.get("dm_isareti") != "sifir":
        oncelik.append(("T2", {}, "zaman tersinde bozuluyor: dogrusal kayma"))
    if b.get("yayilim") == "dar" and b.get("sure") == "surekli":
        oncelik.append(("T4", {}, "dar bant surekli"))
    if b.get("dm_isareti") == "sifir" and b.get("sure") == "anlik":
        oncelik.append(("T1", {"a": 0.0}, "dagilmamis anlik"))
    for s, p in SIRA:
        oncelik.append((s, p, "sira"))
    out, gor = [], set()
    for s, p, o in oncelik:
        anahtar = (s, tuple(sorted(p.items())))
        if anahtar in gor:
            continue
        gor.add(anahtar)
        out.append(Fikir(s, dict(p), o, "kural_motoru"))
        if len(out) == butce:
            break
    return out
