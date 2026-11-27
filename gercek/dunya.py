"""Sıfır dünyalar (15. dal, ön kayıt: docs/superpowers/specs/2026-11-10-sifir-dunyalar-design.md): aynı gözlemin, dispers
darbenin toplanamadığı ama gürültü ve parazitin aynen kaldığı kopyaları. Aktif kanallar (f ≥ 1124.53 MHz) bitişik BLOK
bloğa bölünür, her blok kendi içinde ters çevrilir, bloklar hiçbiri eski yerinde kalmayacak bir sırayla dizilir. Zaman ve
frekans ekseni değişmez; kanal maskesi veriyle taşınır. Yön adları: "ileri", "ters", "d<k>" (ileri + dünya k), "td<k>"
(ters + dünya k), "n<k>" / "tn<k>" (blok içi çevirme YOK). DİKKAT (ön kayıt Ek 1): "td" geçerli bir darbesiz kontrol
DEĞİLDİR — zaman tersi + blok içi kanal tersi darbeyi blok blok geri getirir; ters zamanda "tn" kullanılır.
Bağlı: yalnız numpy (tarama ve kesit bu modülü kullanır).
"""
from __future__ import annotations

import itertools
import re

import numpy as np

BLOK = 5
TOHUM = 15
F_ALT_AKTIF = 1124.53125  # en alt aktif kanal (alt 11 kanal yazarlarca sıfırlanmış)


def _siralar() -> list[tuple[int, ...]]:
    tum = [p for p in itertools.permutations(range(BLOK)) if all(p[i] != i for i in range(BLOK))]
    idx = np.random.default_rng(TOHUM).permutation(len(tum))
    return [tum[i] for i in idx]


SIRALAR = _siralar()  # 44 sıra; dünya k → SIRALAR[k − 1]


def aktif_kanallar(f_mhz) -> np.ndarray:
    return np.flatnonzero(np.asarray(f_mhz, dtype=float) >= F_ALT_AKTIF - 1e-6)


def permutasyon(n_kanal: int, aktif: np.ndarray, kimlik: int, blok_ici_ters: bool = True) -> np.ndarray:
    """p: yeni[i] = eski[p[i]]; aktif olmayan kanallar yerinde. blok_ici_ters=False: bloklar yalnız yer değiştirir."""
    if not 1 <= kimlik <= len(SIRALAR):
        raise ValueError(f"dünya kimliği 1–{len(SIRALAR)} olmalı: {kimlik}")
    bloklar = np.array_split(np.asarray(aktif), BLOK)
    p = np.arange(n_kanal)
    p[aktif] = np.concatenate([bloklar[b][::-1] if blok_ici_ters else bloklar[b] for b in SIRALAR[kimlik - 1]])
    return p


def uygula(z: np.ndarray, maske: np.ndarray, f_mhz, kimlik: int, blok_ici_ters: bool = True) -> tuple[np.ndarray, np.ndarray]:
    p = permutasyon(z.shape[0], aktif_kanallar(f_mhz), kimlik, blok_ici_ters)
    return z[p], np.asarray(maske)[p]


def yon_coz(yon: str) -> tuple[bool, int | None]:
    """(zaman ters mi, dünya kimliği ya da None)."""
    if yon == "ileri":
        return False, None
    if yon == "ters":
        return True, None
    m = re.fullmatch(r"(t?)[dn](\d+)", yon)
    if not m:
        raise ValueError(f"bilinmeyen yön: {yon}")
    return bool(m.group(1)), int(m.group(2))


def blok_ici_ters(yon: str) -> bool:
    """"d"/"td" dünyalarında blok içi kanal sırası ters çevrilir; "n"/"tn" dünyalarında çevrilmez."""
    return re.fullmatch(r"t?n\d+", yon) is None
