"""44b: bir bölgenin dinamik spektrumunu dil modelinin okuyabileceği kaba bir metin haritasına çevirir (bant × zaman,
0–9 rakamları). Neden: dil modeli fikir kaynağı, tahlil bulgularına (42'de güvenilmez çıktı) değil, verinin kendisine
baksın. Bağlı: yalnız numpy; bölgeyi gercek.fikir_motoru verir.
"""
from __future__ import annotations

import numpy as np

N_BANT, N_ZAMAN, ESIK = 16, 64, 2.5


def harita(x: np.ndarray, m: np.ndarray, n_bant: int = N_BANT, n_zaman: int = N_ZAMAN, esik: float = ESIK) -> np.ndarray:
    """Kanal başına sağlam standartlaştırma → (bant × zaman hücresi) toplamı → hücrenin gürültüsüne bölünmüş anlamlılık
    (√örnek sayısı) → rakam ⌊değer − esik⌋, 0–9'a kırpılmış (gürültü hücreleri ≈ 0). Döner: (n_bant, n_zaman) tamsayı.
    Üst satır en yüksek frekans (kanal 0). Toplam (tepe değil): dağılmış darbe bant içinde birkaç örnek kayar."""
    xa = np.where(m[:, None], x, 0.0).astype(float)
    med = np.median(xa, 1, keepdims=True)
    s = 1.4826 * np.median(np.abs(xa - med), 1, keepdims=True)
    z = np.where(s > 0, (xa - med) / np.where(s > 0, s, 1), 0.0)
    C, T = z.shape
    kb = np.linspace(0, C, n_bant + 1).astype(int)
    kz = np.linspace(0, T, n_zaman + 1).astype(int)
    toplam = np.add.reduceat(np.add.reduceat(z, kb[:-1], axis=0), kz[:-1], axis=1)
    n_kanal = np.add.reduceat((s[:, 0] > 0) & m, kb[:-1]).astype(float)
    n = np.maximum(n_kanal[:, None] * np.diff(kz)[None, :], 1.0)
    return np.clip(np.floor(toplam / np.sqrt(n) - esik), 0, 9).astype(int)


def metin(h: np.ndarray) -> str:
    """Harita → satır başına bir bant; satır başında bant sırası (00 = en yüksek frekans)."""
    return "\n".join(f"{i:02d} " + "".join(str(v) for v in r) for i, r in enumerate(h))
