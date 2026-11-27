"""Bağımsız liste karşılaştırması testleri (16. dal): turşu (pickle) dosyası ÇALIŞTIRILMADAN okunur; kaba kayma bulunur;
doğrusal hizalama sapmayı ve kaymayı geri verir; H_yeni ve aday eşleşmeleri doğru sayılır; kaydırma kontrolü rastlantıyı ölçer."""
import pickle
import struct

import numpy as np
import pytest

from gercek.bagimsiz_liste import (eslesme_say, hizala, kaba_kayma, karsilastir, kaydirma_kontrolu, toa_mjd_oku)


def _tursu(mjd):
    """Gerçek dosyanın işlem düzenini taklit eder: önce uzun bir bytearray (BurstNr), sonra satır başına jd1, jd2
    (8 baytlık bytearray) ve önbellekteki mjd (8 baytlık bytes)."""
    govde = [bytearray(struct.pack("<%dq" % len(mjd), *range(len(mjd))))]
    for m in mjd:
        jd1 = float(np.floor(m)) + 2400000.5
        jd2 = m - np.floor(m)
        govde += [bytearray(struct.pack("<d", jd1)), bytearray(struct.pack("<d", jd2)), struct.pack("<d", m)]
    return pickle.dumps(govde, protocol=5)


def test_toa_okuma_calistirmadan(tmp_path):
    mjd = [57644.41234567, 57645.5, 57364.123]
    yol = tmp_path / "t.pkl"
    yol.write_bytes(_tursu(mjd))
    assert toa_mjd_oku(str(yol)) == pytest.approx(mjd, abs=1e-9)


def test_toa_okuma_kotu_dosyada_hata(tmp_path):
    class Kotu:  # açılırsa kod çalıştıran nesne: ayrıştırıcı onu çalıştırmamalı, yalnız sayı bulamayıp hata vermeli
        def __reduce__(self):
            return (print, ("CALISTI",))
    yol = tmp_path / "k.pkl"
    yol.write_bytes(pickle.dumps([Kotu()], protocol=5))
    with pytest.raises(ValueError):
        toa_mjd_oku(str(yol))


def _veri(tohum=0):
    rng = np.random.default_rng(tohum)
    tH = np.sort(rng.uniform(50, 5900, 60))                    # H listesi (kendi zamanında)
    a, b = 123.456, 1.0 - 8e-5
    ortak = tH[:45]
    tA = np.sort(np.r_[a + b * ortak + rng.normal(0, 0.002, 45), rng.uniform(50, 5900, 30)])  # A: 45 ortak + 30 yalnız A
    return tH, tA, a, b


def test_kaba_kayma_ve_hizalama():
    tH, tA, a, b = _veri()
    assert abs(kaba_kayma(tA, tH) - a) < 1.5
    h = hizala(tA, tH)
    assert abs(h["a"] - a) < 0.02 and abs(h["b"] - b) < 2e-5
    assert h["n_cift"] >= 40 and h["mad_s"] < 0.01 and h["gecerli"]


def test_hizalama_ortak_yoksa_gecersiz():
    rng = np.random.default_rng(1)
    h = hizala(np.sort(rng.uniform(0, 6000, 40)), np.sort(rng.uniform(0, 6000, 40)))
    assert not h["gecerli"]


def test_karsilastir_ve_kaydirma():
    tH, tA, a, b = _veri(2)
    h = hizala(tA, tH)
    tH2 = h["a"] + h["b"] * tH                                    # H, A'nın zaman ekseninde
    yeni = tH2[45:]                                               # A'da olmayan 15 H darbesi
    aday = np.r_[yeni[:6] + 0.004, [333.3, 4444.4, 1234.5]]       # 6'sı H_yeni ile çakışan 9 aday
    s = karsilastir(tA, tH, aday, sure_s=6000.0)
    assert s["n_H"] == 60 and s["n_ortak"] == 45 and s["n_H_yeni"] == 15
    assert s["N"] == 6 and s["mu0"] < 0.3 and s["karar"] == "TEYİT"
    assert eslesme_say(np.array([1.0, 2.0]), np.array([1.04, 5.0])) == 1
    assert kaydirma_kontrolu(aday, yeni, 6000.0)["ortalama"] < 0.3
    az = karsilastir(tA, np.r_[tH[:45], tH[45:48]], aday, sure_s=6000.0)
    assert az["n_H_yeni"] == 3 and az["karar"] == "SONUÇSUZ"


def test_kesif_genis_tolerans():
    """Zaman tanımları ±0.15 s saçılıyorsa ön kayıtlı ölçüt tutmaz; keşif sürümü geniş toleransla ortakları bulur."""
    from gercek.bagimsiz_liste import kesif
    rng = np.random.default_rng(7)
    tH = np.sort(rng.uniform(50, 5900, 60))
    a, b = -42.0, 1.0 - 1e-4
    tA = np.sort(np.r_[a + b * tH[:45] + rng.uniform(-0.15, 0.15, 45), rng.uniform(50, 5900, 20)])
    assert not hizala(tA, tH)["gecerli"]
    yeni = a + b * tH[45:]
    aday = np.r_[yeni[:5] + 0.2, [777.7, 2222.2]]
    s = kesif(tA, tH, aday, 6000.0, aday_q=[0.01] * 5 + [0.5, 0.5], ek_hedef=np.r_[yeni[:9], [10.0]])
    assert s["gecerli"] and abs(s["b"] - b) < 5e-5 and s["n_ortak"] == 45 and s["n_H_yeni"] == 15
    assert s["N"] == 5 and s["N_q005"] == 5 and s["mu0"] < 0.5 and s["H_yeni_ek_hedefte"] == 9
