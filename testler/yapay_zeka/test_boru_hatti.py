"""Boru hattı kümesi testleri: dar parazit vektöründe dar parazit ayrıştırıcısının bileşeni eşleşir; kaldığı yerden devam."""
from yapay_zeka.boru_hatti import kume_oku, kume_uret, vektor_bilesenleri


def test_dar_parazit_vektorunde_eslesen_dar_parazit():
    rows = vektor_bilesenleri("rfi_dar", 0)
    es = [r for r in rows if r[5]]
    assert len(es) == 1 and es[0][2] == "dar_parazit" and es[0][4] > 0.5


def test_devam(tmp_path):
    yol = str(tmp_path / "b.csv")
    import yapay_zeka.boru_hatti as bh
    eski_s, eski_a = bh.SINIFLAR, bh.ACIK_SINIFLAR
    bh.SINIFLAR, bh.ACIK_SINIFLAR = ["rfi_genis"], ["k2_sebeke"]
    try:
        assert kume_uret(yol, 1, 1) == 2
        assert kume_uret(yol, 1, 1) == 0
    finally:
        bh.SINIFLAR, bh.ACIK_SINIFLAR = eski_s, eski_a
    assert {r["sinif"] for r in kume_oku(yol)} == {"rfi_genis", "k2_sebeke"}
