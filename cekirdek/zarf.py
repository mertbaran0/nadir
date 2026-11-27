"""Zarf: her verinin çekirdeğe girdiği ortak kalıp (yük + kimlik + güven etiketli meta + kayıp kaydı).
Orijinal yükü salt okunur kilitler ve özetini (SHA-256) çıkarır; "orijinal asla değişmez" kuralını kodla zorlar.
Bağlı: yalnız numpy ve standart kütüphane.
"""
from __future__ import annotations

import hashlib
from dataclasses import dataclass, field
from enum import Enum
from types import MappingProxyType
from typing import Any, Mapping, Union

import numpy as np

# Yük: tek bir dizi (ızgara) ya da eşit uzunlukta 1-B sütunlardan oluşan sözlük (tablo).
Payload = Union[np.ndarray, Mapping[str, np.ndarray]]


class FieldStatus(Enum):
    VERIFIED = "dogrulanmis"
    DOCUMENTED = "belgelenmis"
    UNKNOWN = "bilinmiyor"
    CONFLICTING = "celiskili"


@dataclass(frozen=True)
class MetaField:
    value: Any
    status: FieldStatus
    source: str

    def __post_init__(self) -> None:
        # Bilinmeyen değer tahmin edilmez: UNKNOWN ise değer boş olmak zorunda.
        if self.status is FieldStatus.UNKNOWN and self.value is not None:
            raise ValueError("UNKNOWN durumundaki meta alanının değeri None olmalı")


@dataclass(frozen=True)
class Identity:
    source_path: str
    sha256: str
    read_time: str
    module_name: str
    module_version: str


def _locked_copy(a: np.ndarray) -> np.ndarray:
    out = np.array(a, copy=True)
    out.flags.writeable = False
    return out


@dataclass(frozen=True)
class LossEntry:
    """Sensörün bizden ÖNCE kaybettiği bilgi (doyma, nicemleme, kapalı kanal...)."""

    kind: str
    description: str
    mask: np.ndarray | None = None

    def __post_init__(self) -> None:
        if self.mask is not None:
            object.__setattr__(self, "mask", _locked_copy(self.mask))


def lock_payload(p: Payload) -> Payload:
    """Yükün kopyasını alıp salt okunur yapar. Kopya: çağıranın dizisi zarfı değiştiremesin."""
    if isinstance(p, np.ndarray):
        return _locked_copy(p)
    if isinstance(p, Mapping):
        cols = {str(k): _locked_copy(np.asarray(v)) for k, v in p.items()}
        lengths = {c.shape[0] if c.ndim else -1 for c in cols.values()}
        if any(c.ndim != 1 for c in cols.values()) or len(lengths) > 1:
            raise ValueError("tablo yükü eşit uzunlukta 1-B sütunlardan oluşmalı")
        return MappingProxyType(cols)
    raise TypeError(f"desteklenmeyen yük türü: {type(p).__name__}")


def _digest_array(h: "hashlib._Hash", a: np.ndarray) -> None:
    a = np.ascontiguousarray(a)
    h.update(a.dtype.str.encode())
    h.update(repr(a.shape).encode())
    h.update(a.tobytes())


def payload_digest(p: Payload) -> str:
    """dtype, şekil ve baytları kapsayan SHA-256; tabloda sütunlar ada göre sıralanır."""
    h = hashlib.sha256()
    if isinstance(p, np.ndarray):
        h.update(b"array")
        _digest_array(h, p)
    elif isinstance(p, Mapping):
        h.update(b"table")
        for k in sorted(p):
            h.update(k.encode())
            _digest_array(h, np.asarray(p[k]))
    else:
        raise TypeError(f"desteklenmeyen yük türü: {type(p).__name__}")
    return h.hexdigest()


def loss_digest(entries: tuple[LossEntry, ...]) -> str:
    h = hashlib.sha256()
    for e in entries:
        h.update(e.kind.encode())
        h.update(e.description.encode())
        if e.mask is None:
            h.update(b"none")
        else:
            _digest_array(h, e.mask)
    return h.hexdigest()


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


@dataclass(frozen=True)
class Envelope:
    payload: Payload
    identity: Identity
    meta: Mapping[str, MetaField] = field(default_factory=dict)
    loss_record: tuple[LossEntry, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, "payload", lock_payload(self.payload))
        object.__setattr__(self, "meta", MappingProxyType(dict(self.meta)))
        object.__setattr__(self, "loss_record", tuple(self.loss_record))
