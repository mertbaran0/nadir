"""Parçalı SIGPROC okuyucu testleri: genişletilmiş başlık alanları, yalnız başlık okuma, parça = tüm dosyanın dilimi,
frekans sırası, desteklenmeyen biçimler. Bağlı: moduller.rf.okuyucu, sentetik.sigproc."""
import struct

import numpy as np
import pytest

from moduller.rf.okuyucu import FilDosyasi, baslik_oku
from sentetik.sigproc import fil_oku, fil_yaz


def _str(b, s):
    e = s.encode("ascii")
    b += struct.pack("<i", len(e)) + e
    return b


def _yaz(yol, veri_u8, foff=-12.5, nbits=8, ekstra=True, bilinmeyen=False):
    b = _str(b"", "HEADER_START")
    alanlar = [("rawdatafile", "s", "x.fits"), ("source_name", "s", "C0531+33"), ("data_type", "i", 1),
               ("nchans", "i", veri_u8.shape[0]), ("fch1", "d", 1774.53125), ("foff", "d", foff), ("nbits", "i", nbits),
               ("nbeams", "i", 1), ("ibeam", "i", 1), ("nifs", "i", 1), ("tsamp", "d", 8.192e-05),
               ("tstart", "d", 57644.40771990741), ("telescope_id", "i", 6), ("machine_id", "i", 9),
               ("src_raj", "d", 53158.6), ("src_dej", "d", 330849.6), ("az_start", "d", 210.27), ("za_start", "d", 17.5)]
    if not ekstra:
        alanlar = [a for a in alanlar if a[0] not in ("rawdatafile", "nbeams", "ibeam", "az_start", "za_start")]
    if bilinmeyen:
        alanlar.append(("garip_alan", "i", 3))
    for ad, t, v in alanlar:
        b = _str(b, ad)
        b = _str(b, v) if t == "s" else b + struct.pack("<" + t, v)
    b = _str(b, "HEADER_END")
    with open(yol, "wb") as f:
        f.write(b + np.ascontiguousarray(veri_u8.T).tobytes())
    return len(b)


@pytest.fixture
def veri():
    return np.random.default_rng(0).integers(0, 256, (8, 1000)).astype(np.uint8)


def test_genisletilmis_baslik(tmp_path, veri):
    yol = str(tmp_path / "a.fil")
    n = _yaz(yol, veri)
    h, bayt = baslik_oku(yol)
    assert bayt == n and h["rawdatafile"] == "x.fits" and h["nbeams"] == 1 and h["za_start"] == 17.5


def test_parca_tum_dosyanin_dilimi(tmp_path, veri):
    yol = str(tmp_path / "b.fil")
    _yaz(yol, veri, ekstra=False)
    _, tum = fil_oku(yol)
    d = FilDosyasi(yol)
    assert d.n_ornek == 1000 and d.n_kanal == 8
    assert np.array_equal(d.parca(123, 300), tum[:, 123:423].astype(np.float64))
    assert d.parca(900, 500).shape == (8, 100)  # sonda kırpılır


def test_frekans_sirasi_azalan(tmp_path, veri):
    yol = str(tmp_path / "c.fil")
    _yaz(yol, veri, foff=+12.5)
    d = FilDosyasi(yol)
    assert np.all(np.diff(d.geometri.f) < 0)
    assert np.array_equal(d.parca(0, 10), veri[::-1, :10].astype(np.float64))
    assert d.geometri.tsamp_s == pytest.approx(8.192e-05)


def test_desteklenmeyen(tmp_path, veri):
    yol = str(tmp_path / "d.fil")
    _yaz(yol, veri, nbits=16)
    with pytest.raises(ValueError, match="nbits"):
        FilDosyasi(yol)
    _yaz(yol, veri, bilinmeyen=True)
    with pytest.raises(ValueError, match="garip_alan"):
        baslik_oku(yol)


def test_sentetik_yazici_ile_uyumlu(tmp_path, veri):
    from sentetik.sigproc import TIPLER  # noqa: F401
    yol = str(tmp_path / "e.fil")
    fil_yaz(yol, veri, {"nchans": 8, "nbits": 8, "nifs": 1, "tsamp": 1e-3, "fch1": 1500.0, "foff": -1.0, "tstart": 0.0})
    assert np.array_equal(FilDosyasi(yol).parca(0, 1000), veri.astype(np.float64))
