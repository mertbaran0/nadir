"""Oyuncak veri üretici: sabit kayma + sinüs + beyaz gürültüden oluşan, gerçek değerleri bilinen 1-B sinyal.
Oyuncak modülün uçtan uca testinde ve MATLAB doğrulamasında kullanılır. Gerçekçi değildir (gerçekçi veri 1. dalda).
Bağlı: numpy.
"""
from __future__ import annotations

import os

import numpy as np


def make_toy(
    path: str,
    seed: int,
    n: int = 8192,
    sample_rate: float = 100.0,
    offset: float = 2.0,
    freq: float = 7.0,
    amp: float = 1.0,
    noise: float = 0.3,
) -> None:
    rng = np.random.default_rng(seed)
    t = np.arange(n) / sample_rate
    signal = offset + amp * np.sin(2 * np.pi * freq * t) + rng.normal(0.0, noise, n)
    np.savez(path, signal=signal.astype(np.float64), sample_rate=np.float64(sample_rate))


if __name__ == "__main__":
    os.makedirs("data", exist_ok=True)
    out = os.path.join("data", "oyuncak.npz")
    make_toy(out, seed=0)
    with np.load(out) as f:
        print("yazıldı:", out)
        print("ilk 5 değer:", np.round(f["signal"][:5], 4))
