"""Zarf testleri: salt okunurluk, kopya alma, meta güven etiketleri, özet (hash) duyarlılığı.
Bağlı: cekirdek.zarf.
"""
import numpy as np
import pytest

from cekirdek.zarf import (
    Envelope,
    FieldStatus,
    Identity,
    LossEntry,
    MetaField,
    loss_digest,
    payload_digest,
)


def make_env(payload, loss=()):
    ident = Identity("x.npz", "0" * 64, "2026-11-08T00:00:00", "test", "0.1.0")
    return Envelope(payload=payload, identity=ident, meta={}, loss_record=loss)


def test_envelope_payload_is_read_only():
    env = make_env(np.arange(5.0))
    with pytest.raises(ValueError):
        env.payload[0] = 99.0


def test_envelope_does_not_alias_caller_array():
    a = np.arange(5.0)
    env = make_env(a)
    a[0] = 99.0
    assert env.payload[0] == 0.0


def test_dict_payload_locked():
    env = make_env({"id": np.arange(3), "e": np.ones(3)})
    with pytest.raises(TypeError):
        env.payload["x"] = np.ones(3)
    with pytest.raises(ValueError):
        env.payload["e"][0] = 5.0


def test_unknown_meta_must_have_no_value():
    with pytest.raises(ValueError):
        MetaField(3.0, FieldStatus.UNKNOWN, "x")
    assert MetaField(None, FieldStatus.UNKNOWN, "x").value is None


def test_payload_digest_changes_with_dtype_shape_and_values():
    a = np.zeros(4)
    assert payload_digest(a) != payload_digest(a.astype(np.float32))
    assert payload_digest(a) != payload_digest(a.reshape(2, 2))
    assert payload_digest(a) != payload_digest(np.array([0.0, 0.0, 0.0, 1.0]))
    assert payload_digest(a) == payload_digest(np.zeros(4))


def test_dict_digest_independent_of_key_order():
    a = {"a": np.ones(2), "b": np.zeros(2)}
    b = {"b": np.zeros(2), "a": np.ones(2)}
    assert payload_digest(a) == payload_digest(b)


def test_loss_mask_locked_and_digest_sensitive():
    m = np.array([True, False])
    env = make_env(np.zeros(2), loss=(LossEntry("kirpilma", "doyma", m),))
    with pytest.raises(ValueError):
        env.loss_record[0].mask[0] = False
    other = (LossEntry("kirpilma", "doyma", np.array([False, False])),)
    assert loss_digest(env.loss_record) != loss_digest(other)
