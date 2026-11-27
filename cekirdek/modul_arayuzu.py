"""Modül sözleşmesi: her alan modülünün çekirdeğe sağlamak zorunda olduğu parçalar ve ortak tipler.
Çekirdek modülleri yalnız bu arayüz üzerinden tanır; böylece yeni veri türü = yeni modül, çekirdeğe dokunmadan.
Bağlı: cekirdek.zarf.
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from types import MappingProxyType
from typing import Any, Callable, Literal, Mapping

import numpy as np

from cekirdek.zarf import Envelope, Payload, lock_payload


@dataclass(frozen=True)
class Recognition:
    score: float
    reason: str

    def __post_init__(self) -> None:
        if not (0.0 <= float(self.score) <= 1.0):
            raise ValueError(f"tanı skoru [0, 1] aralığında olmalı, gelen: {self.score}")


@dataclass(frozen=True)
class Provenance:
    decomposer: str
    step: int
    order: int
    block_id: int | None


def _upcast(p: Payload) -> Payload:
    """Kayan noktalı dizileri float64'e yükseltir; tamsayı (ör. olay kimliği) sütunlarına dokunmaz."""
    def up(a: np.ndarray) -> np.ndarray:
        a = np.asarray(a)
        return a.astype(np.float64) if a.dtype.kind == "f" else a

    if isinstance(p, Mapping):
        return {k: up(v) for k, v in p.items()}
    return up(p)


@dataclass(frozen=True)
class Component:
    """Ayrıştırmanın bir çıktısı. Ya tam veri (data) ya da parametrelerden yeniden üretim (regenerate) taşır."""

    params: Mapping[str, Any]
    provenance: Provenance
    data: Payload | None = None
    uncertainty: float | np.ndarray | None = None
    regenerate: Callable[[Mapping[str, Any]], Payload] | None = None

    def __post_init__(self) -> None:
        if self.data is None and self.regenerate is None:
            raise ValueError("Component için data ya da regenerate gerekli")
        object.__setattr__(self, "params", MappingProxyType(dict(self.params)))
        if self.data is not None:
            object.__setattr__(self, "data", lock_payload(self.data))

    def materialize(self) -> Payload:
        raw = self.data if self.data is not None else self.regenerate(self.params)
        return _upcast(raw)


@dataclass(frozen=True)
class NoiseModel:
    level: float
    method: str


@dataclass(frozen=True)
class CheckResult:
    name: str
    passed: bool
    value: float | None
    tolerance: float | None
    detail: str


class Decomposer(ABC):
    """Kalıntıdan tek bir bileşen çıkaran birim. Girdiyi DEĞİŞTİREMEZ (yük salt okunur gelir)."""

    name: str
    scope: Literal["local", "global"]

    def param_grid(self) -> list[dict]:
        return [{}]

    @abstractmethod
    def applicable(self, residual: Payload) -> tuple[bool, str]: ...

    @abstractmethod
    def extract(self, residual: Payload, params: Mapping[str, Any]) -> Component: ...


class Signature(ABC):
    """Bilinen bir fiziksel imza. features() ortak yapay zekânın girdisi, match() kural tabanlı skor."""

    name: str

    @abstractmethod
    def features(self, component: Component) -> np.ndarray: ...

    @abstractmethod
    def match(self, component: Component) -> float: ...


class Module(ABC):
    """Bir veri türünün alan paketi. kind: 'additive' (toplanabilir ızgara) ya da 'partition' (olay listesi)."""

    name: str
    version: str
    kind: Literal["additive", "partition"]

    # 1. Tanıyıcı ve 2. okuyucu
    @abstractmethod
    def recognize(self, source: str) -> Recognition: ...

    @abstractmethod
    def read(self, source: str) -> Envelope: ...

    # 3. Ayrıştırıcılar ve 4. imzalar
    @abstractmethod
    def decomposers(self) -> list[Decomposer]: ...

    @abstractmethod
    def signatures(self) -> list[Signature]: ...

    # 5. Korunum: birleştirme kuralı (+ isteğe bağlı ek denetimler)
    @abstractmethod
    def subtract(self, residual: Payload, component: Component) -> Payload: ...

    @abstractmethod
    def combine(self, components: list[Component], residual: Payload) -> Payload: ...

    def extra_checks(self, original: Envelope, components: list[Component], residual: Payload) -> list:
        return []

    # 6. Gürültü modeli
    @abstractmethod
    def noise_model(self, data: Payload) -> NoiseModel: ...

    # İsteğe bağlı kancalar: örnek başına gürültünün altında kalıp ancak toplanınca görünen sinyaller
    # (ör. dispers radyo darbesi) için modül kendi kararını verebilir. None = çekirdeğin varsayılan kuralı.
    def kalinti_gurultu_mu(self, residual: Payload) -> bool | None:
        return None

    def bilesen_onemi(self, component: Component, residual: Payload) -> float | None:
        return None

    # Tür özel yardımcılar (additive: as_array/length/take/concat/place; partition: item_ids)
    def as_array(self, p: Payload) -> np.ndarray:
        raise NotImplementedError

    def item_ids(self, p: Payload) -> np.ndarray:
        raise NotImplementedError

    def length(self, p: Payload) -> int:
        raise NotImplementedError

    def take(self, p: Payload, sl: slice) -> Payload:
        raise NotImplementedError

    def concat(self, parts: list[Payload]) -> Payload:
        raise NotImplementedError

    def place(self, part: Payload, sl: slice, total_length: int) -> Payload:
        raise NotImplementedError
