"""46a: kovalarda FDR — havuzlanmış konformal p, Benjamini–Hochberg, kova kuralı (kalibrasyon yoksa K1/K2 yok).
Bağlı: cekirdek.kova_fdr."""
import numpy as np


def test_normalle_ve_havuz_p():
    from cekirdek.kova_fdr import havuz_p, normalle
    bos = np.array([1.0, 2.0, 3.0, 4.0, 5.0])
    z, zb = normalle(6.0, bos)
    assert np.isclose(np.median(zb), 0.0) and z > zb.max()
    assert havuz_p(1000.0, np.arange(99.0)) == 1 / 100                          # hepsinden büyük
    assert havuz_p(-1.0, np.arange(99.0)) == 1.0
    assert havuz_p(50.0, np.arange(100.0)) == (1 + 50) / 101                    # eşitler sayılır (≥)


def test_bh():
    from cekirdek.kova_fdr import bh
    p = np.array([0.001, 0.008, 0.039, 0.041, 0.042, 0.06, 0.074, 0.205, 0.212, 0.216])
    r = bh(p, 0.05)
    assert r.tolist() == [True, True] + [False] * 8                             # Benjamini–Hochberg 1995 örneği
    assert bh(np.array([0.5, 0.9]), 0.1).tolist() == [False, False]
    assert bh(np.array([]), 0.1).size == 0


def test_kova_kurali():
    from cekirdek.kova_fdr import kova
    from cekirdek.kovalar import Bucket
    assert kova(True, True, True, "gecerli") is Bucket.K1
    assert kova(True, False, True, "gecerli") is Bucket.K2
    assert kova(False, True, True, "gecerli") is Bucket.K3
    assert kova(False, True, False, "gecerli") is Bucket.K4
    assert kova(True, True, True, "yok") is Bucket.K3                           # kalibrasyon yoksa terfi yok
    assert kova(True, False, False, "yok") is Bucket.K4


def test_havuzlu_sifirda_tekduze():
    """Bölgeler farklı ölçekli ama aynı biçimli sıfır dağılımına sahipse havuzlanmış p tekdüze olmalı."""
    from cekirdek.kova_fdr import bolge_pleri
    rng = np.random.default_rng(0)
    bolgeler = []
    for _ in range(40):
        s, m = rng.uniform(1, 50), rng.uniform(0, 100)
        bolgeler.append([(float(m + s * rng.gumbel()), m + s * rng.gumbel(size=80)) for _ in range(4)])
    p, _ = bolge_pleri(bolgeler)
    assert p.shape == (40,) and np.all(p <= 1.0)
    from scipy.stats import kstest
    assert kstest(np.array(p), "uniform").pvalue > 0.01 or np.mean(p <= 0.05) <= 0.1
