"""47a: çok dönemli değişim — DL saçılma, basamak istatistiği, permütasyon p, biçim yarışı ("bilinmiyor" dahil), korunum,
RF dönem özelliği. Bağlı: cekirdek.zaman_degisim, moduller.rf.donem."""
import numpy as np


def test_dl_tau():
    from cekirdek.zaman_degisim import dl_tau2
    y = np.zeros(10)
    se = np.full(10, 0.1)
    assert dl_tau2(y, se) == 0.0                                    # saçılma yok
    rng = np.random.default_rng(0)
    y = rng.normal(0, np.sqrt(0.1 ** 2 + 0.3 ** 2), 4000)
    assert abs(np.sqrt(dl_tau2(y, np.full(4000, 0.1))) - 0.3) < 0.02


def test_basamak_istatistigi_ve_donem():
    from cekirdek.zaman_degisim import basamak
    y = np.r_[np.ones(8), np.zeros(12)]
    se = np.full(20, 0.1)
    S, c = basamak(y, se, 0.0)
    assert c == 8 and np.isclose(S, (1 / np.sqrt(0.01 / 8 + 0.01 / 12)) ** 2)
    assert basamak(np.r_[np.ones(2), np.zeros(18)], se, 0.0)[1] >= 3  # iki yanda ≥ 3 dönem


def test_permutasyon_p_ve_sifir_tekduze():
    from cekirdek.zaman_degisim import sina
    se = np.full(20, 0.1)
    r = sina(np.r_[np.full(10, 1.0), np.zeros(10)] + np.random.default_rng(1).normal(0, 0.1, 20), se,
             np.random.default_rng(2))
    assert r["p"] == 1 / 1000 and r["donem"] == 10
    ps = [sina(np.random.default_rng(10 + i).normal(0, 0.1, 20), se, np.random.default_rng(i), n_perm=199)["p"]
          for i in range(200)]
    assert 0.03 <= np.mean(np.array(ps) <= 0.05) <= 0.09            # sıfırda kabaca tekdüze


def test_bicim_siniflari_ve_korunum():
    from cekirdek.zaman_degisim import bicim
    se = np.full(20, 0.02)
    rng = np.random.default_rng(3)
    e = rng.normal(0, 0.02, 20)
    t = np.arange(20)
    ornek = {"kaybolan": np.r_[np.full(9, 0.2), np.zeros(11)] + e * (t < 9),
             "beliren": np.r_[np.zeros(9), np.full(11, 0.2)] + e * (t >= 9),
             "seviye": np.r_[np.full(9, 0.5), np.full(11, 0.8)] + e,
             "gecici": np.where((t >= 8) & (t < 12), 0.6, 0.3) + e,
             "suruklenme": 0.3 + 0.03 * t + e}
    for sinif, y in ornek.items():
        r = bicim(np.clip(y, 0, None) if sinif in ("kaybolan", "beliren") else y, se, 0.0,
                  doluluk=sinif in ("kaybolan", "beliren"))
        assert r["sinif"] == sinif, (sinif, r["sinif"])
        assert r["korunum"] <= 1e-9
    # hiçbir modele uymayan (zikzak) → bilinmiyor
    z = np.where(t % 2 == 0, 0.0, 1.0)
    assert bicim(z, se, 0.0, doluluk=False)["sinif"] == "bilinmiyor"


def test_rf_donem_ozelligi():
    from moduller.rf.donem import dosya_ozellik
    rng = np.random.default_rng(4)
    x = rng.normal(100, 5, (64, 16 * 1024)).astype(np.float32)
    for i in range(0, x.shape[1], 2048):
        x[16:32, i:i + 128] += 50                                    # 2. alt bantta sık parazit (%6)
    o = dosya_ozellik(x, alt=16, n_parca=16, kutu=64)
    assert o["doluluk"].shape == (4,) and o["seviye"].shape == (4,)
    assert o["doluluk"][1] > 0.01 and o["doluluk"][0] < 0.01
    assert np.all(o["doluluk_se"] >= 0)
    from moduller.rf.donem import donem_birlestir
    y, se = donem_birlestir([np.array([1.0]), np.array([3.0])], [np.array([1.0]), np.array([1.0])])
    assert np.isclose(y[0], 2.0) and np.isclose(se[0], np.sqrt(0.5))


def test_rf_donem_nicemleme_tabani():
    """48b: tam sayı medyanlar parçalar arasında aynıysa istatistik se 0 olur; niceleme=True 1 sayımlık tabanı koyar."""
    from moduller.rf.donem import dosya_ozellik
    rng = np.random.default_rng(1)
    x = np.clip(np.round(rng.normal(127, 3, (256, 16 * 64 * 4))), 0, 255).astype(np.uint8)
    o0 = dosya_ozellik(x, alt=16, n_parca=16, kutu=64)
    o1 = dosya_ozellik(x, alt=16, n_parca=16, kutu=64, niceleme=True)
    assert np.all(o0["seviye_se"] == 0)                       # nicemleme: medyanlar hep 127
    taban = np.sqrt(2 / 127.0 ** 2 / 12) / np.log(10)
    assert np.allclose(o1["seviye_se"], taban, rtol=1e-6)
    assert np.array_equal(o0["seviye"], o1["seviye"]) and np.array_equal(o0["doluluk_se"], o1["doluluk_se"])


def test_permutasyon_cozunurlugu_kurali():
    from cekirdek.zaman_degisim import perm_sayisi
    assert perm_sayisi(84, 0.10) == 9999
    assert perm_sayisi(5, 0.10) == 999
    assert perm_sayisi(2000, 0.10) == 99999


def test_oz_iliski_sinamasi_yuruyusu_bilinmiyora_atar():
    """48c: belirgin pozitif öz-ilişkili kalıntı → bilinmiyor; oz_rng=None eski davranış."""
    from cekirdek.zaman_degisim import bicim, oz_iliski_p
    rng = np.random.default_rng(3)
    E = 20
    se = np.full(E, 0.05)
    y = np.cumsum(rng.normal(0, 0.3, E))                       # güçlü yürüyüş
    b0 = bicim(y, se, 0.0, False)
    b1 = bicim(y, se, 0.0, False, oz_rng=np.random.default_rng(4))
    assert "oz_p" not in b0 and b1["oz_p"] < 0.05 and b1["sinif"] == "bilinmiyor"
    assert b1["model"] == b0["model"] and b1["korunum"] <= 1e-9


def test_oz_iliski_p_dogru_modelde_tekduze():
    from cekirdek.zaman_degisim import oz_iliski_p
    E = 20
    t = np.arange(E)
    X = np.c_[t < 8, t >= 8].astype(float)
    ps = []
    for i in range(300):
        r = np.random.default_rng(100 + i)
        y = np.where(t < 8, 0.0, 1.0) + r.normal(0, 0.1, E)
        ps.append(oz_iliski_p(y, np.full(E, 0.1), 0.0, X, np.random.default_rng(1000 + i), n=199))
    ps = np.array(ps)
    assert 0.02 <= np.mean(ps < 0.05) <= 0.09
