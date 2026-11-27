"""47c ışık eğrisi dönem özelliği: Kepler çeyreği → sönüm doluluğu (çeyreğin kendi medyan/MAD'ine göre z < −5 kadans oranı),
merkez doluluğu (kontrol, iki yön) ve seviye; 16 parçadan ortalama ve se. 47a çekirdeği (cekirdek.zaman_degisim) bu çeyrek
serilerini sınar. Bağlı: numpy, astropy.io.fits (yalnız okuma).
"""
from __future__ import annotations

import numpy as np

ESIK = 5.0


def normalize(F) -> tuple[np.ndarray, float, float]:
    """F → f = F/medyan − 1. Döner: f, medyan, korunum (F − medyan·(1 + f))."""
    F = np.asarray(F, float)
    med = float(np.median(F))
    f = F / med - 1
    return f, med, float(np.abs(F - med * (1 + f)).max())


def ceyrek_doluluk(f, yon: str = "asagi", n_parca: int = 16, esik: float = ESIK) -> tuple[float, float]:
    """Çeyreğin kendi medyan/MAD'ine göre z; 'asagi': z < −esik, 'iki': |z| > esik. 16 parçanın oran ortalaması ve se."""
    f = np.asarray(f, float)
    m = np.median(f)
    mad = 1.4826 * np.median(np.abs(f - m))
    z = (f - m) / mad if mad > 0 else np.zeros_like(f)
    olay = z < -esik if yon == "asagi" else np.abs(z) > esik
    oran = np.array([p.mean() for p in np.array_split(olay, n_parca)])
    return float(oran.mean()), float(oran.std(ddof=1) / np.sqrt(n_parca))


def ceyrek_sayim(f, esik: float = ESIK) -> tuple[int, int]:
    """49: çeyreğin kendi medyan/MAD'ine göre z < −esik kadans sayısı k ve toplam n (doluluk = k/n, parçasız)."""
    f = np.asarray(f, float)
    m = np.median(f)
    mad = 1.4826 * np.median(np.abs(f - m))
    if mad <= 0:
        return 0, len(f)
    return int(((f - m) / mad < -esik).sum()), len(f)


def ceyrek_oku(yol: str) -> dict:
    """Kepler llc.fits → çeyrek no, modül, zaman, PDCSAP, SAP, merkezler (yalnız SAP_QUALITY = 0 ve sonlu)."""
    from astropy.io import fits
    with fits.open(yol, memmap=True) as h:
        b = h[1].data
        sut = ["TIME", "PDCSAP_FLUX", "SAP_FLUX", "MOM_CENTR1", "MOM_CENTR2"]
        iyi = b["SAP_QUALITY"] == 0
        for s in sut:
            iyi &= np.isfinite(b[s])
        o = {s: np.array(b[s][iyi], float) for s in sut}
        o["ceyrek"], o["modul"] = int(h[0].header["QUARTER"]), int(h[0].header["MODULE"])
    return o


def ceyrek_ozellik(c: dict) -> dict:
    """Bir çeyreğin üç ölçüsü + korunum."""
    f, _, kor = normalize(c["PDCSAP_FLUX"])
    d, dse = ceyrek_doluluk(f, "asagi")
    m1 = ceyrek_doluluk(normalize(c["MOM_CENTR1"])[0], "iki")
    m2 = ceyrek_doluluk(normalize(c["MOM_CENTR2"])[0], "iki")
    return {"ceyrek": c["ceyrek"], "modul": c["modul"], "n": len(f), "sonum": d, "sonum_se": dse,
            "merkez": (m1[0] + m2[0]) / 2, "merkez_se": float(np.hypot(m1[1], m2[1]) / 2),
            "log_sap": float(np.log10(np.median(c["SAP_FLUX"]))), "korunum": kor}
