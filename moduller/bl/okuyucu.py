"""47b Breakthrough Listen .h5 okuyucu: bitshuffle + LZ4 sıkıştırmalı HDF5'i derlenmiş kod olmadan çözer (saf Python LZ4 blok
çözücü + numpy bitunshuffle; başlık ve parça adresleri pyfive ile). Neden: yerelde h5py/hdf5plugin DLL'lerini Windows
Uygulama Denetimi engelliyor. Bağlı: numpy, pyfive. Özgün dosya yalnız okunur.
"""
from __future__ import annotations

import struct

import numpy as np


def lz4_blok_coz(src: bytes, boy: int) -> bytes:
    """LZ4 blok biçimi (çerçevesiz) → boy baytlık çıktı."""
    dst = bytearray()
    i, n = 0, len(src)
    while i < n:
        tok = src[i]
        i += 1
        L = tok >> 4
        if L == 15:
            while True:
                e = src[i]
                i += 1
                L += e
                if e != 255:
                    break
        dst += src[i:i + L]
        i += L
        if i >= n:
            break
        ofs = src[i] | (src[i + 1] << 8)
        i += 2
        M = tok & 15
        if M == 15:
            while True:
                e = src[i]
                i += 1
                M += e
                if e != 255:
                    break
        M += 4
        bas = len(dst) - ofs
        if ofs >= M:
            dst += dst[bas:bas + M]
        else:                                   # örtüşen kopya: deseni tekrarla
            desen = bytes(dst[bas:])
            dst += (desen * (M // ofs + 1))[:M]
    if len(dst) != boy:
        raise ValueError(f"LZ4 boyu tutmadı: {len(dst)} != {boy}")
    return bytes(dst)


def bitunshuffle(buf: bytes, n: int, s: int) -> np.ndarray:
    """bitshuffle tersi: (8s, n/8) bit düzlemleri → (n, s) bayt."""
    a = np.frombuffer(buf, np.uint8).reshape(8 * s, n // 8)
    bits = np.unpackbits(a, axis=1, bitorder="little")              # (8s, n)
    return np.ascontiguousarray(np.packbits(bits.T, axis=1, bitorder="little"))   # (n, s)


def bshuf_coz(raw: bytes, s: int) -> bytes:
    """bitshuffle-HDF5 çerçevesi (LZ4): toplam boy (u64 BE), blok bayt (u32 BE), bloklar (u32 BE boy + LZ4)."""
    toplam, blok = struct.unpack(">QI", raw[:12])
    i, out = 12, bytearray()
    while len(out) + blok <= toplam:
        (c,) = struct.unpack(">I", raw[i:i + 4])
        out += bitunshuffle(lz4_blok_coz(raw[i + 4:i + 4 + c], blok), blok // s, s).tobytes()
        i += 4 + c
    kalan = toplam - len(out)                     # 8'in katı öğe kadarı sıkıştırılmış blok, artanı ham
    k8 = (kalan // s) // 8 * 8 * s
    if k8:
        (c,) = struct.unpack(">I", raw[i:i + 4])
        out += bitunshuffle(lz4_blok_coz(raw[i + 4:i + 4 + c], k8), k8 // s, s).tobytes()
        i += 4 + c
    out += raw[i:i + (kalan - k8)]
    return bytes(out)


def bl_oku(yol: str, kanal: slice | None = None) -> tuple[dict, np.ndarray]:
    """BL .h5 → (başlık, (zaman, kanal) float32). kanal: yalnız bu aralığı kapsayan parçalar çözülür."""
    import pyfive
    d = pyfive.File(yol)["data"]
    bas = {k: (v.decode() if isinstance(v, bytes) else (v.item() if hasattr(v, "item") else v))
           for k, v in d.attrs.items() if k != "DIMENSION_LABELS"}
    T, _, N = d.shape
    cz = d.chunks[2]
    k0, k1 = (0, N) if kanal is None else (kanal.start, kanal.stop)
    out = np.zeros((T, k1 - k0), np.float32)
    with open(yol, "rb") as f:
        for j in range(d.id.get_num_chunks()):
            info = d.id.get_chunk_info(j)
            t, _, c = info.chunk_offset
            if c + cz <= k0 or c >= k1:
                continue
            f.seek(info.byte_offset)
            v = np.frombuffer(bshuf_coz(f.read(info.size), 4), np.float32)
            a, b = max(c, k0), min(c + cz, k1)
            out[t, a - k0:b - k0] = v[a - c:b - c]
    return bas, out
