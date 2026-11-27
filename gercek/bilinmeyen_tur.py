"""Bilinmeyen tür eklemeleri (30. dal, N3 sınaması): eğitimde HİÇ bulunmayan sinyal biçimleri — sistemin "bilinmeyeni yakalar"
iddiası bunlarla sınanır. Türler: "trombon" (frekansta aşağı kayan alt darbeler), "dizi" (periyodik darbe dizisi), "ters"
(negatif DM: yüksek frekans geç gelir), "ton" (frekansta kayan dar bantlı ton, dağılmasız). Her desen σ = 1 birimde ve
eşleşik süzgeç S/N'si (‖P‖) hedef değere ölçeklenir. Bağlı: sentetik.fizik.
"""
from __future__ import annotations

import numpy as np

TURLER = ("trombon", "dizi", "ters", "ton")


def _darbe(geo, maske, t_merkez, dm, w_s, f_merkez, fwhm, n):
    from sentetik.fizik import dm_gecikme_s
    t = np.arange(n)[None, :]
    f = np.asarray(geo.f, float)
    gec = dm_gecikme_s(abs(dm), f, f[0]) * (1 if dm >= 0 else -1)
    if dm < 0:                                       # ters süpürme: en alt aktif kanala göre (yüksek frekans geç)
        gec = gec - gec[maske].min() if maske.any() else gec
    merkez = t_merkez + gec[:, None] / geo.tsamp_s
    sig = max(w_s / 2.3548 / geo.tsamp_s, 0.5)
    zarf = np.exp(-0.5 * ((f - f_merkez) / (fwhm / 2.3548)) ** 2) * maske
    return zarf[:, None] * np.exp(-0.5 * ((t - merkez) / sig) ** 2)


def desen(tur: str, sekil, geo, maske, merkez: int, snr: float, dm: float = 565.0, tohum: int = 0) -> np.ndarray:
    n_c, n = sekil
    maske = np.asarray(maske, bool)
    rng = np.random.default_rng(tohum)
    f = np.asarray(geo.f, float)
    fa = f[maske] if maske.any() else f
    f_ust, f_alt = float(fa.max()), float(fa.min())
    if tur == "trombon":
        k = 3
        P = sum(_darbe(geo, maske, merkez + i * 0.004 / geo.tsamp_s, dm, 0.002,
                       f_ust - (i + 0.5) * (f_ust - f_alt) / k, (f_ust - f_alt) / k, n) for i in range(k))
    elif tur == "dizi":
        per = float(rng.uniform(0.03, 0.08))
        P = sum(_darbe(geo, maske, merkez + i * per / geo.tsamp_s, dm, 0.002, (f_ust + f_alt) / 2, 2 * (f_ust - f_alt), n)
                for i in range(5))
    elif tur == "ters":
        P = _darbe(geo, maske, merkez, -dm, 0.003, (f_ust + f_alt) / 2, 2 * (f_ust - f_alt), n)
    elif tur == "ton":
        t = np.arange(n)
        sure = 0.2 / geo.tsamp_s
        icinde = np.abs(t - merkez) <= sure / 2
        f0 = f_ust - (t - (merkez - sure / 2)) / sure * (f_ust - f_alt) * 0.6
        P = np.exp(-0.5 * ((f[:, None] - f0[None, :]) / 8.0) ** 2) * icinde[None, :] * maske[:, None]
    elif tur == "bilinen":                            # 42. dal: bilinen tür, pozitif DM dağılmış darbe
        P = _darbe(geo, maske, merkez, dm, 0.002, (f_ust + f_alt) / 2, 2 * (f_ust - f_alt), n)
    elif tur == "dar_ton":                            # 42. dal: sürekli dar bant ton (parazit benzeri), ~1 s, 2–3 kanal
        t = np.arange(n)
        icinde = np.abs(t - merkez) <= 0.5 / geo.tsamp_s
        k = int(rng.integers(2, max(3, maske.sum() - 3)))
        kanal = np.flatnonzero(maske)[k]
        zarf = np.exp(-0.5 * ((f - f[kanal]) / (0.6 * abs(f[1] - f[0]))) ** 2) * maske
        P = zarf[:, None] * icinde[None, :] * (1 + 0.3 * np.sin(2 * np.pi * t / 50.0))[None, :]
    elif tur == "gulumseme":                          # 46b: terfi deneyinin yeni türü; gecikme frekansta parabolik
        t = np.arange(n)[None, :]
        mid, yari = (f_ust + f_alt) / 2, (f_ust - f_alt) / 2
        gec = 0.5 * ((f - mid) / yari) ** 2           # s: ortada 0, kenarlarda 0.5
        sig = max(0.002 / 2.3548 / geo.tsamp_s, 0.5)
        P = maske[:, None] * np.exp(-0.5 * ((t - merkez - gec[:, None] / geo.tsamp_s) / sig) ** 2)
    elif tur == "anlik_genis":                        # 42. dal: anlık geniş bant sıçrama (DM 0), ~2 ms
        P = _darbe(geo, maske, merkez, 0.0, 0.002, (f_ust + f_alt) / 2, 4 * (f_ust - f_alt), n)
    else:
        raise ValueError(f"bilinmeyen tür: {tur}")
    P = np.asarray(P, float)
    nrm = float(np.sqrt(np.sum(P ** 2)))
    return P * (snr / nrm) if nrm > 0 else P
