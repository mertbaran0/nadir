"""Hızlı tek darbe araması (vektörel; GPU'ya taşınabilir): donmuş hattın `arama.aday_ara`'sıyla BİREBİR aynı sonuç.
Fark yalnız hesap düzeni: dedispersiyon tüm DM'ler için aynı anda, kanal kanal (aynı kanal sırasıyla) toplanır — Python
işlem sayısı kanal × DM'den kanal sayısına iner. Kayan medyan taban ve σ, kutu süzgeci ve "eşitlikte küçük DM / küçük
genişlik" kuralı aynen korunur. `xp="torch"` aynı adımları PyTorch ile yapar (Colab GPU; doğrulama defterde
colab/hizli_dogrulama.ipynb). ÖLÇÜLDÜ: numpy yolu İŞLEMCİDE eski koddan YAVAŞTIR (672 kanal, 195 DM: 71 s'ye karşı 18 s;
dağınık bellek okuması). İşlemcide arama.aday_ara kullanılır; bu modülün amacı GPU yolu ve onun doğruluk referansıdır.
COLAB T4 ÖLÇÜMÜ (12 Kasım 2026, colab/hizli_dogrulama.ipynb): torch yolu 4 / 4 durumda numpy ile BİREBİR aynı adaylar; ama
hız 0.5–1.7× (kazanç yok). Nedenler: (1) Colab işlemcisi aramayı Lovell boyutunda ~1.5 s'de yapıyor — dedispersiyon asıl
darboğaz değil; (2) DM başına GPU↔işlemci taşıması. Sıradaki: parça süresinin profili (SVD prizma / arama / diğer), sonra
yalnız gerçek darboğazın GPU'ya taşınması (büyük olasılıkla SVD ve tüm DM'lerin toplu kutu süzgeci).
Bağlı: moduller.rf.arama (Bulgu, ADAY_KUTULARI, _hazirla), sentetik.fizik.
"""
from __future__ import annotations

import numpy as np

from moduller.rf.arama import ADAY_KUTULARI, Bulgu, _hazirla
from sentetik.fizik import dm_gecikme_s


def _kaymalar(geo, dmler) -> np.ndarray:
    f = np.asarray(geo.f, float)
    return np.stack([np.rint(dm_gecikme_s(float(d), f, f[0]) / geo.tsamp_s).astype(np.int64) for d in dmler])   # (D, C)


def dedisperse_hepsi(x: np.ndarray, kay: np.ndarray) -> np.ndarray:
    """out[d, t] = Σ_c x[c, t + kay[d, c]] (t + kay < n); kanallar arama.dedisperse ile AYNI sırada toplanır."""
    C, n = x.shape
    D = kay.shape[0]
    out = np.zeros((D, n))
    t = np.arange(n)
    xp = np.concatenate([x, np.zeros((C, 1))], axis=1)          # n. sütun: taşan indeksler için sıfır
    for c in range(C):
        idx = np.minimum(t[None, :] + kay[:, c][:, None], n)
        out += xp[c][idx]
    return out


def aday_ara_hizli(veri2d: np.ndarray, geo, dmler, genislikler=ADAY_KUTULARI, esik: float = 7.0,
                   kanal_maske: np.ndarray | None = None, xp: str = "numpy") -> list[Bulgu]:
    if xp == "torch":
        return _aday_ara_torch(veri2d, geo, dmler, genislikler, esik, kanal_maske)
    x = np.asarray(veri2d, dtype=np.float64)
    aktif = np.ones(x.shape[0], bool) if kanal_maske is None else np.asarray(kanal_maske, bool)
    if kanal_maske is not None:
        x = np.where(aktif[:, None], x, 0.0)
    n = x.shape[1]
    dmler = np.asarray(list(dmler), float)
    kay = _kaymalar(geo, dmler)
    seri = dedisperse_hepsi(x, kay)
    en = np.full(n, -np.inf)
    en_dm = np.zeros(n)
    en_w = np.ones(n, dtype=int)
    for j, dm in enumerate(dmler):
        gecerli = n - int(kay[j][aktif].max()) if aktif.any() else n
        if gecerli <= max(genislikler[0], 3):
            continue
        r, sig = _hazirla(seri[j, :gecerli], geo.tsamp_s)
        if sig <= 0:
            continue
        S = np.concatenate([[0.0], np.cumsum(r)])
        for w in genislikler:
            if w >= r.size:
                break
            snr = (S[w:] - S[:-w]) / (sig * np.sqrt(w))
            daha = snr > en[: snr.size]
            if daha.any():
                idx = np.flatnonzero(daha)
                en[idx] = snr[idx]
                en_dm[idx] = dm
                en_w[idx] = w
    return _kumele(en, en_dm, en_w, esik, genislikler)


def _kumele(en, en_dm, en_w, esik, genislikler) -> list[Bulgu]:
    ust = np.flatnonzero(en >= esik)
    if ust.size == 0:
        return []
    kumeler = np.split(ust, np.flatnonzero(np.diff(ust) > max(genislikler)) + 1)
    out = []
    for k in kumeler:
        i = int(k[np.argmax(en[k])])
        out.append(Bulgu(float(en[i]), float(en_dm[i]), i, int(en_w[i])))
    return out


def _aday_ara_torch(veri2d, geo, dmler, genislikler, esik, kanal_maske) -> list[Bulgu]:
    """Aynı algoritma PyTorch'ta (float64). Dedispersiyon ve kutu süzgeci GPU'da; kayan medyan taban (az sayıda medyan)
    numpy ile aynı tanımla. Colab defterinde numpy sürümüyle karşılaştırılır."""
    import torch
    cihaz = "cuda" if torch.cuda.is_available() else "cpu"
    x = np.asarray(veri2d, dtype=np.float64)
    aktif = np.ones(x.shape[0], bool) if kanal_maske is None else np.asarray(kanal_maske, bool)
    if kanal_maske is not None:
        x = np.where(aktif[:, None], x, 0.0)
    C, n = x.shape
    dmler = np.asarray(list(dmler), float)
    kay = _kaymalar(geo, dmler)
    X = torch.cat([torch.from_numpy(x), torch.zeros(C, 1, dtype=torch.float64)], 1).to(cihaz)
    K = torch.from_numpy(kay).to(cihaz)
    t = torch.arange(n, device=cihaz)
    seri = torch.zeros(len(dmler), n, dtype=torch.float64, device=cihaz)
    for c in range(C):
        seri += X[c][torch.clamp(t[None, :] + K[:, c][:, None], max=n)]
    seri = seri.cpu().numpy()
    en = np.full(n, -np.inf)
    en_dm = np.zeros(n)
    en_w = np.ones(n, dtype=int)
    for j, dm in enumerate(dmler):
        gecerli = n - int(kay[j][aktif].max()) if aktif.any() else n
        if gecerli <= max(genislikler[0], 3):
            continue
        r, sig = _hazirla(seri[j, :gecerli], geo.tsamp_s)
        if sig <= 0:
            continue
        R = torch.from_numpy(r).to(cihaz)
        S = torch.cat([torch.zeros(1, dtype=torch.float64, device=cihaz), torch.cumsum(R, 0)])
        for w in genislikler:
            if w >= r.size:
                break
            snr = ((S[w:] - S[:-w]) / (sig * np.sqrt(w))).cpu().numpy()
            daha = snr > en[: snr.size]
            if daha.any():
                idx = np.flatnonzero(daha)
                en[idx] = snr[idx]
                en_dm[idx] = dm
                en_w[idx] = w
    return _kumele(en, en_dm, en_w, esik, genislikler)
