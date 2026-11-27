"""RF modülünün ortak sayısal yardımcıları: kanal başına sağlam gürültü, kanal kayan medyanı, IQR aykırı bulucu.
Ayrıştırıcılar ve modül aynı tanımları kullansın diye tek yerde.
Bağlı: numpy, sentetik.olcum.kayan_medyan.
"""
from __future__ import annotations

import numpy as np

from sentetik.olcum import kayan_medyan


def kanal_gurultusu(x: np.ndarray) -> np.ndarray:
    """Kanal başına gürültü: zaman farklarının MAD'i / √2 (yavaş taban ve kırmızı gürültüden az etkilenir)."""
    d = np.diff(np.asarray(x, dtype=np.float64), axis=1)
    med = np.nanmedian(d, axis=1, keepdims=True)
    return 1.4826 * np.nanmedian(np.abs(d - med), axis=1) / np.sqrt(2.0)


def kanal_kayan_medyan(x: np.ndarray, pencere: int) -> np.ndarray:
    """Her kanal için zaman boyunca kayan medyan."""
    x = np.asarray(x, dtype=np.float64)
    return np.vstack([kayan_medyan(x[c], pencere) for c in range(x.shape[0])])


def iqr_aykiri(deger: np.ndarray, k: float) -> np.ndarray:
    """Q3 + k·IQR üstündeki değerler (yüksek aykırılar)."""
    q1, q3 = np.percentile(deger, [25, 75])
    return deger > q3 + k * (q3 - q1)


def kanal_kayan_medyan_maskeli(x: np.ndarray, pencere: int, zaman_maskesi: np.ndarray) -> np.ndarray:
    """Maskelenen zaman örneklerini (ör. darbe) DIŞLAYARAK kanal başına adımlı kayan medyan + doğrusal ara değer.
    Penceresi tamamen maskeli olan merkezler atlanır, değerleri komşulardan ara değerle gelir."""
    x = np.asarray(x, dtype=np.float64)
    n = x.shape[1]
    adim = max(int(pencere) // 4, 1)
    merk = np.arange(0, n, adim)
    out = np.empty_like(x)
    for c in range(x.shape[0]):
        m, gec = [], []
        for t in merk:
            a, b = max(t - pencere // 2, 0), t + pencere // 2 + 1
            v = x[c, a:b][~zaman_maskesi[a:b]]
            if v.size:
                m.append(np.median(v))
                gec.append(t)
        out[c] = np.interp(np.arange(n), gec, m) if gec else 0.0
    return out
