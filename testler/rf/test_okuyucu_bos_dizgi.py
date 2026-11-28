"""SIGPROC başlığında boş dizgi değeri (Breakthrough Listen GBT dosyaları: rawdatafile = ""): geçerli sayılmalı; alan adı
boş olamaz. Bağlı: moduller.rf.okuyucu."""
import struct

import pytest

from moduller.rf.okuyucu import baslik_oku


def _s(t):
    b = t.encode()
    return struct.pack("<i", len(b)) + b


def test_bos_deger_dizgisi(tmp_path):
    y = tmp_path / "a.fil"
    y.write_bytes(_s("HEADER_START") + _s("rawdatafile") + _s("") + _s("nbits") + struct.pack("<i", 8) + _s("HEADER_END"))
    h, n = baslik_oku(str(y))
    assert h == {"rawdatafile": "", "nbits": 8} and n == y.stat().st_size


def test_bos_alan_adi_hata(tmp_path):
    y = tmp_path / "b.fil"
    y.write_bytes(_s("HEADER_START") + _s("") + _s("HEADER_END"))
    with pytest.raises(ValueError):
        baslik_oku(str(y))


def test_signed_bir_bayt(tmp_path):
    y = tmp_path / "c.fil"
    y.write_bytes(_s("HEADER_START") + _s("signed") + struct.pack("<b", 1) + _s("nbits") + struct.pack("<i", 8) + _s("HEADER_END"))
    h, _ = baslik_oku(str(y))
    assert h == {"signed": 1, "nbits": 8}
