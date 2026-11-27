"""SIGPROC testleri: 8 bit nicemleme ve kesme maskesi, yaz → bağımsız oku gidiş-dönüşü, zaman-ana bayt düzeni,
ayarlardan başlık.
Bağlı: sentetik.sigproc.
"""
import numpy as np
import pytest

from sentetik.ayar import HuzmeAyari, Olcek, VektorAyari
from sentetik.sigproc import baslik_olustur, fil_oku, fil_yaz, nicemle


def _baslik(nc):
    return {"telescope_id": 0, "machine_id": 0, "data_type": 1, "source_name": "SENTETIK",
            "src_raj": 123456.7, "src_dej": -123456.7, "tstart": 60000.5, "tsamp": 1.024e-3,
            "nbits": 8, "fch1": 1669.375, "foff": -1.25, "nchans": nc, "nifs": 1}


def test_quantize_scale_and_clip_mask():
    u, m = nicemle(np.array([[0.0, 1.0, 10.0, -10.0]]))
    assert u.dtype == np.uint8 and u.tolist() == [[128, 144, 255, 0]]
    assert m.tolist() == [[False, False, True, True]]


def test_roundtrip_bytes_and_header(tmp_path):
    for nc, ns in [(3, 7), (64, 1000)]:
        u = np.random.default_rng(0).integers(0, 256, (nc, ns), dtype=np.uint8)
        h = _baslik(nc)
        p = str(tmp_path / f"x{nc}.fil")
        fil_yaz(p, u, h)
        h2, u2 = fil_oku(p)
        assert np.array_equal(u, u2) and h2 == h


def test_time_major_layout(tmp_path):
    u = np.arange(12, dtype=np.uint8).reshape(3, 4)
    p = str(tmp_path / "t.fil")
    fil_yaz(p, u, _baslik(3))
    raw = open(p, "rb").read()
    assert raw[-12:] == u.T.tobytes() and raw[-12:-9] == bytes(u[:, 0])


def test_header_from_settings():
    a = VektorAyari(Olcek("t", 64, 1.024e-3, 10.0), 1, huzme=HuzmeAyari(n=3))
    h = baslik_olustur(a, huzme=1)
    assert h["nchans"] == 64 and h["nbits"] == 8 and h["foff"] < 0
    assert h["fch1"] == pytest.approx(a.olcek.fch1_mhz) and h["tsamp"] == 1.024e-3
    assert h != baslik_olustur(a, huzme=0)  # hüzme konumu farklı
