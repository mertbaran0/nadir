"""Aday doğrulama testleri: tam çözünürlükte yeniden arama eklenen darbenin DM'ini bulur; alt bant tutarlılığı geniş bantlı
darbede çok alt bant, saf gürültüde az; ampirik boş dağılım p değeri doğru."""
import numpy as np
import pytest

from gercek.dogrulama import ampirik_p, altbant_tutarlilik, tam_cozunurluk
from moduller.rf.okuyucu import FilDosyasi
from sentetik.ayar import DarbeAyari, Olcek, VektorAyari
from sentetik.sigproc import fil_yaz, nicemle
from sentetik.uretec import uret


@pytest.fixture(scope="module")
def dosya(tmp_path_factory):
    o = Olcek("a", 64, 8.192e-05, 10.0, f_ust_mhz=1780.78125, f_alt_mhz=980.78125)
    s = uret(VektorAyari(o, 6, darbeler=(DarbeAyari("frb", 565.0, 0.002, 80.0, ilk_varis_s=4.0),)))
    u8, _ = nicemle(s.veri[0])
    u8[53:] = 0
    yol = str(tmp_path_factory.mktemp("d") / "d.fil")
    fil_yaz(yol, u8, {"nchans": 64, "nbits": 8, "nifs": 1, "tsamp": o.tsamp_s, "fch1": o.fch1_mhz,
                      "foff": o.foff_mhz, "tstart": 57644.0})
    return FilDosyasi(yol)


def test_tam_cozunurluk_dm_ve_zaman(dosya):
    r = tam_cozunurluk(dosya, t_s=4.001, dm=560.0, dm_yari=15.0)
    # kanal içi yayılma (DM 565, 12.5 MHz kanal: ~11–38 ms) etkin genişliği büyütür; DM çözünürlüğü ≈ w / (K·Δν⁻²)
    from sentetik.fizik import K_DM
    f = dosya.geometri.f[:53]
    dm_coz = r["w_s"] / (K_DM * (f.min() ** -2 - f.max() ** -2))
    assert abs(r["dm"] - 565.0) < max(2 * dm_coz, 1.0) and abs(r["t_s"] - 4.0) < r["w_s"] and r["snr"] > 12


def test_altbant_genis_bantli_darbe_ve_gurultu(dosya):
    r = tam_cozunurluk(dosya, t_s=4.001, dm=565.0, dm_yari=5.0)
    d = altbant_tutarlilik(dosya, t_s=r["t_s"], dm=r["dm"], w_s=r["w_s"])
    g = altbant_tutarlilik(dosya, t_s=8.0, dm=565.0, w_s=r["w_s"])  # darbe yok
    assert d["anlamli"] >= 3 and d["yayilim_w"] <= 1.5
    assert g["anlamli"] <= 1


def test_ampirik_p():
    bos = np.r_[np.full(90, 500.0), np.full(10, 565.0)]  # yanlışların %10'u pencerede
    p, beklenen = ampirik_p([565.0] * 6 + [500.0] * 4, bos, (560.0, 575.0))
    assert beklenen == pytest.approx(1.0)
    assert p == pytest.approx(sum(__import__("math").comb(10, i) * 0.1 ** i * 0.9 ** (10 - i) for i in range(6, 11)))


def test_ters_yonde_darbe_kaybolur(dosya):
    r = tam_cozunurluk(dosya, t_s=4.001, dm=565.0, dm_yari=5.0)
    t = tam_cozunurluk(dosya, t_s=4.001, dm=565.0, dm_yari=5.0, yon="ters")
    assert t["snr"] < 0.6 * r["snr"]


def test_svd_prizma_ile_dogrulama(dosya):
    """13. dal: yontem="svd_prizma" ile de darbe ve DM'i bulunur, alt bantlar anlamlı; ters yönde kaybolur."""
    r = tam_cozunurluk(dosya, t_s=4.001, dm=565.0, dm_yari=5.0, yontem="svd_prizma")
    from sentetik.fizik import K_DM
    f = dosya.geometri.f[:53]
    dm_coz = r["w_s"] / (K_DM * (f.min() ** -2 - f.max() ** -2))  # aynı DM çözünürlüğü toleransı (zdmf testindeki)
    assert r["snr"] > 10 and abs(r["dm"] - 565.0) < max(2 * dm_coz, 1.0)
    d = altbant_tutarlilik(dosya, t_s=r["t_s"], dm=r["dm"], w_s=r["w_s"], yontem="svd_prizma")
    assert d["anlamli"] >= 2
    t = tam_cozunurluk(dosya, t_s=4.001, dm=565.0, dm_yari=5.0, yon="ters", yontem="svd_prizma")
    assert t["snr"] < 0.6 * r["snr"]
