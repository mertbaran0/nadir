"""Veri kümesi testleri: etiketler doğru kaynaktan, aynı tohum aynı örnek, kaldığı yerden devam."""
import numpy as np

from yapay_zeka.veri_kumesi import ACIK_SINIFLAR, SINIFLAR, kume_adi, kume_oku, kume_uret, ornek, ornek_ayari


def test_her_sinif_yalniz_kendi_katmanini_acar():
    for s in SINIFLAR + ACIK_SINIFLAR:
        ayar, katman, eta = ornek_ayari(s, 3)
        assert eta == 0.0 or 0.05 <= eta <= 0.5
        acik = {"darbe": bool(ayar.darbeler), "parazit_k1": bool(ayar.k1), "parazit_k2": bool(ayar.k2),
                "kirmizi": ayar.kirmizi is not None, "kazanc": ayar.kazanc is not None}
        assert {k for k, v in acik.items() if v} == set(katman), s


def test_ayni_tohum_ayni_ornek_farkli_tohum_farkli():
    a, _ = ornek("rfi_dar", 7)
    b, _ = ornek("rfi_dar", 7)
    c, _ = ornek("rfi_dar", 8)
    assert np.array_equal(a, b) and not np.array_equal(a, c)


def test_acik_kume_egitimde_yok():
    assert kume_adi("k2_radar", 0) == "acik"
    assert {kume_adi("pulsar", t) for t in range(5)} == {"egitim", "dogrulama", "sinav"}


def test_kaldigi_yerden_devam(tmp_path):
    yol = str(tmp_path / "o.csv")
    assert kume_uret(yol, 1, 1) == len(SINIFLAR) + len(ACIK_SINIFLAR)
    assert kume_uret(yol, 1, 1) == 0
    assert kume_uret(yol, 2, 1) == len(SINIFLAR)
    d = kume_oku(yol)
    assert d["X"].shape == (2 * len(SINIFLAR) + len(ACIK_SINIFLAR), 16) and np.all(np.isfinite(d["X"]))


def test_gurultusuz_ornekler_var():
    etalar = [ornek_ayari("rfi_dar", t)[2] for t in range(40)]
    assert 5 < sum(e == 0.0 for e in etalar) < 35
