"""49. dal: sayım verisinde tek/iki dönemlik olay (leave-one-out beta-binom) testleri."""
import numpy as np
from scipy.stats import binom

from cekirdek.olay import bb_moment, bb_sf, bb_uret, bloklar, olay_O, sina_olay


def test_bb_moment_binomda_rho_sifir():
    rng = np.random.default_rng(0)
    n = np.full(40, 5000)
    k = rng.binomial(n, 0.002)
    p, rho = bb_moment(k, n)
    assert abs(p - 0.002) < 3e-4 and rho < 2e-4


def test_bb_moment_asiri_dagilim():
    rng = np.random.default_rng(1)
    n = np.full(400, 3000)
    k = bb_uret(n, 0.01, 0.002, rng)
    p, rho = bb_moment(k, n)
    assert abs(p - 0.01) < 1e-3 and 0.001 < rho < 0.003


def test_bb_sf_rho_sifirda_binom():
    assert abs(bb_sf(12, 3000, 0.002, 0.0) - binom.sf(11, 3000, 0.002)) < 1e-12
    assert bb_sf(0, 100, 0.01, 0.001) == 1.0


def test_bloklar():
    b = bloklar(5)
    assert (0, 1) in b and (4, 1) in b and (3, 2) in b and (4, 2) not in b and len(b) == 9


def test_olay_yeri_ve_korunum():
    rng = np.random.default_rng(2)
    n = rng.integers(1000, 4800, 18)
    k = rng.binomial(n, 5e-4)
    k[6] += int(0.02 * n[6])
    o = olay_O(k, n)
    assert o["blok"][0] <= 6 < o["blok"][0] + o["blok"][1] and o["O"] > 10
    assert o["korunum"] <= 1e-9


def test_sina_olay_saptar_ve_isaretler():
    rng = np.random.default_rng(3)
    n = rng.integers(1000, 4800, 18)
    k = rng.binomial(n, 5e-4)
    for e in (2, 9, 15):
        k[e] += int(0.02 * n[e])
    s = sina_olay(k, n, np.random.default_rng(4), n_boot=199)
    assert s["p"] <= 0.01
    assert {2, 9, 15} <= set(np.flatnonzero(s["isaret"]))


def test_sina_olay_sifirda_p_gecerli():
    rng = np.random.default_rng(5)
    n = rng.integers(1000, 4800, 18)
    k = rng.binomial(n, 5e-4)
    s = sina_olay(k, n, np.random.default_rng(6), n_boot=199)
    assert 0 < s["p"] <= 1 and s["p"] > 0.01


def test_bb_sf_kucuk_kuyruk_dogru():
    """scipy betabinom.sf ≈ 8.5e-12 tabanına takılıyordu; log-toplam kuyruğu küçük değerleri doğru verir."""
    from scipy.special import gammaln, logsumexp
    p, rho, n = 3e-4, 9e-5, 3000
    a, b = p * (1 - rho) / rho, (1 - p) * (1 - rho) / rho
    for k in (5, 20, 40, 80):
        j = np.arange(k, n + 1)
        lp = (gammaln(n + 1) - gammaln(j + 1) - gammaln(n - j + 1) + gammaln(j + a) + gammaln(n - j + b)
              - gammaln(n + a + b) - gammaln(a) - gammaln(b) + gammaln(a + b))
        assert abs(np.log(bb_sf(k, n, p, rho)) - logsumexp(lp)) < 1e-9
    assert abs(np.log(bb_sf(30, 3000, 1e-3, 0.0)) - np.log(binom.sf(29, 3000, 1e-3))) < 1e-6


def test_sina_olay_ref_esik_referansi_siki_kirpmadan():
    """49b: önyükleme referansı 1e-6 eşikli kırpmadan kalan dönemlerden; None eski (0.01/E) davranışı verir."""
    from cekirdek.olay import bb_moment, kirp
    rng = np.random.default_rng(7)
    n = rng.integers(1000, 4800, 18)
    k = bb_uret(n, 1e-3, 3e-4, rng)
    k[4] += int(0.03 * n[4])
    s = sina_olay(k, n, np.random.default_rng(8), n_boot=19, ref_esik=1e-6)
    T6 = kirp(k, n, esik=1e-6)
    assert T6[4] and (s["p0"], s["rho0"]) == bb_moment(k[~T6], n[~T6])
    s0 = sina_olay(k, n, np.random.default_rng(8), n_boot=19, ref_esik=None)
    T = s0["kirpilan"]
    assert (s0["p0"], s0["rho0"]) == bb_moment(k[~T], n[~T])


def test_sina_olay_ref_esik_olayi_hala_saptar():
    rng = np.random.default_rng(3)
    n = rng.integers(1000, 4800, 18)
    k = rng.binomial(n, 5e-4)
    for e in (2, 9, 15):
        k[e] += int(0.02 * n[e])
    s = sina_olay(k, n, np.random.default_rng(4), n_boot=199, ref_esik=1e-6)
    assert s["p"] <= 0.01 and {2, 9, 15} <= set(np.flatnonzero(s["isaret"]))
