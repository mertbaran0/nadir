"""SIGPROC filterbank (.fil) 8 bit yazıcı ve bağımsız okuyucu: rakip araçlar (IQRM, PulsarX, Heimdall) aynı veriyi
okuyabilsin diye. 8 bit nicemleme KAYIPLIDIR; kesilen örneklerin maskesi ayrıca kaydedilir.
Bağlı: numpy, struct; sentetik.ayar, sentetik.fizik (hüzme konumu).
"""
from __future__ import annotations

import struct

import numpy as np

from sentetik.ayar import VektorAyari
from sentetik.fizik import huzme_konumlari

TIPLER = {
    "telescope_id": "i", "machine_id": "i", "data_type": "i", "nbits": "i", "nchans": "i", "nifs": "i",
    "source_name": "s",
    "src_raj": "d", "src_dej": "d", "tstart": "d", "tsamp": "d", "fch1": "d", "foff": "d",
}
TEMEL_RA_DERECE = 82.994583   # 05:31:58.70 (yalnız biçim için sahte bir gök konumu)
TEMEL_DEC_DERECE = 33.147917  # +33:08:52.5


def nicemle(veri2d: np.ndarray, ortalama: float = 128.0, sigma: float = 16.0) -> tuple[np.ndarray, np.ndarray]:
    q = np.rint(ortalama + sigma * np.asarray(veri2d, dtype=np.float64))
    maske = (q < 0) | (q > 255)
    return np.clip(q, 0, 255).astype(np.uint8), maske


def _yaz_str(f, s: str) -> None:
    b = s.encode("ascii")
    f.write(struct.pack("<i", len(b)))
    f.write(b)


def fil_yaz(yol: str, veri_u8: np.ndarray, baslik: dict) -> None:
    if veri_u8.dtype != np.uint8 or veri_u8.ndim != 2:
        raise ValueError("veri (n_kanal, n_ornek) uint8 olmalı")
    if baslik["nchans"] != veri_u8.shape[0]:
        raise ValueError("başlıktaki nchans veriyle uyuşmuyor")
    with open(yol, "wb") as f:
        _yaz_str(f, "HEADER_START")
        for ad, deger in baslik.items():
            tip = TIPLER[ad]
            _yaz_str(f, ad)
            if tip == "s":
                _yaz_str(f, str(deger))
            elif tip == "i":
                f.write(struct.pack("<i", int(deger)))
            else:
                f.write(struct.pack("<d", float(deger)))
        _yaz_str(f, "HEADER_END")
        f.write(np.ascontiguousarray(veri_u8.T).tobytes())  # zaman-ana: her örnek için tüm kanallar


def fil_oku(yol: str) -> tuple[dict, np.ndarray]:
    with open(yol, "rb") as f:
        raw = f.read()
    pos = 0

    def oku_str() -> str:
        nonlocal pos
        (n,) = struct.unpack_from("<i", raw, pos)
        pos += 4
        s = raw[pos:pos + n].decode("ascii")
        pos += n
        return s

    if oku_str() != "HEADER_START":
        raise ValueError("SIGPROC başlığı yok")
    baslik: dict = {}
    while True:
        ad = oku_str()
        if ad == "HEADER_END":
            break
        tip = TIPLER.get(ad)
        if tip is None:
            raise ValueError(f"bilinmeyen başlık alanı: {ad}")
        if tip == "s":
            baslik[ad] = oku_str()
        elif tip == "i":
            (baslik[ad],) = struct.unpack_from("<i", raw, pos)
            pos += 4
        else:
            (baslik[ad],) = struct.unpack_from("<d", raw, pos)
            pos += 8
    nc = baslik["nchans"]
    veri = np.frombuffer(raw, dtype=np.uint8, offset=pos)
    if veri.size % nc:
        raise ValueError("veri boyutu kanal sayısının katı değil")
    return baslik, veri.reshape(-1, nc).T.copy()


def _sigproc_aci(derece: float, saat: bool) -> float:
    """Dereceyi SIGPROC'un hhmmss.s (RA) ya da ddmmss.s (Dec) sayı biçimine çevirir."""
    x = derece / 15.0 if saat else derece
    isaret = -1.0 if x < 0 else 1.0
    x = abs(x)
    a = int(x)
    b = int((x - a) * 60)
    c = ((x - a) * 60 - b) * 60
    return isaret * (a * 10000 + b * 100 + c)


def baslik_olustur(ayar: VektorAyari, huzme: int, tstart_mjd: float = 60000.0) -> dict:
    o = ayar.olcek
    dx, dy = huzme_konumlari(ayar.huzme.n, ayar.huzme.aralik_derece)[huzme]
    dec = TEMEL_DEC_DERECE + dy
    ra = TEMEL_RA_DERECE + dx / np.cos(np.deg2rad(dec))
    return {
        "telescope_id": 0, "machine_id": 0, "data_type": 1, "source_name": f"SENTETIK_H{huzme}",
        "src_raj": _sigproc_aci(ra, True), "src_dej": _sigproc_aci(dec, False), "tstart": tstart_mjd,
        "tsamp": o.tsamp_s, "nbits": 8, "fch1": o.fch1_mhz, "foff": o.foff_mhz, "nchans": o.n_kanal, "nifs": 1,
    }
