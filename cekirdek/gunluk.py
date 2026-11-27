"""Çalıştırma günlüğü: her adımın kararı, gerekçesi, korunum raporu ve sürümleri JSON olarak kaydedilir.
Aynı kayıtla yeniden çalıştırınca aynı sonucun çıktığı bununla denetlenir (duvar saati yalnız started_at'ta).
Bağlı: yalnız standart kütüphane ve numpy (sayı dönüşümü için).
"""
from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from typing import Any, Literal

import numpy as np


def _default(o: Any) -> Any:
    if isinstance(o, np.generic):
        return o.item()
    if isinstance(o, np.ndarray):
        return o.tolist()
    if hasattr(o, "value") and hasattr(o, "name"):  # Enum
        return o.value
    raise TypeError(f"JSON'a çevrilemiyor: {type(o).__name__}")


@dataclass
class StepRecord:
    tick: int
    block_id: int | None
    layer: Literal["block", "global"]
    decomposer: str
    params: dict
    order: int
    outcome: Literal["accepted", "rolled_back", "below_noise", "error"]
    conservation: dict | None
    bucket_moves: list[dict]
    error: str | None = None


@dataclass
class RunLog:
    input_digest: str
    code_version: str
    module_name: str
    module_version: str
    library_version: str
    master_seed: int
    started_at: str
    steps: list[StepRecord]
    total_trials: int = 0
    stop_reasons: dict[str, str] = field(default_factory=dict)

    def _as_dict(self) -> dict:
        # params içinde numpy sayıları olabilir; JSON üzerinden düz Python tiplerine indirgenir
        return json.loads(json.dumps(asdict(self), default=_default))

    def to_json(self) -> str:
        return json.dumps(self._as_dict(), sort_keys=True, ensure_ascii=False, indent=1)

    @classmethod
    def from_json(cls, s: str) -> "RunLog":
        d = json.loads(s)
        d["steps"] = [StepRecord(**x) for x in d["steps"]]
        return cls(**d)

    def save(self, path: str) -> None:
        with open(path, "w", encoding="utf-8") as f:
            f.write(self.to_json())

    @classmethod
    def load(cls, path: str) -> "RunLog":
        with open(path, encoding="utf-8") as f:
            return cls.from_json(f.read())

    def reproducible_view(self) -> dict:
        d = self._as_dict()
        d.pop("started_at")
        return d
