"""Radyo fiziği formülleri: dispersiyon gecikmesi, kanal içi yayılma, S/N'den genliğe dönüşüm, hüzme düzeni ve kazancı.
Üretecin "gerçek değeri" bu formüllere dayanır; MATLAB ile bağımsız doğrulanır (Task 9).
Bağlı: numpy.
"""
from __future__ import annotations

import numpy as np

K_DM = 4.148808e3  # s · MHz² / (pc cm⁻³)


def dm_gecikme_s(dm: float, f_mhz: np.ndarray, f_ref_mhz: float) -> np.ndarray:
    """Düşük frekans, referansa göre ne kadar geç gelir (saniye)."""
    f = np.asarray(f_mhz, dtype=np.float64)
    return K_DM * float(dm) * (f**-2 - float(f_ref_mhz) ** -2)


def kanal_ici_yayilma_s(dm: float, df_mhz: float, f_mhz: np.ndarray) -> np.ndarray:
    """Bir kanalın genişliği içinde darbenin yayıldığı süre (saniye)."""
    f = np.asarray(f_mhz, dtype=np.float64)
    return 8.3e-6 * float(dm) * abs(float(df_mhz)) * (f / 1000.0) ** -3


def snr_genlik(snr: float, sigma: float, n_kanal: int, w_ornek: float) -> float:
    """Kutu biçimli, düz tayflı darbe için kanal-örnek başına genlik (yayılmadan önce, 'istenen' S/N)."""
    return float(snr) * float(sigma) / np.sqrt(float(n_kanal) * float(w_ornek))


def huzme_konumlari(n: int, aralik_derece: float) -> np.ndarray:
    if n == 1:
        return np.zeros((1, 2))
    if n == 3:
        a = np.deg2rad([0.0, 180.0])
    elif n == 7:
        a = np.deg2rad(np.arange(6) * 60.0)
    else:
        raise ValueError(f"hüzme sayısı 1, 3 ya da 7 olmalı, gelen {n}")
    ring = aralik_derece * np.column_stack([np.cos(a), np.sin(a)])
    return np.vstack([np.zeros((1, 2)), ring])


def huzme_kazanci(kaynak: tuple[float, float], merkez: np.ndarray, sigma_b_derece: float) -> float:
    r2 = float(np.sum((np.asarray(kaynak, dtype=np.float64) - np.asarray(merkez, dtype=np.float64)) ** 2))
    return float(np.exp(-r2 / (2.0 * sigma_b_derece**2)))
