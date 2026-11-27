"""Renkli (RGB) PNG kodlayıcı: bağımlılıksız (numpy + zlib). Renk tablosu viridis'e yakın, algısal olarak düzgün ve
renk körlüğüne dayanıklı; değerler yüzdelik aralığa ölçeklenir. Arayüzün dinamik tayf ve DM–zaman görselleri için.
Bağlı: numpy, zlib.
"""
from __future__ import annotations

import struct
import zlib

import numpy as np

# viridis'in 9 düğüm noktası (sRGB), aralarında doğrusal ara değer
_DUGUM = np.array([[68, 1, 84], [71, 44, 122], [59, 81, 139], [44, 113, 142], [33, 144, 141],
                   [39, 173, 129], [92, 200, 99], [170, 220, 50], [253, 231, 37]], float)
LUT = np.stack([np.interp(np.linspace(0, 8, 256), np.arange(9), _DUGUM[:, k]) for k in range(3)], axis=1)


def rgb_png(a: np.ndarray, alt: float = 1.0, ust: float = 99.5) -> bytes:
    a = np.asarray(a, float)
    fin = np.isfinite(a)
    lo, hi = (np.percentile(a[fin], alt), np.percentile(a[fin], ust)) if fin.any() else (0.0, 1.0)
    idx = np.clip((np.nan_to_num(a, nan=lo) - lo) / max(hi - lo, 1e-12) * 255, 0, 255).astype(np.uint8)
    rgb = LUT[idx].astype(np.uint8)
    h, w = idx.shape
    ham = b"".join(b"\x00" + rgb[i].tobytes() for i in range(h))

    def parca(tur, veri):
        return struct.pack(">I", len(veri)) + tur + veri + struct.pack(">I", zlib.crc32(tur + veri) & 0xFFFFFFFF)

    return (b"\x89PNG\r\n\x1a\n" + parca(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
            + parca(b"IDAT", zlib.compress(ham, 6)) + parca(b"IEND", b""))


def renkle(a: np.ndarray, alt: float = 1.0, ust: float = 99.5) -> np.ndarray:
    """Skaler dizi → (h, w, 3) uint8 RGB (viridis); üzerine işaret çizmek için (31. dal, bulgu görüntüleri)."""
    a = np.asarray(a, float)
    fin = np.isfinite(a)
    lo, hi = (np.percentile(a[fin], alt), np.percentile(a[fin], ust)) if fin.any() else (0.0, 1.0)
    idx = np.clip((np.nan_to_num(a, nan=lo) - lo) / max(hi - lo, 1e-12) * 255, 0, 255).astype(np.uint8)
    return LUT[idx].astype(np.uint8)


def png_rgb(rgb: np.ndarray) -> bytes:
    """(h, w, 3) uint8 → PNG (renk türü 2)."""
    rgb = np.ascontiguousarray(rgb, dtype=np.uint8)
    h, w, _ = rgb.shape
    ham = b"".join(b"\x00" + rgb[i].tobytes() for i in range(h))

    def parca(tur, veri):
        return struct.pack(">I", len(veri)) + tur + veri + struct.pack(">I", zlib.crc32(tur + veri) & 0xFFFFFFFF)

    return (b"\x89PNG\r\n\x1a\n" + parca(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
            + parca(b"IDAT", zlib.compress(ham, 6)) + parca(b"IEND", b""))
