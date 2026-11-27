"""Karşılaştırma yardımcısı (modül kodu DEĞİL): basit sıfır-DM eşleşmiş süzgeci (ZDMF, Men ve ark. 2019 tarifi).
Her örnekte her kanaldan w_c·z(t) çıkarır; z = kanal ortalaması, w_c = Σ x_c z / Σ z². Tüm zamanlarda uygulanır.
Bağlı: numpy.
"""
import numpy as np


def zdmf(x2d: np.ndarray) -> np.ndarray:
    x = np.asarray(x2d, dtype=np.float64)
    z = x.mean(axis=0)
    w = (x @ z) / float(z @ z)
    return x - np.outer(w, z)
