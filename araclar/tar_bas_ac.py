"""Yarım indirilmiş bir .tar.gz'nin BAŞINDAKİ ilk düz dosyayı, eldeki kadarıyla çıkarır (büyük arşivi tümüyle indirmeden
ilk dosyanın başlığına ve birkaç saniyelik veriye bakmak için). Arşivdeki adlara güvenilmez: çıktı her zaman verilen sabit
ada yazılır, arşivdeki yol kullanılmaz; yalnız düz dosya (tür '0') çıkarılır. Python -I ile çalıştırılır.
Kullanım: python -I araclar/tar_bas_ac.py <kısmi.tar.gz> <çıktı_dosyası>. Bağlı: yalnız standart kitaplık.
"""
from __future__ import annotations

import sys
import zlib

BLOK = 512


def _ac(yol: str):
    """Kısmi gzip akışını parça parça açar; akış yarıda biterse sessizce durur."""
    d = zlib.decompressobj(31)
    with open(yol, "rb") as f:
        while True:
            ham = f.read(1 << 20)
            if not ham:
                return
            try:
                yield d.decompress(ham)
            except zlib.error:
                return


def cikar(kismi: str, cikti: str) -> list[dict]:
    """Baştaki üyeleri listeler; ilk düz dosyanın eldeki baytlarını `cikti`ya yazar."""
    tampon = b""
    akis = _ac(kismi)

    def oku(n: int) -> bytes:
        nonlocal tampon
        while len(tampon) < n:
            try:
                tampon += next(akis)
            except StopIteration:
                break
        veri, tampon = tampon[:n], tampon[n:]
        return veri

    uyeler = []
    while True:
        b = oku(BLOK)
        if len(b) < BLOK or b == b"\0" * BLOK:
            return uyeler
        ad = b[:100].split(b"\0", 1)[0].decode("utf-8", "replace")
        if b[124] & 0x80:   # GNU tar: 8 GB'tan büyük dosyada boyut ikili (base-256) yazılır
            boyut = int.from_bytes(b[125:136], "big")
        else:
            boyut = int(b[124:136].split(b"\0", 1)[0].strip() or b"0", 8)
        tur = b[156:157].decode("ascii", "replace")
        uye = {"ad": ad, "boyut": boyut, "tur": tur, "yazilan": 0}
        uyeler.append(uye)
        dolgu = (-boyut) % BLOK
        if tur in ("0", "\0") and boyut > 0:
            with open(cikti, "wb") as f:
                kalan = boyut
                while kalan > 0:
                    v = oku(min(kalan, 1 << 22))
                    if not v:
                        return uyeler          # kısmi arşiv burada bitti
                    f.write(v)
                    uye["yazilan"] += len(v)
                    kalan -= len(v)
            return uyeler                       # yalnız ilk düz dosya
        oku(boyut + dolgu)                      # dizin/uzantı başlıkları: atla


if __name__ == "__main__":
    for u in cikar(sys.argv[1], sys.argv[2]):
        print(u)
