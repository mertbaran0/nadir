"""Rapor üreticisi: CSV'den yöntem × DM özet tablosu ve SVG grafik.
Bağlı: kiyas.rapor.
"""
import csv

from kiyas.kosu import ALANLAR
from kiyas.rapor import ozet_tablo, rapor_yaz


def _csv(tmp_path):
    p = tmp_path / "s.csv"
    with open(p, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=ALANLAR)
        w.writeheader()
        for dm, snr in ((20.0, 5.0), (300.0, 30.0)):
            for i in range(2):
                w.writerow({"kimlik": f"dm{dm:g}_w8ms_snr42.4_p00", "dm": dm, "w_ms": 8.0, "snr_istenen": 42.4,
                            "parazit": "00", "yontem": "zdmf", "darbe": i, "snr_ref": 30.0, "snr": snr,
                            "sure_s": 0.1, "kalan_parazit": 3})
    return p


def test_summary(tmp_path):
    t = ozet_tablo(str(_csv(tmp_path)))
    assert t[("zdmf", 8.0, 20.0)]["fp"] == 0.0 and t[("zdmf", 8.0, 300.0)]["fp"] == 1.0
    assert t[("zdmf", 8.0, 300.0)]["dogru_geri_kazanim"] == 1.0


def test_report_files(tmp_path):
    md = rapor_yaz(str(_csv(tmp_path)), str(tmp_path / "rapor"), "deneme")
    icerik = open(md, encoding="utf-8").read()
    assert "zdmf" in icerik and "| DM |" in icerik
    assert any(p.suffix == ".svg" for p in (tmp_path / "rapor").iterdir())
