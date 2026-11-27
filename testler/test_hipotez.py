"""Ayırıcı tanı motoru testleri (6c): Bayes güncellemesi; en bilgili test önce seçilir; maliyet hesaba katılır;
yanlışlama (sonsal < 1e-3) eler; Occam cezası tesaduf gerektiren hipotezi düşürür; BİLİNMİYOR hep yarışır; durma kuralı."""
import numpy as np
import pytest

from cekirdek.hipotez import BILINMIYOR, AyiriciTani, Hipotez, Test


def _kur():
    H = [Hipotez("A", 0.5), Hipotez("B", 0.5)]
    T = [Test("ayirici", 1.0, ("e", "h"), {"A": {"e": 0.99, "h": 0.01}, "B": {"e": 0.01, "h": 0.99}}),
         Test("bos", 1.0, ("e", "h"), {"A": {"e": 0.5, "h": 0.5}, "B": {"e": 0.5, "h": 0.5}})]
    return H, T


def test_bilinmiyor_her_zaman_var_ve_normalize():
    H, T = _kur()
    a = AyiriciTani(H, T, bilinmiyor_onsel=0.1)
    p = a.sonsal()
    assert BILINMIYOR in p and abs(sum(p.values()) - 1) < 1e-12 and p[BILINMIYOR] == pytest.approx(0.1)


def test_en_bilgili_test_secilir_ve_guncellenir():
    H, T = _kur()
    a = AyiriciTani(H, T, bilinmiyor_onsel=0.0)
    assert a.siradaki().ad == "ayirici"
    a.uygula("ayirici", "e")
    assert a.sonsal()["A"] == pytest.approx(0.99)


def test_maliyet_hesaba_katilir():
    H, _ = _kur()
    T = [Test("pahali_iyi", 100.0, ("e", "h"), {"A": {"e": 0.99, "h": 0.01}, "B": {"e": 0.01, "h": 0.99}}),
         Test("ucuz_orta", 1.0, ("e", "h"), {"A": {"e": 0.8, "h": 0.2}, "B": {"e": 0.2, "h": 0.8}})]
    assert AyiriciTani(H, T, 0.0).siradaki().ad == "ucuz_orta"


def test_yanlislama_ve_occam():
    H = [Hipotez("gercek", 0.5), Hipotez("kalinti", 0.5, tesaduf=1)]
    T = [Test("sinir", 1.0, ("e", "h"), {"gercek": {"e": 1e-5, "h": 1 - 1e-5}, "kalinti": {"e": 0.95, "h": 0.05}})]
    a = AyiriciTani(H, T, 0.0)
    assert a.sonsal()["kalinti"] == pytest.approx(0.5 * 0.1 / (0.5 + 0.05))    # Occam: ×0.1
    a.uygula("sinir", "e")
    assert "gercek" in a.elenenler() and max(a.sonsal(), key=a.sonsal().get) == "kalinti"


def test_calistir_durur_ve_rapor():
    H, T = _kur()
    sonuc = {"ayirici": "h", "bos": "e"}
    r = AyiriciTani(H, T, 0.05).calistir(lambda t: sonuc[t])
    assert r["karar"] == "B" and r["yapilan"][0]["test"] == "ayirici" and len(r["yapilan"]) >= 1
    assert r["sonsal"]["B"] >= 0.9 and "kalanlar" in r
