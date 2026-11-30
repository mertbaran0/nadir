"""Eşik altkümesi (betimleyici) saf işlevleri. Bağlı: gercek.esik_altkume."""
import numpy as np

from gercek import esik_altkume as E


def test_bulunan_esik_ve_tolerans():
    ileri = [{"dosya": "a", "t_s": 1.0, "puan": 0.9}, {"dosya": "a", "t_s": 5.0, "puan": 0.2}]
    liste = [{"dosya": "a", "t_s": 1.04}, {"dosya": "a", "t_s": 5.0}, {"dosya": "b", "t_s": 1.0}]
    assert E.bulunan(0.5, ileri, liste) == 1 and E.bulunan(0.1, ileri, liste) == 2


def test_altkume_esigi_saatte_bir():
    p = {k: np.array([float(k)]) for k in range(24)}          # her dünyada tek aday, puan = dünya no
    es = E.altkume_esikleri(p, saat_dunya=0.5, n=20, k=8)      # 8 dünya × 0.5 sa = 4 sa → 4 yanlış alarm izni
    assert len(es) == 20 and all(0 <= e <= 24 for e in es)
