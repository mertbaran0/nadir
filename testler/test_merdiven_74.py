"""74. dal: fiziksel boş (negatif DM = zaman tersi ileri veri) ve merdiven kapıları için saf işlevler.
Bağlı: gercek.merdiven_74."""
import os

import numpy as np

from gercek import merdiven_74 as M


def test_fiziksel_bos_ortusme():
    sureler = {"a": 1800.0}
    ar = {"a": [(100.0, 104.0)]}
    T = [{"dosya": "a", "rol": "T", "t_s": float(t), "puan": 9.0} for t in (10, 20, 30)]       # 3 aşım / 8 × 0.4989 sa
    R = [{"dosya": "a", "rol": "R", "t_s": 102.0, "puan": 50.0},                                 # maskeli
         {"dosya": "a", "rol": "R", "t_s": 500.0, "puan": 5.0}]                                  # eşik altı
    o = M.fiziksel_bos(R + T, 8.0, sureler, ar, n_T=8)
    assert o["R_ustu"] == 0 and o["T_ustu"] == 3 and o["karar"] == "TUTTU"
    R2 = [{"dosya": "a", "rol": "R", "t_s": float(t), "puan": 9.0} for t in range(200, 1400, 100)]   # 12 aşım / 0.5 sa
    assert M.fiziksel_bos(R2 + T, 8.0, sureler, ar, n_T=8)["karar"] == "TUTMADI"


def test_mcnemar_kapisi():
    a = np.array([True] * 10 + [False] * 14)
    b = np.array([True] * 18 + [False] * 6)
    k = M.kapi(a, b)                          # b, a'dan 8 fazla, hiç kaybı yok
    assert k["yalniz_yeni"] == 8 and k["yalniz_eski"] == 0 and k["P_tek"] < 0.01 and k["karar"] == "TUTTU"
    assert M.kapi(b, a)["karar"] == "TUTMADI"


def test_matlab_girdisi_tutarli(tmp_path):
    """MATLAB girdisi: yedi yöntem dosyası, beklenen değerler a_sonuc.json ile aynı, çiftler M1–M4 sırasında."""
    import pytest
    from gercek import merdiven_74 as m
    if not os.path.isfile(os.path.join(m.CIKTI, "s74_H.csv")):
        pytest.skip("74. dal Colab çıktısı yok")
    hedef = m.matlab_girdisi(str(tmp_path))
    bek = np.loadtxt(os.path.join(hedef, "beklenen_py.csv"), delimiter=",")
    cift = np.loadtxt(os.path.join(hedef, "ciftler.csv"), delimiter=",")
    assert bek.shape == (7, 5) and cift.shape == (4, 5)
    for ad in m.YONTEM_ML:
        assert os.path.isfile(os.path.join(hedef, f"{ad}.csv"))
    a = m.a_kismi()
    assert [int(x) for x in bek[:, 1]] == [a["yontem"][k]["bulunan"] for k in m.YONTEM_ML]
    assert [int(x) for x in cift[:, 2]] == [a[g]["yalniz_yeni"] for g in ("M1", "M2", "M3", "M4")]


def test_negatif_dm_zamani_ileriye_cevrilir(monkeypatch, tmp_path):
    """Hakem raporu 5, Bulgu 3: R (zaman ters) adaylarının zamanı maskeden önce ileri zamana çevrilmeli."""
    from gercek import lovell_ag
    monkeypatch.setattr(lovell_ag, "R_ileri_zamanlar", lambda d, t, w: np.asarray(t) + 100.0)
    R = [{"dosya": "a.fil", "t_s": 1.0, "w_s": 0.01}, {"dosya": "b.fil", "t_s": 2.0, "w_s": 0.01}]
    out = M.R_ileriye(R, onbellek=str(tmp_path / "R_ileri.json"))
    assert [r["t_s"] for r in out] == [101.0, 102.0] and [r["t_ham"] for r in out] == [1.0, 2.0]
    monkeypatch.setattr(lovell_ag, "R_ileri_zamanlar", lambda d, t, w: (_ for _ in ()).throw(FileNotFoundError()))
    assert [r["t_s"] for r in M.R_ileriye(R, onbellek=str(tmp_path / "R_ileri.json"))] == [101.0, 102.0]   # önbellekten


def test_siniflandiricisiz_adayli_sayim():
    from gercek.merdiven_sonradan import adayli
    ad = {"a": [(10.0, 0.06)], "b": [(5.0, 0.06)]}
    assert adayli([("a", 10.05), ("a", 11.0), ("b", 5.0), ("c", 1.0)], ad) == 2
