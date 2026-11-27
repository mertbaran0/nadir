"""47b ON/OFF dizisi modülü testleri: bant ölçüsü, işaretli z (çekirdekle aynı), havuzlanmış p, sınıf."""
import numpy as np

from cekirdek.zaman_degisim import _basamak_coklu, dl_tau2
from moduller.bl.cadence import ATAMALAR, GERCEK, bant_olcu, etiket_z, havuz_p, sinifla


def test_bant_olcu_ton_yakalanir_ve_korunum():
    rng = np.random.default_rng(0)
    X = rng.chisquare(4, (16, 4096)).astype(np.float32)
    y0, _, kor = bant_olcu(X)
    assert len(y0) == 7 and kor <= 1e-9
    X2 = X.copy()
    for t in range(16):
        X2[t, 1500 + t] += 200          # sürüklenen ton: bant 2 (1024–2047) ve 1 (512–1535)
    y1, _, _ = bant_olcu(X2)
    assert y1[2] > y0[2] + 50 and y1[1] > y0[1] + 50 and abs(y1[5] - y0[5]) < 1e-9


def test_atamalar():
    assert len(ATAMALAR) == 18 and GERCEK == (0, 2, 4)
    assert all(a != (0, 2, 4) and a != (1, 3, 5) for a in ATAMALAR)


def test_etiket_z_cekirdekle_ayni():
    rng = np.random.default_rng(1)
    Y, SE = rng.normal(0, 1, (50, 6)), rng.uniform(0.1, 0.5, (50, 6))
    z = etiket_z(Y, SE, GERCEK)
    sira = [0, 2, 4, 1, 3, 5]
    for b in range(50):
        t2 = dl_tau2(Y[b], SE[b])
        S, c = _basamak_coklu(Y[b, sira][None], SE[b, sira][None], t2)
        assert c[0] == 3 and abs(z[b] ** 2 - S[0]) < 1e-9
    Y[0] = [5, 0, 5, 0, 5, 0]
    assert etiket_z(Y[:1], SE[:1], GERCEK)[0] > 0


def test_havuz_p_ve_sinif():
    z0 = np.arange(99, dtype=float)
    p = havuz_p(np.array([1000.0, -1.0, 50.0]), z0)
    assert p[0] == 1 / 100 and p[1] == 1.0 and abs(p[2] - 50 / 100) < 1e-12
    Y = np.array([[5, 1, 6, 2, 7, 1], [5, 9, 6, 2, 7, 1]], float)
    assert sinifla(Y, GERCEK) == ["hedefe_bagli", "bilinmiyor"]
