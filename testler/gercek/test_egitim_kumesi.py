"""Sınıflandırıcı veri kümesi testi (sentetik .fil + elle yazılmış tarama CSV'leri): etiketler, kaynaklar, katalog yok,
kaldığı yerden devam."""
import csv

import pytest

from gercek.egitim_kumesi import kume_oku, kume_uret
from sentetik.ayar import Olcek, VektorAyari
from sentetik.sigproc import fil_yaz, nicemle
from sentetik.uretec import uret


@pytest.fixture(scope="module")
def ortam(tmp_path_factory):
    k = tmp_path_factory.mktemp("ek")
    o = Olcek("a", 64, 8.192e-05, 30.0, f_ust_mhz=1780.78125, f_alt_mhz=980.78125)
    u8, _ = nicemle(uret(VektorAyari(o, 5)).veri[0])
    u8[53:] = 0
    yol = str(k / "puppi_57644_x.fil")
    fil_yaz(yol, u8, {"nchans": 64, "nbits": 8, "nifs": 1, "tsamp": o.tsamp_s, "fch1": o.fch1_mhz,
                      "foff": o.foff_mhz, "tstart": 57644.0})
    for yon in ("ileri", "ters"):
        with open(k / f"57644_zdmf_{yon}.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["parca", "t_s", "dm", "w_s", "snr"])
            w.writerow([0, 10.0, 560.0, 0.003, 7.0])
            w.writerow([0, 20.0, 451.0, 0.003, 9.0])  # DM sınırda → kural eler
    return yol, k


def test_kume(ortam):
    yol, k = ortam
    c = str(k / "kume.csv")
    n = kume_uret(yol, "57644", str(k), c, n_ekleme=3)
    assert n == 2 + 3
    r = kume_oku(c)
    kaynak = {x["kaynak"] for x in r}
    assert {"ters_aday", "ileri_aday"} <= kaynak
    assert all(x["sinif"] == {"ters_aday": "0", "ileri_aday": "-1", "ekleme": "1"}[x["kaynak"]] for x in r)
    assert kume_uret(yol, "57644", str(k), c, n_ekleme=3) == 0
