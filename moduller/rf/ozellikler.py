"""RF bileşen özellikleri — imza tarayıcının (6a) girdisi. Bileşene YALNIZ kendi verisinden (kanal × zaman) altı bakış
açısıyla bakar: zaman, frekans, dispersiyon, sürüklenme, periyodiklik, genlik. Hangi ayrıştırıcıdan geldiğine (provenance)
bakılmaz. Genlik dışındaki tüm özellikler ölçekten bağımsızdır. Bağlı: moduller.rf.arama, numpy.
"""
from __future__ import annotations

import numpy as np

from moduller.rf.arama import KABA_DM_LISTESI, dedisperse

GRUPLAR: dict[str, list[str]] = {
    "zaman": ["zaman_doluluk", "zaman_basiklik", "zaman_acf1", "yavaslik"],
    "frekans": ["frekans_doluluk", "frekans_acf1", "frekans_duzluk"],
    "dispersiyon": ["disp_ustunluk", "disp_log_dm"],
    "suruklenme": ["kayma_iliski", "kayma_yayilim"],
    "periyodiklik": ["per_guc", "per_log_periyot"],
    "genlik": ["genlik_log", "isaret", "tepe_orani"],
}
OZELLIK_ADLARI: list[str] = [a for g in GRUPLAR.values() for a in g]

DM_LISTESI = (0.0,) + tuple(d for d in KABA_DM_LISTESI if d <= 1500.0)  # 8 s'lik örneğe sığan DM'ler (keyfi)
KUTULAR = (1, 2, 4, 8, 16, 32, 64, 128, 256)
DOLULUK_PAYI = 0.9  # enerjinin %90'ını taşıyan kesir
YAVAS_HZ = 1.0
KUCUK = 1e-300


def _doluluk(E: np.ndarray) -> float:
    """Medyan üstü (fazla) enerjinin %90'ını taşımak için gereken eleman kesri; gürültü tabanı medyanla düşülür."""
    f = np.maximum(E - np.median(E), 0.0)
    top = f.sum()
    if top <= 0:
        return 1.0
    s = np.cumsum(np.sort(f)[::-1])
    return float((np.searchsorted(s, DOLULUK_PAYI * top) + 1) / E.size)


def _acf1(v: np.ndarray) -> float:
    v = v - v.mean()
    d = float(v @ v)
    return float(v[:-1] @ v[1:] / d) if d > 0 else 0.0


def _basiklik(v: np.ndarray) -> float:
    v = v - v.mean()
    s2 = float(np.mean(v * v))
    return float(np.log(max(np.mean(v ** 4) / (s2 * s2), 1e-6))) if s2 > 0 else float(np.log(3.0))


def _sigma(r: np.ndarray) -> float:
    """Sağlam gürültü: MAD; gürültüsüz model bileşeninde (MAD = 0) küçük bir std payına düşer (ölçekle doğrusal)."""
    return max(1.4826 * float(np.median(np.abs(r))), 1e-3 * float(r.std()), KUCUK)


def _kutu_snr(seri: np.ndarray) -> float:
    r = seri - np.median(seri)
    sig = _sigma(r)
    if not np.any(r):
        return 0.0
    S = np.concatenate([[0.0], np.cumsum(r)])
    en = 0.0
    for w in KUTULAR:
        if w >= r.size:
            break
        en = max(en, float((S[w:] - S[:-w]).max() / (sig * np.sqrt(w))))
    return en


def _periyodiklik(seri: np.ndarray, tsamp_s: float, harmonik: int = 5) -> tuple[float, float]:
    p = np.abs(np.fft.rfft(seri - seri.mean())) ** 2
    n = p.size
    T = seri.size * tsamp_s
    if n < 4 or p[1:].sum() <= 0:
        return 0.0, float(np.log10(T))
    p[0] = 0.0
    toplam = p.copy()
    for h in range(2, harmonik + 1):
        idx = np.arange(n) * h
        ok = idx < n
        toplam[ok] += p[idx[ok]]
    k = int(np.argmax(toplam[2:]) + 2)  # en az 2 tam tur
    medyan = float(np.median(toplam[1:]))
    oran = toplam[k] / medyan if medyan > 0 else toplam[k] / max(toplam[1:].mean(), KUCUK)
    return float(np.log10(max(oran, 1.0))), float(np.log10(T / k))


def _suruklenme(x: np.ndarray, f_mhz: np.ndarray, Ec: np.ndarray) -> tuple[float, float]:
    """Enerjili kanalların tepe zamanı ile ν⁻² arasındaki ilişki (dispersiyon/sürüklenme) ve tepe zamanlarının yayılımı."""
    n_c, n_s = x.shape
    sec = np.flatnonzero(Ec >= np.median(Ec)) if np.any(Ec > 0) else np.array([], int)
    if sec.size < 3:
        return 0.0, 0.0
    w = 8
    S = np.concatenate([np.zeros((sec.size, 1)), np.cumsum(x[sec], axis=1)], axis=1)
    tepe = np.argmax(S[:, w:] - S[:, :-w], axis=1).astype(float)
    u = f_mhz[sec] ** -2.0
    if tepe.std() == 0 or u.std() == 0:
        return 0.0, 0.0
    return float(np.corrcoef(tepe, u)[0, 1]), float(tepe.std() / n_s)


def ozellikler(x2d: np.ndarray, geo) -> np.ndarray:
    x = np.asarray(x2d, dtype=np.float64)
    Et = (x * x).sum(0)
    Ec = (x * x).sum(1)
    m = x.mean(0)
    rms = float(np.sqrt(np.mean(x * x)))

    pm = np.abs(np.fft.rfft(m - m.mean())) ** 2
    fr = np.fft.rfftfreq(m.size, geo.tsamp_s)
    yavaslik = float(pm[(fr > 0) & (fr < YAVAS_HZ)].sum() / pm[1:].sum()) if pm[1:].sum() > 0 else 0.0
    rc = np.sqrt(Ec)
    duzluk = float(np.exp(np.mean(np.log(Ec + KUCUK))) / Ec.mean()) if Ec.mean() > 0 else 1.0

    seriler = {dm: dedisperse(x, dm, geo) for dm in DM_LISTESI}
    snr = {dm: _kutu_snr(s) for dm, s in seriler.items()}
    en_dm = max(snr, key=snr.get)
    s0, sb = snr[0.0], snr[en_dm]
    ustunluk = (sb - s0) / max(sb, abs(s0)) if max(sb, abs(s0)) > 0 else 0.0

    kayma, yayilim = _suruklenme(x, geo.f, Ec)
    per_guc, per_log = _periyodiklik(seriler[en_dm], geo.tsamp_s)
    toplam_abs = float(np.abs(x).sum())

    d = {
        "zaman_doluluk": _doluluk(Et), "zaman_basiklik": _basiklik(m), "zaman_acf1": _acf1(m), "yavaslik": yavaslik,
        "frekans_doluluk": _doluluk(Ec), "frekans_acf1": _acf1(rc), "frekans_duzluk": duzluk,
        "disp_ustunluk": float(ustunluk), "disp_log_dm": float(np.log1p(en_dm)),
        "kayma_iliski": kayma, "kayma_yayilim": yayilim,
        "per_guc": per_guc, "per_log_periyot": per_log,
        "genlik_log": float(np.log10(max(rms, 1e-12))),
        "isaret": float(x.sum() / toplam_abs) if toplam_abs > 0 else 0.0,
        "tepe_orani": float(np.log10(np.abs(x).max() / rms)) if rms > 0 else 0.0,
    }
    return np.array([d[a] for a in OZELLIK_ADLARI])
