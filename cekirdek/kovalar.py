"""İki eksenli kovalar (güven × sınanma durumu) ve aday deposu.
Hiçbir aday silinmez; her kova değişikliği ve her yeniden puanlama geçmişe yazılır (zaman = mantıksal adım sayacı).
Bağlı: cekirdek.puanlayici, cekirdek.ayarlar, cekirdek.modul_arayuzu.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Mapping

from cekirdek import __version__ as CODE_VERSION
from cekirdek import ayarlar
from cekirdek.modul_arayuzu import Component, Signature
from cekirdek.puanlayici import UNKNOWN, Scorer


class Band(Enum):
    HIGH = "yuksek"
    MEDIUM = "orta"
    LOW = "dusuk"


class TestStatus(Enum):
    UNTESTED = "sinanmadi"
    PASSED = "sinandi_gecti"
    FAILED = "sinandi_kaldi"


TestStatus.__test__ = False  # pytest bunu test sınıfı sanmasın


class Bucket(Enum):
    K1 = "K1_tanimli"
    K2 = "K2_yorumlandi_sinandi"
    K3 = "K3_yorumlandi_sinanmadi"
    K4 = "K4_aciklanamayan"


def band_of(distribution: Mapping[str, float]) -> Band:
    known = {k: v for k, v in distribution.items() if k != UNKNOWN}
    best = max(known.values(), default=0.0)
    if distribution.get(UNKNOWN, 0.0) >= best:
        return Band.LOW
    if best >= ayarlar.HIGH_CONFIDENCE:
        return Band.HIGH
    if best >= ayarlar.MEDIUM_CONFIDENCE:
        return Band.MEDIUM
    return Band.LOW


_TABLE: dict[tuple[Band, TestStatus], tuple[Bucket, bool]] = {
    (Band.HIGH, TestStatus.UNTESTED): (Bucket.K3, False),
    (Band.HIGH, TestStatus.PASSED): (Bucket.K1, False),
    (Band.HIGH, TestStatus.FAILED): (Bucket.K4, True),
    (Band.MEDIUM, TestStatus.UNTESTED): (Bucket.K3, False),
    (Band.MEDIUM, TestStatus.PASSED): (Bucket.K2, False),
    (Band.MEDIUM, TestStatus.FAILED): (Bucket.K4, False),
    (Band.LOW, TestStatus.UNTESTED): (Bucket.K4, False),
    (Band.LOW, TestStatus.PASSED): (Bucket.K2, False),
    (Band.LOW, TestStatus.FAILED): (Bucket.K4, False),
}


def assign_bucket(band: Band, status: TestStatus) -> tuple[Bucket, bool]:
    """(kova, çelişki işareti). Çelişki: yüksek güvenle tanındı ama sınavdan kaldı."""
    return _TABLE[(band, status)]


@dataclass(frozen=True)
class HistoryEntry:
    tick: int
    old: Bucket | None
    new: Bucket
    reason: str
    code_version: str
    library_version: str
    distribution: Mapping[str, float]


@dataclass
class Candidate:
    id: str
    component_index: int
    distribution: dict[str, float]
    test_status: TestStatus = TestStatus.UNTESTED
    calibrated: bool = False
    history: list[HistoryEntry] = field(default_factory=list)

    @property
    def band(self) -> Band:
        return band_of(self.distribution)

    @property
    def bucket(self) -> Bucket:
        return assign_bucket(self.band, self.test_status)[0]

    @property
    def conflict(self) -> bool:
        return assign_bucket(self.band, self.test_status)[1]


class BucketStore:
    """Aday deposu. Kasıtlı olarak silme/çıkarma yöntemi YOKTUR."""

    def __init__(self) -> None:
        self._items: dict[str, Candidate] = {}

    def _record(self, c: Candidate, old: Bucket | None, reason: str, library_version: str, tick: int) -> None:
        c.history.append(
            HistoryEntry(tick, old, c.bucket, reason, CODE_VERSION, library_version, dict(c.distribution))
        )

    def add(self, c: Candidate, reason: str, library_version: str, tick: int) -> None:
        if c.id in self._items:
            raise ValueError(f"aday kimliği zaten var: {c.id}")
        self._items[c.id] = c
        self._record(c, None, reason, library_version, tick)

    def set_test_status(self, id: str, status: TestStatus, reason: str, library_version: str, tick: int) -> None:
        c = self._items[id]
        old = c.bucket
        c.test_status = status
        self._record(c, old, reason, library_version, tick)

    def rescore(
        self,
        scorer: Scorer,
        components: list[Component],
        signatures: list[Signature],
        library_version: str,
        tick: int,
    ) -> None:
        for c in self._items.values():
            old = c.bucket
            c.distribution = scorer.score(components[c.component_index], signatures)
            self._record(c, old, f"yeniden puanlama (kitaplık {library_version})", library_version, tick)

    def all(self) -> list[Candidate]:
        return list(self._items.values())

    def by_bucket(self, b: Bucket) -> list[Candidate]:
        return [c for c in self._items.values() if c.bucket == b]
