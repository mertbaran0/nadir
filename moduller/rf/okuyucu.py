"""Büyük SIGPROC .fil dosyaları için parçalı okuyucu: yalnız başlığı okur, veriyi bellek eşlemesiyle (memmap) parça parça
verir — 4–5 GB'lık gerçek gözlemler belleğe tümüyle alınmaz. Gerçek dosyalardaki ek başlık alanlarını (rawdatafile,
nbeams, ibeam, az_start, za_start …) tanır; bilinmeyen alanda tahmin etmez, hata verir. Bağlı: moduller.rf.modul (geometri).
"""
from __future__ import annotations

import os
import struct

import numpy as np

TIPLER = {
    "telescope_id": "i", "machine_id": "i", "data_type": "i", "nbits": "i", "nchans": "i", "nifs": "i",
    "nbeams": "i", "ibeam": "i", "barycentric": "i", "pulsarcentric": "i", "nsamples": "i", "nbins": "i",
    "signed": "b",
    "source_name": "s", "rawdatafile": "s",
    "src_raj": "d", "src_dej": "d", "tstart": "d", "tsamp": "d", "fch1": "d", "foff": "d",
    "az_start": "d", "za_start": "d", "refdm": "d", "period": "d", "fchannel": "d",
}
EN_BUYUK_BASLIK = 1 << 16


def baslik_oku(yol: str) -> tuple[dict, int]:
    """(başlık, başlık bayt uzunluğu). Yalnız dosyanın başı okunur."""
    with open(yol, "rb") as f:
        raw = f.read(EN_BUYUK_BASLIK)
    pos = 0

    def oku_str(bos_olabilir: bool = False) -> str:
        """Alan adı boş olamaz; dizgi DEĞERİ boş olabilir (Breakthrough Listen: rawdatafile = "")."""
        nonlocal pos
        (n,) = struct.unpack_from("<i", raw, pos)
        if not (0 if bos_olabilir else 1) <= n < 256:
            raise ValueError(f"geçersiz SIGPROC dizgi uzunluğu {n} (konum {pos})")
        pos += 4
        s = raw[pos:pos + n].decode("ascii")
        pos += n
        return s

    if oku_str() != "HEADER_START":
        raise ValueError("SIGPROC başlığı yok")
    h: dict = {}
    while True:
        ad = oku_str()
        if ad == "HEADER_END":
            return h, pos
        tip = TIPLER.get(ad)
        if tip is None:
            raise ValueError(f"bilinmeyen başlık alanı: {ad}")
        if tip == "s":
            h[ad] = oku_str(bos_olabilir=True)
        elif tip == "b":
            (h[ad],) = struct.unpack_from("<b", raw, pos)
            pos += 1
        elif tip == "i":
            (h[ad],) = struct.unpack_from("<i", raw, pos)
            pos += 4
        else:
            (h[ad],) = struct.unpack_from("<d", raw, pos)
            pos += 8


class FilDosyasi:
    """8 bit, tek IF filterbank. parca(bas, n) → (kanal, örnek) float64; kanal 0 = en yüksek frekans."""

    def __init__(self, yol: str):
        from moduller.rf.modul import RFGeometri
        self.yol = yol
        self.baslik, self.baslik_bayt = baslik_oku(yol)
        h = self.baslik
        if h.get("nbits") != 8 or h.get("nifs", 1) != 1:
            raise ValueError(f"desteklenmeyen .fil: nbits={h.get('nbits')}, nifs={h.get('nifs')} (yalnız 8 bit, 1 IF)")
        self.n_kanal = int(h["nchans"])
        veri_bayt = os.path.getsize(yol) - self.baslik_bayt
        if veri_bayt % self.n_kanal:
            raise ValueError("veri boyutu kanal sayısının katı değil")
        self.n_ornek = veri_bayt // self.n_kanal
        self.ters = h["foff"] > 0
        f = h["fch1"] + h["foff"] * np.arange(self.n_kanal)
        self.geometri = RFGeometri(float(h["tsamp"]), tuple((f[::-1] if self.ters else f).tolist()))
        self._mm = np.memmap(yol, dtype=np.uint8, mode="r", offset=self.baslik_bayt, shape=(self.n_ornek, self.n_kanal))

    @property
    def sure_s(self) -> float:
        return self.n_ornek * self.geometri.tsamp_s

    def parca(self, bas: int, n: int) -> np.ndarray:
        bas = max(int(bas), 0)
        son = min(bas + int(n), self.n_ornek)
        x = np.asarray(self._mm[bas:son], dtype=np.float64).T
        return x[::-1].copy() if self.ters else np.ascontiguousarray(x)
