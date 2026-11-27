"""Değerlendirme testleri: AUROC tanımı, karar kuralı, boru hattı kıyasında provenance'ın yanılttığı durum."""
import numpy as np
import pytest

from cekirdek.ogrenme import LojistikRegresyon, MahalanobisAcikKume, Standartlastirici
from cekirdek.puanlayici import UNKNOWN
from moduller.rf.ozellikler import OZELLIK_ADLARI
from yapay_zeka.degerlendir import auroc, boru_hatti_kiyasi, karar


def test_auroc():
    assert auroc([2, 3], [0, 1]) == 1.0
    assert auroc([0, 1], [2, 3]) == 0.0
    assert auroc([1, 1], [1, 1]) == 0.5
    assert auroc([1, 3], [2]) == pytest.approx(0.5)


def test_karar_bilinmiyor_baskin():
    P = np.array([[0.9, 0.1], [0.6, 0.4]])
    assert karar(P, np.array([0.0, 0.8]), ["a", "b"]).tolist() == ["a", UNKNOWN]


def test_boru_hatti_yaniltici_provenance():
    # özellik uzayında tek darbe sınıfı x0 = +5, dar parazit x0 = −5; bileşen "dar_parazit"ten geldi ama verisi darbe gibi
    rng = np.random.default_rng(0)
    d = len(OZELLIK_ADLARI)
    y = rng.integers(0, 2, 400)
    X = rng.normal(0, 1, (400, d))
    X[:, 0] += np.where(y == 1, 5, -5)
    s = Standartlastirici().uydur(X)
    Z = s.donustur(X)
    paket = {"siniflar": ["rfi_dar", "frb_tek_darbe"], "olcek": s, "model": LojistikRegresyon(2).egit(Z, y),
             "sicaklik": 1.0, "acik_kume": MahalanobisAcikKume().uydur(Z, y, Z, y)}
    x = np.zeros(d)
    x[0] = 5.0
    satir = {"sinif": "frb_tek_darbe", "tohum": "0", "ayristirici": "dar_parazit", "dm": "", "korelasyon": "0.9",
             "eslesen": "True", **{a: repr(float(v)) for a, v in zip(OZELLIK_ADLARI, x)}}
    sonuc = boru_hatti_kiyasi(paket, [satir])
    assert sonuc["kural"]["frb_tek_darbe"]["dogru"] == 0.0
    assert sonuc["ogrenen"]["frb_tek_darbe"]["dogru"] == 1.0
    assert sonuc["yaniltici"] == {"n": 1, "kural": 0, "ogrenen": 1}
