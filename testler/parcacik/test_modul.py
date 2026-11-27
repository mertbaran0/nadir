"""Parçacık modülünün çekirdekle uçtan uca testi (17. dal): aynı çekirdek döngüsü (korunum, kovalar, BİLİNMİYOR) hiç
değiştirilmeden kütle histogramında zemini ve tümsekleri ayırır; bilinen parçacık doğru imzaya, tablo dışı tümsek
BİLİNMİYOR'a gider; saf zeminde tümsek bileşeni çıkmaz."""
import numpy as np

from cekirdek.dongu import LoopConfig, run
from cekirdek.puanlayici import UNKNOWN, RuleBasedScorer
from moduller.parcacik import tumsek as T
from moduller.parcacik.modul import ParcacikModulu


def _spektrum(tohum, tumsekler=()):
    rng = np.random.default_rng(tohum)
    m = np.exp(T.MERKEZ)
    n = rng.poisson(200.0 * (m / 3.0) ** -1.2 + 2.0).astype(float)
    for m0, adet in tumsekler:
        n = n + np.histogram(rng.normal(np.log(m0), 0.01, adet), bins=T.KENAR)[0]
    return n


def _calistir(n, esik=6.0):
    mod = ParcacikModulu(esik=esik)
    zarf = mod.zarf_histogramdan(n, "deneme")
    return mod, run(mod, zarf, RuleBasedScorer(), LoopConfig(budget=30))


def test_bilinen_ve_bilinmeyen_tumsekler():
    mod, res = _calistir(_spektrum(0, [(3.0969, 1500), (9.4603, 400), (25.0, 400)]))
    tum = [c for c in res.components if c.params.get("tur") == "tumsek"]
    assert len(tum) >= 3
    en_iyi = {res.components[c.component_index].params.get("tur"): None for c in res.store.all()}
    adlar = []
    for c in res.store.all():
        comp = res.components[c.component_index]
        if comp.params.get("tur") == "tumsek":
            adlar.append((round(comp.params["m"], 1), max(c.distribution, key=c.distribution.get)))
    ad = dict(adlar)
    assert any(v == "J/psi" for k, v in adlar if abs(k - 3.1) < 0.1)
    assert any(v == "Upsilon(1S)" for k, v in adlar if abs(k - 9.5) < 0.2)
    assert any(v == UNKNOWN for k, v in adlar if abs(k - 25.0) < 0.6)
    assert any(c.params.get("tur") == "zemin" for c in res.components)


def test_saf_zeminde_tumsek_yok():
    _, res = _calistir(_spektrum(3))
    assert not [c for c in res.components if c.params.get("tur") == "tumsek"]


def test_korunum_birebir():
    mod, res = _calistir(_spektrum(4, [(3.0969, 800)]))
    toplam = mod.combine(res.components, res.residual)
    assert np.allclose(toplam, _spektrum(4, [(3.0969, 800)]), atol=1e-8)
