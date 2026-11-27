"""33. dal hızlandırma testleri: SVD prizmanın Gram (kanal × kanal) yolu ve toplu DM–zaman serileri, donmuş işlemci
sürümleriyle (moduller.rf.zemin.svd_prizma, gercek.pencere.dm_serileri) sayısal olarak aynı sonucu vermeli; seçilen kip
sayısı k birebir aynı olmalı. Bağlı: gercek.hizli_pencere.
"""
import numpy as np
import pytest

from gercek import hizli_pencere as H


@pytest.fixture
def veri():
    from moduller.rf.modul import RFGeometri
    rng = np.random.default_rng(0)
    C, n = 200, 3000
    x = rng.normal(size=(C, n))
    x += 4 * np.outer(rng.normal(size=C), np.sin(np.arange(n) / 150))      # güçlü ortak zemin kipi
    x += 2 * np.outer(rng.normal(size=C), np.cos(np.arange(n) / 37))
    x[[5, 77, 150]] = 0.0                                                    # ölü kanallar
    geo = RFGeometri(7.68e-4, 1732.0 - 1.5 * np.arange(C))
    return x, geo


def test_svd_gram_donmus_svd_ile_ayni(veri):
    from moduller.rf.zemin import svd_prizma
    x, geo = veri
    b0 = svd_prizma(x, geo)
    b1, k = H.svd_prizma_gram(x, geo, kip_say=True)
    assert k == 2
    assert np.allclose(b1, b0, atol=1e-8, rtol=1e-8)
    assert np.all(b1[[5, 77, 150]] == 0)


def test_svd_gram_kip_yoksa_sifir():
    from moduller.rf.modul import RFGeometri
    x = np.random.default_rng(1).normal(size=(50, 2000))
    b, k = H.svd_prizma_gram(x, RFGeometri(7.68e-4, 1732.0 - 1.5 * np.arange(50)), kip_say=True)
    assert k == 0 and np.all(b == 0)


def test_toplu_dm_serileri_ayni(veri):
    from gercek.pencere import dm_serileri
    x, geo = veri
    m = np.any(x != 0, axis=1)
    assert np.allclose(H.dm_serileri_toplu(x, m, geo), dm_serileri(x, m, geo), atol=1e-9)


def test_arka_uc_pencere_lovell_temizleme_ayni(veri):
    """pencere_lovell._temizle hızlı arka uçla da aynı sonucu verir (ön kayıtlı yöntem değişmez)."""
    from gercek import pencere_lovell as PL
    x, geo = veri
    m = np.any(x != 0, axis=1)
    z0, _ = PL._temizle(x, m, geo, dunya=3)
    try:
        H.kullan("numpy")
        z1, _ = PL._temizle(x, m, geo, dunya=3)
    finally:
        H.kullan(None)
    assert np.allclose(z1, z0, atol=1e-8)
