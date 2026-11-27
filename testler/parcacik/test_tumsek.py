"""Parçacık tümsek araması testleri (17. dal): kütle formülü; düz zeminde Gauss tümsek doğru kütlede bulunur ve doğru
PDG adıyla eşleşir; tablo dışı tümsek BİLİNMİYOR olur; saf Poisson zeminde eşik üstü tümsek nadirdir; olay karıştırma
gerçek kütle ilişkisini yok eder ama olay sayısını korur."""
import numpy as np
import pytest

from moduller.parcacik import tumsek as T


def test_kutle_formulu():
    # durgun kütlesi 3.1 GeV olan parçacık iki müona, zıt yönlere 1.55 GeV ile bozunur (müon kütlesi ihmal)
    p = 1.55
    assert T.kutle(p, 0.0, 0.0, p, p, 0.0, 0.0, -p) == pytest.approx(3.1)
    # hareket eden sistemde de değişmez
    assert T.kutle(5.0, 3.0, 0.0, 4.0, 5.0, -3.0, 0.0, 4.0) == pytest.approx(6.0)


def _zemin_spektrum(rng, olcek=200.0):
    m = np.exp(T.MERKEZ)
    mu = olcek * (m / 3.0) ** -1.2 + 2.0
    return rng.poisson(mu).astype(float), mu


def _ekle(n, m0, sigma_ln, adet, rng):
    lnm = rng.normal(np.log(m0), sigma_ln, adet)
    return n + np.histogram(lnm, bins=T.KENAR)[0]


def test_tumsek_bulunur_ve_eslesir():
    rng = np.random.default_rng(0)
    n, _ = _zemin_spektrum(rng)
    n = _ekle(n, 3.0969, 0.01, 1500, rng)       # J/ψ benzeri güçlü tümsek
    n = _ekle(n, 9.4603, 0.01, 400, rng)        # Υ(1S) benzeri
    n = _ekle(n, 25.0, 0.01, 400, rng)          # tablo dışı
    t = T.eslestir(T.tumsekler(T.tara(n, T.zemin(n)), esik=6.0))
    adlar = {x["pdg"] for x in t}
    assert {"J/psi", "Upsilon(1S)", "BILINMIYOR"} <= adlar
    j = [x for x in t if x["pdg"] == "J/psi"][0]
    assert abs(np.log(j["m"]) - np.log(3.0969)) < 0.01
    u = [x for x in t if x["pdg"] == "BILINMIYOR"]
    assert len(u) == 1 and abs(u[0]["m"] - 25.0) / 25.0 < 0.02


def test_saf_zeminde_tumsek_nadir():
    rng = np.random.default_rng(1)
    en = [T.en_buyuk_z(_zemin_spektrum(rng)[0]) for _ in range(30)]
    assert np.median(en) < 4.5 and np.mean(np.array(en) >= 6.0) <= 0.1


def test_karistirma_iliskiyi_yok_eder():
    rng = np.random.default_rng(2)
    k = 4000
    # her olay: 3.1 GeV'lik parçacığın rastgele yönlü bozunumu, rastgele itme ile
    p = 1.55
    th = np.arccos(rng.uniform(-1, 1, k)); ph = rng.uniform(0, 2 * np.pi, k)
    ux, uy, uz = np.sin(th) * np.cos(ph), np.sin(th) * np.sin(ph), np.cos(th)
    pz_boost = rng.uniform(-20, 20, k)
    E = np.sqrt(3.1 ** 2 + pz_boost ** 2)
    g, b = E / 3.1, pz_boost / E
    def lab(sgn):
        e, x, y, z = p * np.ones(k), sgn * p * ux, sgn * p * uy, sgn * p * uz
        return g * (e + b * z), x, y, g * (z + b * e)
    E1, x1, y1, z1 = lab(1); E2, x2, y2, z2 = lab(-1)
    d = {"E1": E1, "px1": x1, "py1": y1, "pz1": z1, "Q1": np.ones(k, int),
         "E2": E2, "px2": x2, "py2": y2, "pz2": z2, "Q2": -np.ones(k, int)}
    m = T.kutle(E1, x1, y1, z1, E2, x2, y2, z2)
    assert np.allclose(m, 3.1, atol=1e-9)
    mk = T.karistir(d, np.ones(k, bool), 3000, tohum=5)
    assert mk.size == 3000 and np.mean(np.abs(mk - 3.1) < 0.05) < 0.05


def test_eslestir_tolerans():
    t = T.eslestir([{"m": 3.2, "z": 9.0, "sigma_ln": 0.01, "kutu": 0}])
    assert t[0]["pdg"] == "BILINMIYOR"         # ln(3.2/3.0969) ≈ 0.033 > 2σ = 0.02
    t = T.eslestir([{"m": 3.15, "z": 9.0, "sigma_ln": 0.01, "kutu": 0}])
    assert t[0]["pdg"] == "J/psi"
