"""Ölçüm araçları: tamsayı kaydırmalı dedispersiyon, kutu süzgeçli S/N ve tayf eğimi.
Üretecin "gerçekleşen" değerlerini ve testleri besler; MATLAB'da aynı tanımla bağımsız tekrarlanır.
Bağlı: sentetik.fizik, numpy.
"""
from __future__ import annotations

import numpy as np

from sentetik.fizik import dm_gecikme_s


def dedisperse(veri2d: np.ndarray, dm: float, f_mhz: np.ndarray, tsamp_s: float) -> np.ndarray:
    """Her kanalı kendi gecikmesi kadar (en yakın tamsayı örnek) geri kaydırıp toplar; referans = f_mhz[0]."""
    n_c, n_s = veri2d.shape
    kay = np.rint(dm_gecikme_s(dm, f_mhz, f_mhz[0]) / tsamp_s).astype(int)
    out = np.zeros(n_s, dtype=np.float64)
    for c in range(n_c):
        sh = kay[c]
        if sh < n_s:
            out[: n_s - sh] += veri2d[c, sh:]
    return out


def tayf_egimi(x: np.ndarray, tsamp_s: float, f_min_hz: float, f_max_hz: float) -> float:
    """Periyodogramın log-log doğrusal uydurmasının eğimi (kırmızı gürültüde ≈ −α)."""
    x = np.asarray(x, dtype=np.float64)
    p = np.abs(np.fft.rfft(x - x.mean())) ** 2
    f = np.fft.rfftfreq(x.size, tsamp_s)
    sec = (f >= f_min_hz) & (f <= f_max_hz) & (p > 0)
    return float(np.polyfit(np.log10(f[sec]), np.log10(p[sec]), 1)[0])


TABAN_PENCERE_KAT = 25  # yerel taban penceresi = 25 × kutu genişliği (keyfi, kalibre edilecek)


def kayan_medyan(x: np.ndarray, pencere: int) -> np.ndarray:
    """Yerel taban çizgisi: adımlı kayan medyan + doğrusal ara değer (gerçek arama hatlarının taban çıkarımı gibi)."""
    pencere = max(int(pencere), 1)
    adim = max(pencere // 4, 1)
    merk = np.arange(0, x.size, adim)
    m = np.array([np.median(x[max(c - pencere // 2, 0): c + pencere // 2 + 1]) for c in merk])
    return np.interp(np.arange(x.size), merk, m)


def kutu_snr(seri: np.ndarray, merkez_ornek: int, w_ornek: int) -> float:
    """Yerel taban (kayan medyan) çıkarıldıktan sonra kutu süzgeçli S/N. Genel medyan kullanılsaydı kırmızı gürültünün
    yavaş dalgalanması her darbenin tabanını farklı kaydırır ve S/N'yi rastgele bozardı."""
    w = max(int(w_ornek), 1)
    r = seri - kayan_medyan(seri, TABAN_PENCERE_KAT * w)
    a = merkez_ornek - w // 2
    kutu = r[max(a, 0): a + w]
    disari = np.ones(r.size, dtype=bool)
    disari[max(merkez_ornek - 2 * w, 0): merkez_ornek + 2 * w] = False
    taban = r[disari]
    med = float(np.median(taban))
    sig = 1.4826 * float(np.median(np.abs(taban - med)))
    if sig == 0.0:
        return 0.0
    return float((kutu.sum() - kutu.size * med) / (sig * np.sqrt(kutu.size)))
