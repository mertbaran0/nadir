"""47b BL okuyucu testleri: saf Python LZ4 blok çözücü, bitunshuffle, bitshuffle-HDF5 çerçevesi (dosya gerekmez)."""
import struct

import numpy as np

from moduller.bl.okuyucu import bitunshuffle, bshuf_coz, lz4_blok_coz


def _bitshuffle(x: np.ndarray) -> bytes:
    """Test için ileri dönüşüm (bitshuffle tanımı): satır = bayt·8 + bit (LSB önce), sütun = öğe."""
    n, s = x.shape[0], x.dtype.itemsize
    b = np.unpackbits(x.view(np.uint8).reshape(n, s), axis=1, bitorder="little")   # (n, 8s)
    return np.packbits(b.T, axis=1, bitorder="little").tobytes()


def test_lz4_literal_ve_eslesme():
    assert lz4_blok_coz(bytes([0x30]) + b"abc", 3) == b"abc"
    blok = bytes([0x22]) + b"ab" + bytes([2, 0]) + bytes([0x10]) + b"c"     # ab + (ofs 2, boy 6) + c
    assert lz4_blok_coz(blok, 9) == b"ababababc"


def test_lz4_uzun_literal_ve_uzun_eslesme():
    lit = bytes(range(20))
    blok = bytes([0xF0, 5]) + lit
    assert lz4_blok_coz(blok, 20) == lit
    blok = bytes([0x1F]) + b"z" + bytes([1, 0, 10]) + bytes([0x10]) + b"!"   # z + 29×z + !
    assert lz4_blok_coz(blok, 31) == b"z" * 30 + b"!"


def test_bitunshuffle_ters():
    x = np.random.default_rng(0).normal(0, 1e9, 2048).astype(np.float32)
    assert np.array_equal(bitunshuffle(_bitshuffle(x), 2048, 4).view(np.float32).ravel(), x)


def test_bshuf_cerceve_sikistirmasiz_lz4():
    """Çerçeve: 8 B toplam boyut + 4 B blok boyutu (BE), blok başına 4 B sıkıştırılmış boy + LZ4. Literal-yalnız LZ4."""
    x = np.random.default_rng(1).normal(0, 1, 4096).astype(np.float32)
    out = struct.pack(">QI", x.nbytes, 8192)
    for i in range(0, 4096, 2048):
        sh = _bitshuffle(x[i:i + 2048])
        lz = bytes([0xF0]) + bytes([255] * ((len(sh) - 15) // 255)) + bytes([(len(sh) - 15) % 255]) + sh
        out += struct.pack(">I", len(lz)) + lz
    assert np.array_equal(np.frombuffer(bshuf_coz(out, 4), np.float32), x)
