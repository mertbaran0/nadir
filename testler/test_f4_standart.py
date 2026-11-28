"""F4 (70. dal): dışarıdan maskeli değerlendirme sarmalayıcısı, 40. dalın motor sonucunu (sınama 24/24, eşik 0.712, K2 3/8)
birebir üretir; McNemar sayımı. Veri yoksa atlanır. Bağlı: gercek.f4_standart.
"""
import os

import numpy as np
import pytest

from gercek import f4_standart as F

VERI_VAR = pytest.mark.skipif(not os.path.exists(os.path.join(os.path.dirname(__file__), "..", "data", "lovell", "ag",
                                                              "puanlar_lovell_s2.npz")), reason="Lovell puanları yok")


def test_mcnemar():
    a = np.array([1, 1, 0, 1, 0], bool)
    b = np.array([1, 0, 1, 0, 0], bool)
    ym, yf, p = F.mcnemar_iki_yonlu(a, b)
    assert (ym, yf) == (2, 1) and p == 1.0


@VERI_VAR
def test_motor_tabani_40_dal():
    t = F.motor_taban()["sinama"]
    assert (t["bulunan"], t["n"], t["B_ustu"], t["C_ustu"]) == (24, 24, 3, 8)
    assert abs(t["esik"] - 0.7119570970535279) < 1e-12


F4_VAR = pytest.mark.skipif(not os.path.exists(os.path.join(os.path.dirname(__file__), "..", "data", "f4", "f4b.csv")),
                            reason="F4 Colab çıktısı yok")


@VERI_VAR
@F4_VAR
def test_matlab_girdisi_tutarli(tmp_path):
    """MATLAB girdisi: her hat için satırlar ve beklenen; beklenen, degerlendir() ile aynı sayıları taşır."""
    yol = F.matlab_girdisi(str(tmp_path))
    bek = np.loadtxt(os.path.join(yol, "beklenen_py.csv"), delimiter=",")
    assert bek.shape == (3, 6)                     # motor, F4a, F4b × (eşik, bulunan, B_ustu, C_ustu, yalnız_motor, yalnız_std)
    assert tuple(bek[:, 1].astype(int)) == (24, 17, 13)
    for ad in ("motor", "f4a", "f4b"):
        x = np.loadtxt(os.path.join(yol, f"{ad}.csv"), delimiter=",")
        assert x.shape[1] == 7 and set(np.unique(x[:, 0])) <= {1, 2, 3}
    liste = np.loadtxt(os.path.join(yol, "liste.csv"), delimiter=",")
    assert liste.shape == (24, 2)


HAM_VAR = pytest.mark.skipif(not os.path.exists(os.path.join(os.path.dirname(__file__), "..", "data", "lovell", "acik",
                                                             "lovell_000.fil")), reason="ham Lovell verisi yok")


@HAM_VAR
def test_sureler_dosyasi_ham_veriyle_ayni():
    """Pakette ham veri yok: dosya süreleri data/f4/sureler.json'dan okunur (hakem raporu 4, B10); ham veriyle birebir."""
    import json
    from moduller.rf.okuyucu import FilDosyasi
    from gercek.lovell_deney import dosyalar
    kayit = json.load(open(F.SURELER, encoding="utf-8"))
    assert {e["ad"]: FilDosyasi(e["tam"]).sure_s for e in dosyalar()} == kayit


def test_ortak_ham_veri_yoksa_sureler_dosyasi(monkeypatch):
    import json
    if not os.path.exists(F.SURELER):
        pytest.skip("sureler.json yok")
    from gercek import lovell_deney
    gercek = lovell_deney.dosyalar
    monkeypatch.setattr(lovell_deney, "dosyalar", lambda: [dict(e, tam=e["tam"] + ".yok") for e in gercek()])
    sureler, liste, _ = F._ortak()
    assert sureler == json.load(open(F.SURELER, encoding="utf-8")) and len(liste["sinama"]) == 24
