"""57: Kepler serisini düzgün ızgaraya koyma ve 43c muayenesinin kutu geçişi bulması (sentetik, boşluklu)."""
import numpy as np


def test_izgara_ve_isaret():
    from gercek.periyodiklik_kepler import izgara
    kad = np.array([10, 11, 12, 15, 16])
    f = np.array([100.0, 99.0, 100.0, 101.0, 100.0])
    x = izgara([(kad, f)])
    assert x.size == 7 and x[3] == 0.0 and x[4] == 0.0       # 13, 14 boşluk
    assert x[1] > 0                                          # sönüm pozitif


def test_sentetik_gecis_bulunur():
    from gercek.periyodiklik_kepler import ara, izgara
    r = np.random.default_rng(1)
    n, P = 17000, 3.2 * 86400 / 1765.5
    kad = np.arange(n)
    kad = kad[(kad % 4400) < 4200]                            # çeyrek boşlukları
    f = 1e5 * (1 + 3e-4 * r.normal(size=kad.size))
    f[((kad / P) % 1) < 3.5 / 24 / 3.2] *= 1 - 5e-3          # %0.5 derinlik, 3.5 saat
    k = ara(izgara([(kad, f)]), tohum=3, n_z=20)
    assert k["karar"] == "periyodik" and k["birlestirme"] == "simetrik"
    assert any(abs(k["periyot_s"] / 86400 / (3.2 * h) - 1) < 0.01 for h in (1, 2, 0.5, 3, 1 / 3))
    assert k["korunum"] <= 1e-9
