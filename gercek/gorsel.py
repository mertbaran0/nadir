"""Aday görselleri (saf numpy + zlib; matplotlib gerekmez): adayın DM'inde dedisperse edilmiş dinamik tayf (frekans ×
zaman) ve frekansta toplanmış profil → gri tonlu PNG; katalog dışı / katalog / ters adaylar için HTML galeri. Görsel yorum
fiziksel kanıt değildir; incelemeye yardımcıdır. Bağlı: gercek.kesit, gercek.egitim_kumesi, sentetik.fizik.
"""
from __future__ import annotations

import base64
import io
import os
import struct
import sys
import zlib

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np

from sentetik.fizik import dm_gecikme_s


def _png_bayt(img: np.ndarray) -> bytes:
    a = np.asarray(img, float)
    lo, hi = np.nanpercentile(a, 1), np.nanpercentile(a, 99.5)
    u8 = np.clip((a - lo) / max(hi - lo, 1e-12) * 255, 0, 255).astype(np.uint8)
    h, w = u8.shape
    ham = b"".join(b"\x00" + u8[i].tobytes() for i in range(h))

    def parca(tur, veri):
        return struct.pack(">I", len(veri)) + tur + veri + struct.pack(">I", zlib.crc32(tur + veri) & 0xFFFFFFFF)

    return (b"\x89PNG\r\n\x1a\n" + parca(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 0, 0, 0, 0))
            + parca(b"IDAT", zlib.compress(ham, 9)) + parca(b"IEND", b""))


def gri_png(yol: str, img: np.ndarray) -> None:
    with open(yol, "wb") as f:
        f.write(_png_bayt(img))


def dinamik_tayf(z: np.ndarray, geo, maske: np.ndarray, dm: float, t0: int, yarim: int = 120):
    """(kanal × 2·yarim) dedisperse edilmiş pencere (t0 = bandın tepesindeki varış ortada) ve frekansta toplanmış profil."""
    kay = np.rint(dm_gecikme_s(dm, geo.f, geo.f[0]) / geo.tsamp_s).astype(int)
    n = z.shape[1]
    D = np.zeros((z.shape[0], 2 * yarim))
    for c in np.flatnonzero(maske):
        a = t0 - yarim + kay[c]
        lo, hi = max(a, 0), min(a + 2 * yarim, n)
        if hi > lo:
            D[c, lo - a:hi - a] = z[c, lo:hi]
    return D, D[maske].sum(axis=0)


def panel(z, geo, maske, dm, t0, w, yarim=120, kat=2) -> np.ndarray:
    """Görsel panel: üstte profil (16 piksel), altta dinamik tayf; zamanda w örneğe göre biraz düzleştirilir."""
    D, prof = dinamik_tayf(z, geo, maske, dm, t0, yarim)
    k = max(int(w // 2), 1)
    if k > 1:
        cek = np.ones(k) / k
        D = np.array([np.convolve(r, cek, mode="same") for r in D])
        prof = np.convolve(prof, cek, mode="same")
    D[~maske] = np.nan
    p = (prof - np.median(prof)) / max(np.std(prof), 1e-12)
    ust = np.full((16, D.shape[1]), np.nan)
    yuk = np.clip(np.rint((p - p.min()) / max(np.ptp(p), 1e-12) * 15).astype(int), 0, 15)
    for j, v in enumerate(yuk):
        ust[15 - v:, j] = 1.0
    ust = np.where(np.isnan(ust), 0.0, ust) * np.nanpercentile(D, 99.5)
    img = np.vstack([ust, np.full((2, D.shape[1]), np.nanmedian(D)), np.nan_to_num(D, nan=float(np.nanmedian(D)))])
    return np.repeat(np.repeat(img, kat, axis=0), kat, axis=1)


def galeri(ogeler: list[dict], yol: str, baslik: str) -> str:
    """ogeler: {'baslik', 'grup', 'img'} — gruplara ayrılmış HTML (PNG'ler gömülü)."""
    gruplar: dict[str, list[dict]] = {}
    for o in ogeler:
        gruplar.setdefault(o["grup"], []).append(o)
    h = [f"<!doctype html><meta charset='utf-8'><title>{baslik}</title>",
         "<style>body{font-family:sans-serif;background:#fff;color:#111;margin:16px}"
         ".k{display:inline-block;margin:6px;vertical-align:top;font-size:12px}"
         "img{image-rendering:pixelated;border:1px solid #999}</style>", f"<h1>{baslik}</h1>",
         "<p>Her panel: üstte frekansta toplanmış profil, altta adayın DM'inde dedisperse edilmiş dinamik tayf (yukarı = yüksek "
         "frekans, sağa = zaman, ±120 örnek × 655 µs ≈ ±79 ms). Gerçek dispers darbe dikey, dar bir çizgi olarak görünür. "
         "Gri bantlar maskeli kanallar. Görsel yorum fiziksel kanıt değildir.</p>"]
    for g, lst in gruplar.items():
        h.append(f"<h2>{g} ({len(lst)})</h2>")
        for o in lst:
            b64 = base64.b64encode(_png_bayt(o["img"])).decode()
            h.append(f"<div class='k'><img src='data:image/png;base64,{b64}'><br>{o['baslik']}</div>")
    with open(yol, "w", encoding="utf-8") as f:
        f.write("\n".join(h))
    return yol
