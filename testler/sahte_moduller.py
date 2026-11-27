"""Testlerde paylaşılan sahte modüller ve ayrıştırıcılar.
Gerçek bir alanı temsil etmez; çekirdeğin sözleşmeyi nasıl uyguladığını denemek için vardır.
Bağlı: cekirdek.modul_arayuzu, cekirdek.zarf.
"""
from __future__ import annotations

from typing import Any, Mapping

import numpy as np

from cekirdek.modul_arayuzu import (
    Component,
    Decomposer,
    Module,
    NoiseModel,
    Provenance,
    Recognition,
    Signature,
)
from cekirdek.zarf import Envelope, Identity


def mad_noise(x: np.ndarray) -> float:
    """Farklar üzerinden medyan mutlak sapma: yavaş sinyallerden etkilenmeyen gürültü tahmini."""
    x = np.asarray(x, dtype=np.float64)
    x = x[np.isfinite(x)]
    if x.size < 3:
        return 0.0
    d = np.diff(x)
    return float(1.4826 * np.median(np.abs(d - np.median(d))) / np.sqrt(2.0))


class AlwaysSignature(Signature):
    def __init__(self, name: str, score: float):
        self.name = name
        self._score = score

    def features(self, component: Component) -> np.ndarray:
        return np.array([self._score])

    def match(self, component: Component) -> float:
        return self._score


class FakeAdditive(Module):
    """1-B dizi; subtract = çıkarma, combine = toplama."""

    kind = "additive"

    def __init__(self, name: str = "fake", score: float = 0.9, decomps=None, sigs=None):
        self.name = name
        self.version = "0.1.0"
        self._score = score
        self._decomps = list(decomps or [])
        self._sigs = list(sigs or [])

    def recognize(self, source: str) -> Recognition:
        return Recognition(self._score, "sahte")

    def read(self, source: str) -> Envelope:
        raise NotImplementedError

    def decomposers(self):
        return self._decomps

    def signatures(self):
        return self._sigs

    def subtract(self, residual, component):
        return np.asarray(residual, dtype=np.float64) - component.materialize()

    def combine(self, components, residual):
        total = np.array(residual, dtype=np.float64, copy=True)
        for c in components:
            total = total + c.materialize()
        return total

    def noise_model(self, data) -> NoiseModel:
        return NoiseModel(mad_noise(data), "mad_diff")

    def as_array(self, p):
        return np.asarray(p, dtype=np.float64)

    def length(self, p):
        return int(np.asarray(p).shape[0])

    def take(self, p, sl):
        return np.asarray(p)[sl]

    def concat(self, parts):
        return np.concatenate([np.asarray(x, dtype=np.float64) for x in parts])

    def place(self, part, sl, total_length):
        out = np.zeros(total_length, dtype=np.float64)
        out[sl] = part
        return out


class FakePartition(Module):
    """Olay tablosu {'id': ...}; subtract = bileşendeki id'leri çıkar, combine = tabloları birleştir."""

    kind = "partition"

    def __init__(self, name: str = "fakepart", score: float = 0.9, decomps=None, sigs=None):
        self.name = name
        self.version = "0.1.0"
        self._score = score
        self._decomps = list(decomps or [])
        self._sigs = list(sigs or [])

    def recognize(self, source: str) -> Recognition:
        return Recognition(self._score, "sahte")

    def read(self, source: str) -> Envelope:
        raise NotImplementedError

    def decomposers(self):
        return self._decomps

    def signatures(self):
        return self._sigs

    def subtract(self, residual, component):
        drop = set(component.materialize()["id"].tolist())
        keep = np.array([i not in drop for i in residual["id"]], dtype=bool)
        return {k: np.asarray(v)[keep] for k, v in residual.items()}

    def combine(self, components, residual):
        parts = [c.materialize() for c in components] + [residual]
        return {"id": np.concatenate([np.asarray(p["id"]) for p in parts])}

    def noise_model(self, data) -> NoiseModel:
        return NoiseModel(0.0, "yok")

    def item_ids(self, p):
        return np.asarray(p["id"])


class BrokenRecognize(FakeAdditive):
    def __init__(self):
        super().__init__(name="broken", score=0.0)

    def recognize(self, source: str) -> Recognition:
        raise RuntimeError("okuma basarisiz")


def make_env(payload, loss=()):
    ident = Identity("x", "0" * 64, "2026-11-08T00:00:00", "test", "0.1.0")
    return Envelope(payload=payload, identity=ident, meta={}, loss_record=loss)


def prov(name: str = "d") -> Provenance:
    return Provenance(decomposer=name, step=0, order=0, block_id=None)


def comp(data, name: str = "d", **params: Any) -> Component:
    return Component(params=params, provenance=prov(name), data=data)


class FixedDecomposer(Decomposer):
    """Verilen diziyi bileşen olarak çıkarır (her blokta kalıntı uzunluğunda; kesilir)."""

    def __init__(self, name: str, pattern: np.ndarray, scope: str = "global", factor: float = 1.0):
        self.name = name
        self.scope = scope
        self._pattern = np.asarray(pattern, dtype=np.float64)
        self._factor = factor

    def applicable(self, residual):
        return True, "her zaman"

    def extract(self, residual, params: Mapping[str, Any]) -> Component:
        n = np.asarray(residual).shape[0]
        return comp(self._factor * self._pattern[:n], self.name)


class FractionDecomposer(Decomposer):
    """Kalıntının sabit bir oranını çıkarır; her zaman kabul edilir (bütçe testleri için)."""

    def __init__(self, name: str = "oran", frac: float = 0.1, scope: str = "global"):
        self.name = name
        self.scope = scope
        self._frac = frac

    def applicable(self, residual):
        return True, "her zaman"

    def extract(self, residual, params):
        return comp(self._frac * np.asarray(residual, dtype=np.float64), self.name)


class RaisingDecomposer(Decomposer):
    def __init__(self, name: str = "patlak", scope: str = "global"):
        self.name = name
        self.scope = scope

    def applicable(self, residual):
        return True, "her zaman"

    def extract(self, residual, params):
        raise RuntimeError("ayristirici coktu")


class MutatingDecomposer(Decomposer):
    """Girdiyi değiştirmeye çalışır; salt okunur kilit bunu engellemeli."""

    def __init__(self, name: str = "bozucu", scope: str = "global"):
        self.name = name
        self.scope = scope

    def applicable(self, residual):
        return True, "her zaman"

    def extract(self, residual, params):
        residual[0] = 0.0
        return comp(np.zeros_like(residual), self.name)


class EvenIdPicker(Decomposer):
    """Olay tablosundan çift kimlikli olayları ayırır."""

    name = "cift"
    scope = "global"

    def applicable(self, residual):
        ids = np.asarray(residual["id"])
        return bool(np.any(ids % 2 == 0)), "çift kimlik var mı"

    def extract(self, residual, params):
        ids = np.asarray(residual["id"])
        return comp({"id": ids[ids % 2 == 0]}, self.name)
