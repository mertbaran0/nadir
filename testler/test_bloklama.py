"""Bloklama testleri: her örnek tam bir blokta sahiplenilir, sınırdaki olay bir kez sayılır, paralel = sıralı.
Bağlı: cekirdek.bloklama.
"""
import numpy as np
import pytest

from cekirdek.bloklama import Block, block_seed, create_memmap, make_blocks, owner_block, run_blocks


@pytest.mark.parametrize("n,b,o", [(100, 30, 5), (100, 100, 5), (7, 3, 0), (5, 50, 10), (1, 1, 0)])
def test_cores_partition_all_indices_exactly_once(n, b, o):
    idx = np.concatenate([np.arange(n)[blk.core] for blk in make_blocks(n, b, o)])
    assert np.array_equal(idx, np.arange(n))


def test_context_contains_core_and_is_clipped():
    blocks = make_blocks(100, 30, 5)
    for blk in blocks:
        assert blk.context.start <= blk.core.start and blk.context.stop >= blk.core.stop
        assert blk.context.start >= 0 and blk.context.stop <= 100
    assert blocks[1].context == slice(25, 65)
    assert blocks[0].context == slice(0, 35) and blocks[-1].context == slice(85, 100)


def test_single_block_when_block_larger_than_data():
    blocks = make_blocks(5, 50, 10)
    assert blocks == [Block(0, slice(0, 5), slice(0, 5))]


@pytest.mark.parametrize("n,b,o", [(0, 10, 0), (10, 0, 0), (10, 5, -1)])
def test_invalid_args_raise(n, b, o):
    with pytest.raises(ValueError):
        make_blocks(n, b, o)


def test_boundary_event_counted_once():
    blocks = make_blocks(100, 30, 5)
    center = 29
    seen_in = [b.block_id for b in blocks if b.context.start <= center < b.context.stop]
    assert len(seen_in) == 2  # iki bloğun bağlamında görünüyor
    counted = [b.block_id for b in blocks if owner_block(center, blocks) == b.block_id]
    assert counted == [0]


def test_owner_block_out_of_range():
    with pytest.raises(IndexError):
        owner_block(100, make_blocks(100, 30, 5))


def test_block_seeds_distinct_and_deterministic():
    seeds = [block_seed(42, i) for i in range(10)]
    assert len(set(seeds)) == 10
    assert seeds == [block_seed(42, i) for i in range(10)]
    assert block_seed(42, 0) != block_seed(43, 0)


def _sum_core(block: Block) -> float:
    rng = np.random.default_rng(block_seed(7, block.block_id))
    return float(np.sum(rng.normal(size=block.core.stop - block.core.start)))


def test_parallel_equals_sequential():
    blocks = make_blocks(1000, 100, 10)
    par = run_blocks(_sum_core, blocks, parallel=True, max_workers=2)
    seq = run_blocks(_sum_core, blocks, parallel=False)
    assert par == seq and len(seq) == 10


def test_memmap_roundtrip(tmp_path):
    p = str(tmp_path / "x.memmap")
    m = create_memmap(p, (4, 3))
    m[:] = np.arange(12.0).reshape(4, 3)
    m.flush()
    back = np.memmap(p, dtype=np.float64, mode="r", shape=(4, 3))
    assert m.dtype == np.float64 and back[3, 2] == 11.0
    del m, back
