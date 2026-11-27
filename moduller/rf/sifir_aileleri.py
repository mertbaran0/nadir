"""RF sıfır dünya aileleri (41. dal; tasarım B.2, B.6): her aile hangi sinyal sınıfını yok ettiğini bildirir. C = kanal blok
permütasyonu (gercek.dunya), R = süpürme yönünü çevirme (zaman tersi ya da frekans çevirme; tek aile, tek oy; ikisi birlikte
darbeyi geri getirdiği için yasak). Z = zaman blok karıştırma (43. dal; periyodiklik sınıfı, `zaman_blok`). Bağlı: numpy.
"""
from __future__ import annotations

import numpy as np

AILELER = {"C": ("dagilmis_darbe",), "R": ("dagilmis_darbe",)}


def zaman_ters(z: np.ndarray) -> np.ndarray:
    return np.asarray(z)[:, ::-1]


def frekans_cevir(z: np.ndarray) -> np.ndarray:
    return np.asarray(z)[::-1, :]


_R = (zaman_ters, frekans_cevir)


def uygula_R(z: np.ndarray, kip: str = "zaman") -> np.ndarray:
    if kip == "zaman":
        return zaman_ters(z)
    if kip == "frekans":
        return frekans_cevir(z)
    raise ValueError(f"R kipi 'zaman' ya da 'frekans' olmalı: {kip}")


def bilesik(*donusumler):
    """Dönüşümleri sırayla uygular; R ailesinden birden çok dönüşüm verilirse hata (birlikte süpürmeyi geri getirir)."""
    if sum(d in _R for d in donusumler) > 1:
        raise ValueError("R ailesi tek oy: zaman tersi ve frekans çevirme birlikte uygulanamaz")

    def f(z):
        for d in donusumler:
            z = d(z)
        return z
    return f


def zaman_blok(x: np.ndarray, Lmin: float, Lmax: float, rng) -> np.ndarray:
    """Z ailesi (43. dal): son eksen, uzunlukları düzgün [Lmin, Lmax] örnek olan bloklara bölünür, blok sırası karıştırılır.
    Rastgele blok boyu, boyun periyodun katı olmasından doğan sızıntıyı önler. Değerlerin çoklu kümesi korunur; blok içi
    yapı (tek darbe, kırmızı gürültü, patlama) korunur; Lmin ≥ P/2 ve Lmax ≤ P iken P periyodunun faz uyumu bozulur."""
    x = np.asarray(x)
    n = x.shape[-1]
    sinir = [0]
    while sinir[-1] < n:
        sinir.append(sinir[-1] + int(max(1, round(rng.uniform(Lmin, Lmax)))))
    sinir[-1] = n
    bloklar = [np.arange(a, b) for a, b in zip(sinir[:-1], sinir[1:])]
    sira = rng.permutation(len(bloklar))
    return x[..., np.concatenate([bloklar[k] for k in sira])].copy()
