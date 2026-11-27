"""RF kalıntı muayenesi (42. dal; tasarım docs/superpowers/specs/2026-11-19-kalinti-muayenesi-design.md): kalıntının zaman ×
alt bant karolarına eğitimsiz istatistikleri (güç fazlası, basıklık, sıfır-DM kutu S/N, otokorelasyon tepesi), bir bölgenin
"tahlilleri" (DM ±1000 ızgarasında en iyi S/N ve DM işareti, tek kanal S/N, periyodiklik, yayılım, süre) ve parmak izi
dönüşümleri (R zaman tersi, F frekans çevirme, C kanal blok karıştırma, Z zaman blok karıştırma). Bağlı: numpy, sentetik.fizik.
"""
from __future__ import annotations

import numpy as np

GENISLIKLER = (1, 4, 16, 64, 256, 1024)
DM_AZAMI = 1000.0
DM_SIFIR = 30.0          # |DM| bundan küçükse "sıfır DM"
ANLIK_AZAMI = 16         # en iyi kutu genişliği (örnek) bundan küçük ya da eşitse "anlık"
C_SIRA = (2, 4, 0, 3, 1)
Z_SIRA = (2, 0, 3, 1)


def _saglam(seri: np.ndarray) -> np.ndarray:
    med = np.median(seri)
    s = 1.4826 * np.median(np.abs(seri - med))
    return (seri - med) / (s if s > 0 else 1.0)


def _kutu_snr(seri: np.ndarray, genislikler=GENISLIKLER) -> tuple[float, int]:
    """Sağlam ölçeklenmiş serinin kutu süzgeçli en büyük S/N'si ve genişliği."""
    z = _saglam(np.asarray(seri, float))
    c = np.concatenate([[0.0], np.cumsum(z)])
    en, ew = -np.inf, 1
    for w in genislikler:
        if w > z.size:
            break
        v = (c[w:] - c[:-w]).max() / np.sqrt(w)
        if v > en:
            en, ew = float(v), w
    return en, ew


