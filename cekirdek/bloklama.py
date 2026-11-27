"""Taşmalı bloklama: büyük veriyi belleğe sığacak bloklara böler ve blokları paralel işler.
Her örneğin tek bir sahip bloğu vardır; taşma yalnız bağlamdır. Böylece sınırdaki olay ne kaybolur ne iki kez sayılır.
Bağlı: numpy ve standart kütüphane (concurrent.futures).
"""
from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
from typing import Callable, TypeVar

import numpy as np

T = TypeVar("T")


@dataclass(frozen=True)
class Block:
    block_id: int
    core: slice      # bu bloğun sahip olduğu örnekler
    context: slice   # core ± taşma, veri sınırında kırpılmış (yalnız bağlam)


def make_blocks(n: int, block_size: int, overlap: int) -> list[Block]:
    if n < 1 or block_size < 1 or overlap < 0:
        raise ValueError(f"geçersiz bloklama: n={n}, block_size={block_size}, overlap={overlap}")
    blocks = []
    for i, start in enumerate(range(0, n, block_size)):
        stop = min(start + block_size, n)
        blocks.append(Block(i, slice(start, stop), slice(max(0, start - overlap), min(n, stop + overlap))))
    return blocks


def owner_block(index: int, blocks: list[Block]) -> int:
    for b in blocks:
        if b.core.start <= index < b.core.stop:
            return b.block_id
    raise IndexError(f"{index} hiçbir bloğun sahip bölgesinde değil")


def block_seed(master_seed: int, block_id: int) -> int:
    """Ana tohumdan bloğa özgü, sıradan bağımsız tohum."""
    return int(np.random.SeedSequence([master_seed, block_id]).generate_state(1)[0])


def run_blocks(
    fn: Callable[[Block], T],
    blocks: list[Block],
    parallel: bool = False,
    max_workers: int | None = None,
) -> list[T]:
    """Sonuçlar her zaman block_id sırasında döner. Paralelde fn modül düzeyinde tanımlı olmalı (pickle)."""
    if not parallel or len(blocks) < 2:
        return [fn(b) for b in blocks]
    with ProcessPoolExecutor(max_workers=max_workers) as ex:
        return list(ex.map(fn, blocks))


def create_memmap(path: str, shape: tuple[int, ...]) -> np.memmap:
    """SSD üzerinde float64 dizi: RAM'e sığmayan kalıntı ve bileşenler için."""
    return np.memmap(path, dtype=np.float64, mode="w+", shape=shape)
