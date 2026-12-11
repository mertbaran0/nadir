"""79. dal testleri: resim izinden tanımlayıcı, gözlem kimliğine göre bağımsızlık, havuzda öneri sayımı ve Poisson
fazlalık sınaması. Bağlı: gercek.zincir_a7a10."""
import os
import sys

import numpy as np

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, KOK)

from gercek import zincir_a7a10 as Z  # noqa: E402


def test_tanimlayici_egik_cizgi():
    x = np.random.default_rng(1).normal(0, 1, (64, 64))   # gerçek resimler satır başına gürültülü (MAD > 0)
    for c in range(64):
        x[c, 20 + c // 8] = 30.0          # kanal ilerledikçe 8 kanalda bir kutu gecikme
    u = Z.uye_tanimla(x)
    assert len(u["tanimlayici"]) == 8
    d = np.asarray(u["tanimlayici"])
    assert np.all(np.diff(d) >= 0) and d[-1] - d[0] >= 5   # biçim: artan gecikme (8 kutu boyunca ~7)
    assert abs(d.mean()) < 1e-9


def test_ayni_gozlem_bir_sayilir():
    t = [0.0, 0.5, 0.0, 0.5, 0.0, 0.5, 0.0, 0.5]
    uyeler = [(("a", 1), t, 100.0)] * 5 + [(("b", 1), t, 100.0)]
    assert Z.oneri_say(uyeler, s0=0.0, d0=0.1) == 0       # yalnız 2 bağımsız gözlem
    uyeler += [((f, 1), t, 100.0) for f in "cde"]
    assert Z.oneri_say(uyeler, s0=0.0, d0=0.1) == 1       # 5 bağımsız gözlem


def test_poisson_fazlalik():
    assert Z.poisson_ust(1, 3.5) > 0.9
    assert Z.poisson_ust(12, 3.5) < 0.01
    assert Z.poisson_ust(0, 3.5) == 1.0