def _acf_tepe(seri: np.ndarray, en_az: int = 10, olay: bool = False) -> float:
    """Normalleştirilmiş otokorelasyonun en_az … n/3 gecikmelerindeki tepesi. olay=True: sağlam ölçeklenmiş serinin
    yalnız 2σ üstü kısmı (seyrek darbe dizilerinde gürültüyü bastırır)."""
    z = np.clip(_saglam(seri) - 2.0, 0.0, None) if olay else np.asarray(seri, float)
    z = z - np.mean(z)
    n = z.size
    if n < 4 * en_az:
        return 0.0
    f = np.fft.rfft(z, 2 * n)
    a = np.fft.irfft(f * np.conj(f))[:n]
    if a[0] <= 0:
        return 0.0
    a = a / a[0]
    return float(np.max(a[en_az: n // 3]))


def karo_istatistikleri(r, m, geo, blok_s: float = 1.0, n_alt: int = 8) -> np.ndarray:
    """(n_zaman_blogu, n_alt, 4): [güç fazlası, basıklık, sıfır-DM kutu S/N, ACF tepesi]. Ölü kanallar dışarıda."""
    r = np.asarray(r, float)
    m = np.asarray(m, bool)
    aktif = np.flatnonzero(m)
    gruplar = np.array_split(aktif, n_alt)
    L = max(int(round(blok_s / geo.tsamp_s)), 8)
    nt = r.shape[1] // L
    out = np.zeros((nt, n_alt, 4))
    for b, g in enumerate(gruplar):
        if g.size == 0:
            continue
        for i in range(nt):
            x = r[g, i * L:(i + 1) * L]
            v = float(np.mean(x ** 2))
            out[i, b, 0] = v - 1.0
            out[i, b, 1] = float(np.mean(x ** 4) / v ** 2 - 3.0) if v > 0 else 0.0
            seri = x.sum(0) / np.sqrt(g.size)
            out[i, b, 2] = _kutu_snr(seri, (1, 4, 16, 64))[0]
            out[i, b, 3] = _acf_tepe(seri)
    return out


def _dm_izgarasi(geo, m) -> np.ndarray:
    from sentetik.fizik import dm_gecikme_s
    f = np.asarray(geo.f, float)[np.asarray(m, bool)]
    k = dm_gecikme_s(1.0, np.array([f.min()]), f.max())[0] / geo.tsamp_s    # DM başına bant boyunca gecikme (örnek)
    adim = max(4.0 / max(k, 1e-9), 0.5)
    n = int(min(np.ceil(DM_AZAMI / adim), 500))
    return np.linspace(-DM_AZAMI, DM_AZAMI, 2 * n + 1)


def _dedisperse_dongu(x, m, geo, dmler):
    """Başvuru (yavaş) sürüm; testte vektörleştirilmiş sürümle karşılaştırılır. Her DM için kanalları gecikmeye göre hizalayıp toplar (dairesel). Negatif DM: ters süpürme."""
    from sentetik.fizik import dm_gecikme_s
    f = np.asarray(geo.f, float)
    aktif = np.flatnonzero(np.asarray(m, bool))
    xa = x[aktif]
    T = x.shape[1]
    t = np.arange(T)
    out = np.empty((len(dmler), T))
    for j, dm in enumerate(dmler):
        d = dm_gecikme_s(abs(dm), f[aktif], f[aktif].max()) / geo.tsamp_s
        d = np.rint(d * (1 if dm >= 0 else -1)).astype(int)
        if dm < 0:
            d = d - d.min()
        idx = (t[None, :] + d[:, None]) % T
        out[j] = np.take_along_axis(xa, idx, 1).sum(0) / np.sqrt(max(aktif.size, 1))
    return out


def _dedisperse_hepsi(x, m, geo, dmler):
    """_dedisperse_dongu ile aynı sonuç; döngü DM'ler yerine kanallar üzerinde (her kanal tüm DM'lere bir kerede)."""
    from sentetik.fizik import dm_gecikme_s
    f = np.asarray(geo.f, float)
    aktif = np.flatnonzero(np.asarray(m, bool))
    xa = x[aktif]
    T = x.shape[1]
    dmler = np.asarray(dmler, float)
    d = np.stack([dm_gecikme_s(abs(dm), f[aktif], f[aktif].max()) / geo.tsamp_s for dm in dmler])   # (nDM, nkanal)
    d = np.rint(d * np.where(dmler >= 0, 1, -1)[:, None]).astype(int)
    neg = dmler < 0
    d[neg] -= d[neg].min(1, keepdims=True)
    d %= T
    out = np.zeros((len(dmler), T))
    for c in range(aktif.size):
        pen = np.lib.stride_tricks.sliding_window_view(np.concatenate([xa[c], xa[c]]), T)   # pen[k] = roll(xa[c], -k)
        out += pen[d[:, c]]
    return out / np.sqrt(max(aktif.size, 1))


def _kutu_snr_satirlar(X: np.ndarray, genislikler=GENISLIKLER) -> tuple[np.ndarray, np.ndarray]:
    """_kutu_snr'nin satır satır vektörleştirilmiş hâli: her satır için en büyük S/N ve genişlik."""
    X = np.asarray(X, float)
    med = np.median(X, 1, keepdims=True)
    s = 1.4826 * np.median(np.abs(X - med), 1, keepdims=True)
    z = (X - med) / np.where(s > 0, s, 1.0)
    c = np.concatenate([np.zeros((X.shape[0], 1)), np.cumsum(z, 1)], 1)
    en = np.full(X.shape[0], -np.inf)
    ew = np.ones(X.shape[0], int)
    for w in genislikler:
        if w > X.shape[1]:
            break
        v = (c[:, w:] - c[:, :-w]).max(1) / np.sqrt(w)
        b = v > en
        en[b], ew[b] = v[b], w
    return en, ew


def bolge_olc(x, m, geo) -> dict:
    """Bölgenin tahlilleri: Y (yapı: DM ±1000 ve tek kanal en iyi S/N'nin büyüğü), dm, dm_isareti, S_dm, S_kanal, acf,
    yayilim (dar/genis), sure (anlik/surekli)."""
    x = np.asarray(x, float)
    m = np.asarray(m, bool)
    dmler = _dm_izgarasi(geo, m)
    D = _dedisperse_hepsi(x, m, geo, dmler)
    sn, sw = _kutu_snr_satirlar(D)
    j = int(np.argmax(sn))
    s_dm, w_dm = float(sn[j]), int(sw[j])
    if m.any():
        kn, kw = _kutu_snr_satirlar(x[np.flatnonzero(m)])
        kj = int(np.argmax(kn))
        s_k, w_k = float(kn[kj]), int(kw[kj])
    else:
        s_k, w_k = 0.0, 1
    dm = float(dmler[j])
    dar = s_k > s_dm
    w = w_k if dar else w_dm
    return {"Y": float(max(s_dm, s_k)), "S_dm": float(s_dm), "S_kanal": float(s_k), "dm": dm,
            "dm_isareti": "sifir" if abs(dm) < DM_SIFIR else ("pozitif" if dm > 0 else "negatif"),
            "acf": _acf_tepe(D[j], olay=True), "yayilim": "dar" if dar else "genis", "sure": "anlik" if w <= ANLIK_AZAMI else "surekli"}


def donustur(x, ad: str, rng=None) -> np.ndarray:
    """Parmak izi dönüşümleri. R: zaman tersi; F: frekans çevirme; C: kanal blokları (5) sabit sırayla karıştırılır ve
    içleri ters çevrilir; Z: zaman blokları (4) sabit sırayla karıştırılır."""
    x = np.asarray(x)
    if ad == "R":
        return x[:, ::-1].copy()
    if ad == "F":
        return x[::-1].copy()
    if ad == "C":
        bl = np.array_split(np.arange(x.shape[0]), len(C_SIRA))
        return x[np.concatenate([bl[k][::-1] for k in C_SIRA])].copy()
    if ad == "Z":
        bl = np.array_split(np.arange(x.shape[1]), len(Z_SIRA))
        return x[:, np.concatenate([bl[k] for k in Z_SIRA])].copy()
    raise ValueError(f"bilinmeyen dönüşüm: {ad}")
