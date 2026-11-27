"""Katalog ayrıştırma testleri: küçük örnek dosyada alanlar ve bileşen birleştirme; gerçek katalog varsa 133 = 56 + 77."""
import os

import pytest

from gercek.katalog import KATALOG_YOLU, katalog_oku

ORNEK = (",a,cand_id,comp_num,bidx\n"
         "0,1,cand_tstart_57644.407719907409_tcand_61.2631000_dm_565.30000_snr_8.12529,1,B1\n"
         "1,1,cand_tstart_57644.407719907409_tcand_127.5000000_dm_568.56200_snr_8.73822,1,B3.1\n"
         "2,1,cand_tstart_57644.407719907409_tcand_127.5000000_dm_568.56200_snr_8.73822,2,B3.2\n"
         "3,1,cand_tstart_57645.409861111111_tcand_10.0000000_dm_560.00000_snr_20.00000,1,B57\n")


def test_ornek(tmp_path):
    y = tmp_path / "k.csv"
    y.write_text(ORNEK, encoding="utf-8")
    d = katalog_oku(str(y))
    assert [b.kimlik for b in d] == ["B1", "B3", "B57"]
    b3 = d[1]
    assert b3.gun == "57644" and b3.t_s == 127.5 and b3.dm == 568.562 and b3.snr == pytest.approx(8.73822)
    assert b3.bilesen == 2 and b3.tstart_mjd == pytest.approx(57644.407719907409)


def test_bozuk_cand_id_hata(tmp_path):
    y = tmp_path / "k.csv"
    y.write_text(",cand_id,bidx\n0,garip,B1\n", encoding="utf-8")
    with pytest.raises(ValueError, match="cand_id"):
        katalog_oku(str(y))


@pytest.mark.skipif(not os.path.isfile(KATALOG_YOLU), reason="gerçek katalog indirilmemiş")
def test_gercek_katalog_133():
    d = katalog_oku(KATALOG_YOLU)
    assert len(d) == 133
    assert sum(b.gun == "57644" for b in d) == 56 and sum(b.gun == "57645" for b in d) == 77
