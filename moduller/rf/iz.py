"""46b: serbest süpürme izi — kanal başına varış zamanını, komşu kanallar arası adımı sınırlı en güçlü yol olarak bulur
(Viterbi / dinamik programlama). Neden: kitaplıktaki şablonların (T1–T4) açıklayamadığı bir süpürmenin biçimini, biçim
varsaymadan ölçmek; terfi kuralı bu biçimleri gözlemler arasında kümeler. Bağlı: numpy, scipy.ndimage.
"""
from __future__ import annotations

import numpy as np
from scipy.ndimage import maximum_filter1d, uniform_filter1d

ADIM, GEN = 64, 4      # örnek: komşu kanallar arası en büyük kayma; kanal serisi düzleştirme genişliği


def _std(x, m):
    xa = np.where(m[:, None], x, 0.0).astype(float)
    med = np.median(xa, 1, keepdims=True)
    s = 1.4826 * np.median(np.abs(xa - med), 1, keepdims=True)
    return np.where((s > 0) & m[:, None], (xa - med) / np.where(s > 0, s, 1), 0.0)


def iz(x: np.ndarray, m: np.ndarray, adim: int = ADIM, gen: int = GEN) -> tuple[np.ndarray, float]:
    """Döner: (aktif kanallarda varış örneği, yol puanı / √(aktif kanal)). Pasif kanallar yolu taşır (adım serbest değil)."""
    y = uniform_filter1d(_std(x, m), gen, axis=1) * np.sqrt(gen)
    C, T = y.shape
    puan = y[0].copy()
    geri = np.zeros((C, T), np.int32)
    idx = np.arange(T)
    for c in range(1, C):
        w = adim if m[c] else 0
        enb = maximum_filter1d(puan, 2 * w + 1, mode="constant", cval=-np.inf) if w else puan
        # hangi komşudan geldiği: pencere içinde enb'ye eşit olan ilk konum
        kay = np.lib.stride_tricks.sliding_window_view(np.pad(puan, w, constant_values=-np.inf), 2 * w + 1) if w else None
        geri[c] = idx + (np.argmax(kay, 1) - w) if w else idx
        puan = enb + y[c]
    d = np.zeros(C, np.int64)
    d[-1] = int(np.argmax(puan))
    for c in range(C - 1, 0, -1):
        d[c - 1] = geri[c, d[c]]
    return d[m], float(puan.max() / np.sqrt(max(m.sum(), 1)))


def tanimlayici(d: np.ndarray, tsamp: float, n_bant: int = 8) -> np.ndarray:
    """İz → n_bant bant medyanı (s), ortalaması çıkarılmış: biçim, zamandan bağımsız."""
    b = np.array([np.median(p) for p in np.array_split(d.astype(float), n_bant)]) * tsamp
    return b - b.mean()


def bicim_tam(d: np.ndarray, tsamp: float, n: int = 64) -> np.ndarray:
    """İz → aktif bant boyunca n eşit aralıklı noktaya doğrusal ara değerleme (s), ortalaması çıkarılmış. Terfi edilen
    biçim, üyelerin bu tam çözünürlüklü izlerinin ortalamasıdır (8 bant medyanı kenarları düzleştirir)."""
    k = np.arange(d.size) + 0.5
    b = np.interp((np.arange(n) + 0.5) / n * d.size, k, d.astype(float)) * tsamp
    return b - b.mean()
