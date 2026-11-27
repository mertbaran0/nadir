"""47c ışık eğrisi dönem modülü testleri: sönüm doluluğu, merkez doluluğu, korunum (yapay akı; dosya gerekmez)."""
import numpy as np

from moduller.isik.donem import ceyrek_doluluk, normalize


def test_normalize_korunum():
    F = np.random.default_rng(0).normal(1000, 3, 500)
    f, med, kor = normalize(F)
    assert abs(np.median(f)) < 1e-12 and kor <= 1e-9
    assert np.allclose((f + 1) * med, F)


def test_gurultude_sonum_yok():
    f = np.random.default_rng(1).normal(0, 1e-3, 4000)
    d, se = ceyrek_doluluk(f, yon="asagi")
    assert d < 0.002 and se >= 0


def test_sonum_yakalanir_yukari_yakalanmaz():
    rng = np.random.default_rng(2)
    f = rng.normal(0, 1e-3, 4000)
    f[1000:1080] -= 0.05          # 80 kadanslık derin sönüm
    d, _ = ceyrek_doluluk(f, yon="asagi")
    assert abs(d - 80 / 4000) < 0.003
    g = rng.normal(0, 1e-3, 4000)
    g[1000:1080] += 0.05          # parlama: aşağı yön saymaz
    assert ceyrek_doluluk(g, yon="asagi")[0] < 0.002
    assert ceyrek_doluluk(g, yon="iki")[0] > 0.015


def test_parca_ortalamasi_ve_se():
    f = np.zeros(1600)
    f[:100] = -1.0                # yalnız ilk parça: oran 1, diğerleri 0 (MAD 0 → z tanımsız, 0 sayılır)
    rng = np.random.default_rng(3)
    f = f + rng.normal(0, 1e-3, 1600)
    d, se = ceyrek_doluluk(f, yon="asagi", n_parca=16)
    assert abs(d - 1 / 16) < 1e-9
    assert abs(se - np.std([1] + [0] * 15, ddof=1) / 4) < 1e-9


def test_ceyrek_sayim():
    from moduller.isik.donem import ceyrek_sayim
    rng = np.random.default_rng(7)
    f = rng.normal(0, 1e-3, 4000)
    f[100:160] -= 0.05
    k, n = ceyrek_sayim(f)
    assert n == 4000 and k == 60
