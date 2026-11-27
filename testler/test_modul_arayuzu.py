"""Modül sözleşmesi tip testleri: Recognition sınırları, Component kuralları, eksik modülün reddi.
Bağlı: cekirdek.modul_arayuzu.
"""
import numpy as np
import pytest

from cekirdek.modul_arayuzu import Component, Module, Provenance, Recognition


def prov():
    return Provenance(decomposer="d", step=0, order=0, block_id=None)


def test_recognition_score_bounds():
    with pytest.raises(ValueError):
        Recognition(1.2, "x")
    with pytest.raises(ValueError):
        Recognition(-0.1, "x")
    assert Recognition(1.0, "x").score == 1.0


def test_component_requires_data_or_regenerate():
    with pytest.raises(ValueError):
        Component(params={}, provenance=prov())


def test_component_materialize_regenerates_and_upcasts():
    c = Component(
        params={"n": 3},
        provenance=prov(),
        regenerate=lambda p: np.ones(p["n"], dtype=np.float32),
    )
    out = c.materialize()
    assert out.dtype == np.float64 and out.shape == (3,)


def test_component_materialize_prefers_data():
    c = Component(params={}, provenance=prov(), data=np.arange(3, dtype=np.float32))
    out = c.materialize()
    assert out.dtype == np.float64 and list(out) == [0.0, 1.0, 2.0]


def test_component_materialize_keeps_integer_ids():
    c = Component(params={}, provenance=prov(), data={"id": np.arange(3)})
    assert c.materialize()["id"].dtype.kind == "i"


def test_module_abc_cannot_instantiate_incomplete():
    class Half(Module):
        name = "h"
        version = "0.1.0"
        kind = "additive"

    with pytest.raises(TypeError):
        Half()
