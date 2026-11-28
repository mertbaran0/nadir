"""Katalog denetimi (araclar/lovell_tstart.py): arşivdeki bağlantı üyeleri (boyut 0) gerçek dosyanın süresini ezmemeli
(hakem raporu 4, Ö1). Bağlı: araclar.lovell_tstart."""
import io
import struct
import tarfile

from araclar import lovell_tstart as L


def _baslik(tstart, tsamp=1e-3, nchans=4):
    def s(t):
        b = t.encode()
        return struct.pack("<i", len(b)) + b
    return (s("HEADER_START") + s("tstart") + struct.pack("<d", tstart) + s("tsamp") + struct.pack("<d", tsamp)
            + s("nchans") + struct.pack("<i", nchans) + s("nbits") + struct.pack("<i", 8) + s("HEADER_END"))


def test_baglanti_uyesi_sureyi_ezmez(tmp_path):
    yol = tmp_path / "a.tar"
    veri = _baslik(57781.0) + bytes(4 * 1000)            # 1000 örnek × 1 ms = 1 s
    with tarfile.open(yol, "w") as t:
        m = tarfile.TarInfo("d/57781_x_000010.fil")
        m.size = len(veri)
        t.addfile(m, io.BytesIO(veri))
        b = tarfile.TarInfo("d/57781_x_000010.fil")      # kendine işaret eden sabit bağlantı, boyut 0
        b.type, b.linkname = tarfile.LNKTYPE, "d/57781_x_000010.fil"
        t.addfile(b)
    d = L.dosya_sureleri(str(yol))
    assert list(d) == ["57781_x_000010.fil"]
    assert abs(d["57781_x_000010.fil"][1] - 1.0) < 1e-9
