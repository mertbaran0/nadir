"""Bellek dostu kanal birleştirmeli okuma (73. dal hazırlığı): gercek.lovell.parca_indir, kanal_indir(d.parca(...)) ile aynı
sonucu verir (kat = 1'de birebir; kat > 1'de yuvarlama düzeyinde), dilim dilim okur. Bağlı: gercek.lovell, moduller.rf.okuyucu.
"""
import struct

import numpy as np

from gercek.lovell import kanal_indir, parca_indir
from moduller.rf.okuyucu import FilDosyasi


def _fil(yol, nkanal=64, nornek=5000, foff=-0.5, tohum=0):
    def s(t):
        b = t.encode()
        return struct.pack("<i", len(b)) + b
    bas = (s("HEADER_START") + s("nchans") + struct.pack("<i", nkanal) + s("nbits") + struct.pack("<i", 8)
           + s("nifs") + struct.pack("<i", 1) + s("tsamp") + struct.pack("<d", 3.5e-4) + s("fch1") + struct.pack("<d", 8000.0)
           + s("foff") + struct.pack("<d", foff) + s("tstart") + struct.pack("<d", 57991.0) + s("HEADER_END"))
    v = np.random.default_rng(tohum).integers(0, 256, (nornek, nkanal), dtype=np.uint8)
    with open(yol, "wb") as f:
        f.write(bas)
        v.tofile(f)
    return yol


def test_kat1_birebir(tmp_path):
    d = FilDosyasi(_fil(str(tmp_path / "a.fil")))
    assert np.array_equal(parca_indir(d, 100, 3000, 1), kanal_indir(d.parca(100, 3000).astype(np.float64), 1))


def test_kat4_ayni_ve_dilimli(tmp_path):
    d = FilDosyasi(_fil(str(tmp_path / "b.fil")))
    a = parca_indir(d, 7, 4321, 4, dilim=1000)
    b = kanal_indir(d.parca(7, 4321).astype(np.float64), 4)
    assert a.shape == b.shape == (16, 4321) and np.max(np.abs(a - b)) < 1e-12


def test_artan_frekans_ters(tmp_path):
    d = FilDosyasi(_fil(str(tmp_path / "c.fil"), foff=0.5))
    a = parca_indir(d, 0, 2000, 8, dilim=333)
    b = kanal_indir(d.parca(0, 2000).astype(np.float64), 8)
    assert np.max(np.abs(a - b)) < 1e-12


def test_dosya_sonu(tmp_path):
    d = FilDosyasi(_fil(str(tmp_path / "d.fil"), nornek=1200))
    a = parca_indir(d, 1000, 500, 2)
    assert a.shape == (32, 200)
