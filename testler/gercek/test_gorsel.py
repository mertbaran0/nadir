"""Görselleştirme testleri: saf numpy PNG yazıcı geçerli dosya üretir; dinamik tayf kesiti darbeyi dikey hizalar."""
import struct
import zlib

import numpy as np

from gercek.gorsel import gri_png, dinamik_tayf


def test_png_gecerli(tmp_path):
    img = np.linspace(0, 1, 30 * 20).reshape(20, 30)
    yol = tmp_path / "a.png"
    gri_png(str(yol), img)
    b = yol.read_bytes()
    assert b[:8] == b"\x89PNG\r\n\x1a\n"
    w, h = struct.unpack(">II", b[16:24])
    assert (w, h) == (30, 20)
    idat = b[b.index(b"IDAT") + 4:b.index(b"IEND") - 8]
    ham = zlib.decompress(idat)
    assert len(ham) == 20 * (30 + 1)


def test_dinamik_tayf_dedisperse_hizalar():
    from moduller.rf.modul import RFGeometri
    from gercek.kesit import EklenenDarbe, darbe_ekle
    geo = RFGeometri(655.36e-6, tuple(1774.53125 - 12.5 * np.arange(64)))
    m = np.ones(64, bool)
    z = darbe_ekle(np.zeros((64, 4000)), geo, m, EklenenDarbe(560.0, 1000, 0.003, 1450.0, 2000.0, 50.0))
    D, prof = dinamik_tayf(z, geo, m, 560.0, 1000, yarim=40)
    tepe = D.argmax(axis=1)
    assert np.all(np.abs(tepe - 40) <= 2) and prof.argmax() in range(38, 43)
