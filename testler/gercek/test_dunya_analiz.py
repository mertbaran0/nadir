"""Sıfır dünya analiz testleri (15. dal): maske aralıkları, kesin binom, FAR/q hesabı; uçtan uca: ayrılabilir sentetik
özelliklerle S3/S4 tutar, katalogda olmayan gerçekler küçük q alır, saf gürültü adayları almaz."""
import numpy as np
import pytest

from gercek.aday_ozellik import OZELLIKLER
from gercek.dunya_analiz import araliklar, binom_cift_yonlu, degerlendir, far_q, icinde, maskeli_sure
from gercek.katalog import Darbe


def test_araliklar_ve_sure():
    ar = araliklar([10.0, 11.0, 100.0, 0.5], sure_s=101.0, yari_s=2.0)
    assert ar == [(0.0, 2.5), (8.0, 13.0), (98.0, 101.0)]
    assert icinde(9.0, ar) and not icinde(50.0, ar)
    assert maskeli_sure(101.0, ar) == pytest.approx(101.0 - 2.5 - 5.0 - 3.0)


def test_binom():
    assert binom_cift_yonlu(5, 10, 0.5) == pytest.approx(1.0)
    assert binom_cift_yonlu(0, 10, 0.5) == pytest.approx(2 * 0.5 ** 10)
    assert binom_cift_yonlu(0, 0, 0.3) == 1.0


def test_far_q():
    arka = {"a": np.array([0.1, 0.2, 0.9]), "b": np.array([0.5])}
    far, q = far_q([("a", 0.95), ("a", 0.15), ("b", 0.6)], arka, {"a": 10.0, "b": 10.0}, t_gozlem_saat=2.0)
    assert far == pytest.approx([0.1, 0.3, 0.1])            # (k + 1) / T: k = 0, 2, 0
    # FDR: 0.1·2/2 = 0.1 (iki aday FAR ≤ 0.1), 0.3·2/3 = 0.2
    assert q == pytest.approx([0.1, 0.2, 0.1])
    far, q = far_q([], arka, {"a": 1.0}, 1.0)
    assert far.size == 0 and q.size == 0


def _satir(rng, gun, kaynak, yon, sinif, ort, t, snr=7.0):
    r = {"gun": gun, "kaynak": kaynak, "yon": yon, "sinif": str(sinif), "anahtar": "", "t_s": repr(float(t)),
         "dm": "565.0", "w_s": "0.003", "snr": repr(float(snr))}
    r.update({k: repr(float(v)) for k, v in zip(OZELLIKLER, rng.normal(ort, 1.0, len(OZELLIKLER)))})
    return r


def test_uctan_uca_sentetik():
    rng = np.random.default_rng(0)
    gunler, sure = ("57644", "57645"), 4000.0
    eski, dunya, kat = [], [], []
    for g in gunler:
        eski += [_satir(rng, g, "ters_aday", "", 0, 0.0, rng.uniform(5, sure - 5)) for _ in range(120)]
        eski += [_satir(rng, g, "ekleme", "", 1, 2.5, rng.uniform(5, sure - 5)) for _ in range(250)]
        eski += [_satir(rng, g, "ileri_aday", "", -1, 0.0, rng.uniform(5, sure - 5)) for _ in range(100)]
        gercek_t = np.linspace(100, sure - 100, 30)
        eski += [_satir(rng, g, "ileri_aday", "", -1, 2.5, t, snr=20.0 if i == 0 else 7.0) for i, t in enumerate(gercek_t)]
        kat += [Darbe(f"{g}_{i}", g, 0.0, float(t), 565.0, 8.0, 0) for i, t in enumerate(gercek_t[:25])]
        for k in range(1, 25):
            dunya += [_satir(rng, g, "dunya_aday", f"d{k}", 0, 0.0, rng.uniform(5, sure - 5)) for _ in range(100)]
        for k in range(1, 4):
            dunya += [_satir(rng, g, "dunya_aday", f"td{k}", 0, 0.0, rng.uniform(5, sure - 5)) for _ in range(100)]
        dunya += [_satir(rng, g, "ekleme", f"d{1 + i % 8}", 1, 2.5, rng.uniform(5, sure - 5)) for i in range(250)]
    s = degerlendir(dunya, eski, kat, {g: sure for g in gunler})
    assert s["maske"]["57644"]["aralik"] == 1 and s["maske"]["57644"]["saat"] == pytest.approx((sure - 4) / 3600)
    assert s["S3"]["karar"] == "TUTTU" and s["S4"]["karar"] == "TUTTU"
    assert s["H7"]["yeni"] >= 45 and s["H7"]["eski_ters_esigi"] >= 45       # 50 katalog darbesinin çoğu
    assert s["H9"]["ileri_dunya_ort"] < 3.0                                # zaman oku etkisi yok: nominale yakın
    h8 = s["H8"]
    assert h8["iddia"] and 6 <= h8["q005"] <= 12                           # 10 katalog dışı gerçek
    gercek_disi = {(g, round(float(t), 2)) for g in gunler for t in np.linspace(100, sure - 100, 30)[25:]}
    ilk = {(a["gun"], round(a["t_s"], 2)) for a in h8["adaylar"] if a["q"] <= 0.05}
    assert ilk <= gercek_disi


def test_s2_karar_ve_ek1():
    from gercek.dunya_analiz import ek1_sizinti, s2_karar
    sayim = {"ters": {"6.0": 328, "8.0": 4}, "x1": {"6.0": 391, "8.0": 9}, "x2": {"6.0": 392, "8.0": 9},
             "y1": {"6.0": 330, "8.0": 3}, "y2": {"6.0": 340, "8.0": 5}}
    a = s2_karar(sayim, ["x1", "x2"])
    assert a["oran"] > 1.18 and a["karar"] == "TUTMADI"
    b = s2_karar(sayim, ["y1", "y2"])
    assert 0.85 <= b["oran"] <= 1.18 and b["karar"] == "TUTTU" and b["td_8_top"] == 8
    e = ek1_sizinti({15: {"n": 40, "sizinti": 30, "en_buyuk": 9.0}}, {8: {"n": 40, "sizinti": 1, "en_buyuk": 6.1},
                                                                     15: {"n": 40, "sizinti": 2, "en_buyuk": 6.3}})
    assert e["T1"] and e["S1p"] and e["S1p_sayi"] == 3
    assert not ek1_sizinti({15: {"n": 40, "sizinti": 5, "en_buyuk": 6.0}}, {})["T1"]
