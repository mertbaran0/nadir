"""Sentetik üreteç ayar testleri: ölçek ön ayarları, JSON gidiş-dönüşü, katman tohum akışlarının bağımsızlığı.
Bağlı: sentetik.ayar, sentetik.tohum.
"""
import json

import numpy as np
import pytest

from sentetik.ayar import (
    ON_AYARLAR,
    DarbeAyari,
    KirmiziAyari,
    Olcek,
    ParazitK1,
    ParazitK2,
    VektorAyari,
    ayar_sozlukten,
    ayar_sozluge,
)
from sentetik.tohum import katman_rng


def test_kucuk_preset_shape():
    o = ON_AYARLAR["kucuk"]
    assert o.n_ornek == 58594 and o.n_kanal == 256
    f = o.frekanslar_mhz
    assert f[0] == pytest.approx(1670 - 0.625) and f[-1] == pytest.approx(1350 + 0.625)
    assert np.all(np.diff(f) < 0) and f.size == 256


def test_ayar_json_roundtrip():
    a = VektorAyari(
        ON_AYARLAR["kucuk"], 7,
        darbeler=(DarbeAyari("dizi", 100, 0.04, 42.4),),
        k1=(ParazitK1("dar", 2.0, 0.1),),
        k2=(ParazitK2("uydu", 1.0, parametreler={"hiz_mhz_s": 0.3}),),
        kirmizi=KirmiziAyari(2.0, 0.5),
    )
    assert ayar_sozlukten(json.loads(json.dumps(ayar_sozluge(a)))) == a


def test_ayar_roundtrip_custom_scale_and_none():
    a = VektorAyari(Olcek("t", 16, 1e-3, 2.0), 1)
    assert ayar_sozlukten(json.loads(json.dumps(ayar_sozluge(a)))) == a


def test_rng_streams_independent_and_deterministic():
    a = katman_rng(1, "darbe", 0).normal(size=5)
    assert np.array_equal(a, katman_rng(1, "darbe", 0).normal(size=5))
    assert not np.array_equal(a, katman_rng(1, "parazit_k1", 0).normal(size=5))
    assert not np.array_equal(a, katman_rng(1, "darbe", 1).normal(size=5))
    assert not np.array_equal(a, katman_rng(2, "darbe", 0).normal(size=5))
