"""Katman ve hüzme başına adlı rastgele sayı akışları.
Bir katmanı açıp kapatmak diğer katmanların rastgele sayılarını değiştirmesin diye her katman kendi akışını kullanır.
Bağlı: numpy, zlib.
"""
from __future__ import annotations

import zlib

import numpy as np


def katman_rng(ana_tohum: int, katman: str, huzme: int = 0) -> np.random.Generator:
    ss = np.random.SeedSequence([int(ana_tohum), zlib.crc32(katman.encode("utf-8")), int(huzme)])
    return np.random.default_rng(ss)
