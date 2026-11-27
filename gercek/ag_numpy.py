"""Donmuş görüntü ağının (18. dal mimarisi, 40/41. dal ağırlıkları) numpy ileri geçişi. Neden: 72. dalda yeni sıfır dünya
adaylarını GPU ve torch olmadan, yayımlanan .npz ağırlıklarıyla (docs/MODEL_WEIGHTS.md) puanlamak; Colab'daki pA'yı yeniden
üretir. Mimari: 3 × (evrişim 3×3, BatchNorm, ReLU, 2×2 havuz) → küresel ortalama → 64 → ReLU → 2; sıcaklıkla softmax.
Bağlı: yalnız numpy, data/model/agirlik_arecibo_5764{4,5}.npz.
"""
from __future__ import annotations

import os

import numpy as np

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GUNLER = ("57644", "57645")
EPS = 1e-5                                    # torch BatchNorm2d varsayılanı


def evrisim(x: np.ndarray, w: np.ndarray, b: np.ndarray) -> np.ndarray:
    """3×3, adım 1, dolgu 1 (torch Conv2d ile aynı çapraz ilinti). x: (n, c, h, w)."""
    n, c, h, wd = x.shape
    xp = np.pad(x, ((0, 0), (0, 0), (1, 1), (1, 1)))
    y = np.zeros((n, w.shape[0], h, wd), np.float64)
    for i in range(3):
        for j in range(3):
            y += np.einsum("nchw,oc->nohw", xp[:, :, i:i + h, j:j + wd], w[:, :, i, j], optimize=True)
    return y + b[None, :, None, None]


def havuz(x: np.ndarray) -> np.ndarray:
    n, c, h, w = x.shape
    return x[:, :, :h // 2 * 2, :w // 2 * 2].reshape(n, c, h // 2, 2, w // 2, 2).max(axis=(3, 5))


def olasilik(logit: np.ndarray, T: float) -> np.ndarray:
    z = np.asarray(logit, np.float64) / T
    z = z - z.max(1, keepdims=True)
    p = np.exp(z)
    return (p / p.sum(1, keepdims=True))[:, 1]


def agirlik(gun: str) -> dict:
    return dict(np.load(os.path.join(KOK, "data", "model", f"agirlik_arecibo_{gun}.npz")))


def logit(W: dict, x: np.ndarray) -> np.ndarray:
    h = np.asarray(x, np.float64)
    for k in range(3):
        p = f"oz__{k}__"
        h = evrisim(h, W[p + "0__weight"], W[p + "0__bias"])
        h = (h - W[p + "1__running_mean"][None, :, None, None]) / np.sqrt(W[p + "1__running_var"][None, :, None, None] + EPS)
        h = h * W[p + "1__weight"][None, :, None, None] + W[p + "1__bias"][None, :, None, None]
        h = havuz(np.maximum(h, 0.0))
    h = h.mean(axis=(2, 3))
    h = np.maximum(h @ W["bas__0__weight"].T + W["bas__0__bias"], 0.0)
    return h @ W["bas__3__weight"].T + W["bas__3__bias"]


def pA(X: np.ndarray, yigin: int = 256) -> np.ndarray:
    """İki Arecibo gün modelinin olasılık ortalaması (Colab ag_lovell_tek_hucre.py ile aynı ön işleme: nan→0, ±50 kırpma)."""
    X = np.clip(np.nan_to_num(np.asarray(X, np.float32)), -50, 50)
    out = np.zeros(len(X))
    for g in GUNLER:
        W = agirlik(g)
        T = float(W["T"])
        out += np.concatenate([olasilik(logit(W, X[i:i + yigin]), T) for i in range(0, len(X), yigin)] or [np.zeros(0)])
    return out / len(GUNLER)
