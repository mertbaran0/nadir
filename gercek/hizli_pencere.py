"""33. dal hızlandırması: Lovell pencere dışa aktarımının iki ağır adımı için sayısal olarak EŞDEĞER, hızlı sürümler.
(1) SVD prizma: aktif kanal × zaman matrisinin tam SVD'si yerine Gram matrisi G = X·Xᵀ (kanal × kanal) ve onun öz ayrışımı;
tekil değer = √özdeğer, zemin = U_k U_kᵀ X (aynı Marchenko–Pastur eşiği, aynı σ). İşlemcide 800 × 10417'de 5.3 s → 0.3 s.
(2) DM–zaman serileri: tüm DM'ler kanal kanal birlikte toplanır. xp="torch" ikisini GPU'da yapar (Colab). Donmuş sürümler
(moduller.rf.zemin.svd_prizma, gercek.pencere.dm_serileri) değişmez; eşdeğerlik testler/test_hizli_pencere.py'de.
Bağlı: numpy, (isteğe bağlı) torch, gercek.kanit, gercek.pencere_lovell (arka uç kancaları).
"""
from __future__ import annotations

import numpy as np


def _medyan_t(a, dim):
    """numpy.median ile aynı tanım (çift sayıda öğede iki ortancanın ortalaması); torch.median alt ortancayı verir."""
    import torch
    s, _ = torch.sort(a, dim=dim)
    n = s.shape[dim]
    lo = s.narrow(dim, (n - 1) // 2, 1)
    hi = s.narrow(dim, n // 2, 1)
    return ((lo + hi) / 2).squeeze(dim)


def _cihaz():
    import torch
    return "cuda" if torch.cuda.is_available() else "cpu"


def svd_prizma_gram(x, geo, xp: str = "numpy", kip_say: bool = False):
    """moduller.rf.zemin.svd_prizma ile aynı ZEMİN bileşeni b (temiz = x − b); maskeli kanallar 0."""
    x = np.asarray(x, dtype=np.float64)
    a = np.any(x != 0, axis=1)
    b = np.zeros_like(x)
    X = x[a]
    C, T = X.shape
    if C < 3:
        return (b, 0) if kip_say else b
    esik_kat = np.sqrt(C) + np.sqrt(T)
    if xp == "torch":
        import torch
        Xt = torch.from_numpy(X).to(_cihaz())
        d = torch.diff(Xt, dim=1)
        med = _medyan_t(d, 1).unsqueeze(1)
        sig = float(_medyan_t(1.4826 * _medyan_t(torch.abs(d - med), 1), 0)) / np.sqrt(2)
        del d
        w, U = torch.linalg.eigh(Xt @ Xt.T)
        S = torch.sqrt(torch.clamp(w, min=0))
        sec = S > sig * esik_kat
        k = int(sec.sum())
        if k:
            Uk = U[:, sec]
            b[a] = (Uk @ (Uk.T @ Xt)).cpu().numpy()
    else:
        d = np.diff(X, axis=1)
        sig = float(np.median(1.4826 * np.median(np.abs(d - np.median(d, axis=1, keepdims=True)), axis=1))) / np.sqrt(2)
        w, U = np.linalg.eigh(X @ X.T)
        S = np.sqrt(np.clip(w, 0, None))
        sec = S > sig * esik_kat
        k = int(sec.sum())
        if k:
            Uk = U[:, sec]
            b[a] = Uk @ (Uk.T @ X)
    return (b, k) if kip_say else b


def dm_serileri_toplu(z, m, geo, dmler=None, xp: str = "numpy"):
    """gercek.pencere.dm_serileri ile aynı (DM, örnek) dizisi: Σ_c z[c, t + kay_c], 0 ≤ t + kay_c < n."""
    from gercek.kanit import _kaymalar
    from gercek.pencere import DMT_DM
    dmler = DMT_DM if dmler is None else dmler
    z = np.asarray(z, np.float64)
    sec = np.flatnonzero(m)
    n = z.shape[1]
    kay = np.stack([_kaymalar(geo, float(d)) for d in dmler])[:, sec]          # (D, C_aktif)
    P = int(np.abs(kay).max()) if kay.size else 0
    if xp == "torch":
        import torch
        cih = _cihaz()
        Z = torch.zeros(len(sec), n + 2 * P, dtype=torch.float64, device=cih)
        Z[:, P:P + n] = torch.from_numpy(z[sec]).to(cih)
        K = torch.from_numpy(kay).to(cih) + P
        t = torch.arange(n, device=cih)
        out = torch.zeros(len(dmler), n, dtype=torch.float64, device=cih)
        for j in range(len(sec)):
            out += Z[j][t[None, :] + K[:, j][:, None]]
        return out.cpu().numpy()
    Z = np.zeros((len(sec), n + 2 * P))
    Z[:, P:P + n] = z[sec]
    t = np.arange(n)
    out = np.zeros((len(dmler), n))
    for j in range(len(sec)):
        out += Z[j][t[None, :] + kay[:, j][:, None] + P]
    return out


def kullan(xp: str | None):
    """pencere_lovell'in arka ucunu seçer: None = donmuş işlemci sürümleri; "numpy" = Gram yolu (işlemci); "torch" = GPU."""
    from gercek import pencere_lovell as PL
    if xp is None:
        PL.ARKA.update(svd=None, dms=None)
        return
    PL.ARKA.update(svd=lambda z, geo: svd_prizma_gram(z, geo, xp=xp),
                   dms=(lambda z, m, geo: dm_serileri_toplu(z, m, geo, xp=xp)) if xp == "torch" else None)
