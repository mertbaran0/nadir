"""Modül kayıt defteri: modülleri sözleşmeye göre denetleyip kaydeder ve "bu veri kimin?" yarışmasını yürütür.
Emin olunamayan durumda (düşük skor ya da beraberlik) tahmin etmez, "bilinmiyor" döner ve kararı insana bırakır.
Bağlı: cekirdek.modul_arayuzu, cekirdek.ayarlar.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from types import MappingProxyType
from typing import Literal, Mapping

from cekirdek import ayarlar
from cekirdek.modul_arayuzu import Module, Recognition

_SEMVER = re.compile(r"^\d+\.\d+\.\d+$")
_ADDITIVE_HELPERS = ("as_array", "length", "take", "concat", "place")


class ModuleContractError(Exception):
    """Modül, çekirdeğin sözleşmesine uymuyor."""


@dataclass(frozen=True)
class RecognitionOutcome:
    module: Module | None
    status: Literal["accepted", "unknown_low", "unknown_tie", "no_modules"]
    scores: Mapping[str, Recognition]


def _overrides(m: Module, attr: str) -> bool:
    return getattr(type(m), attr, None) is not getattr(Module, attr)


class Registry:
    def __init__(self) -> None:
        self._modules: dict[str, Module] = {}

    @property
    def modules(self) -> tuple[Module, ...]:
        return tuple(self._modules.values())

    def register(self, module: Module) -> None:
        if not isinstance(module, Module):
            raise ModuleContractError(f"Module örneği değil: {type(module).__name__}")
        name = getattr(module, "name", "")
        if not isinstance(name, str) or not name:
            raise ModuleContractError("modül adı boş olamaz")
        if not _SEMVER.match(str(getattr(module, "version", ""))):
            raise ModuleContractError(f"{name}: sürüm MAJOR.MINOR.PATCH biçiminde olmalı")
        kind = getattr(module, "kind", None)
        if kind == "additive":
            missing = [a for a in _ADDITIVE_HELPERS if not _overrides(module, a)]
            if missing:
                raise ModuleContractError(f"{name}: additive modülde eksik: {missing}")
        elif kind == "partition":
            if not _overrides(module, "item_ids"):
                raise ModuleContractError(f"{name}: partition modülde item_ids eksik")
        else:
            raise ModuleContractError(f"{name}: kind 'additive' ya da 'partition' olmalı, gelen {kind!r}")
        if name in self._modules:
            raise ModuleContractError(f"{name}: bu adla bir modül zaten kayıtlı")
        self._modules[name] = module

    def recognize(self, source: str) -> RecognitionOutcome:
        if not self._modules:
            return RecognitionOutcome(None, "no_modules", MappingProxyType({}))
        scores: dict[str, Recognition] = {}
        for name, m in self._modules.items():
            try:
                scores[name] = m.recognize(source)
            except Exception as e:  # bir modülün çökmesi yarışmayı durdurmaz
                scores[name] = Recognition(0.0, f"hata: {type(e).__name__}: {e}")
        ranked = sorted(scores.items(), key=lambda kv: kv[1].score, reverse=True)
        frozen = MappingProxyType(scores)
        best_name, best = ranked[0]
        if best.score < ayarlar.RECOGNITION_THRESHOLD:
            return RecognitionOutcome(None, "unknown_low", frozen)
        if len(ranked) > 1 and best.score - ranked[1][1].score < ayarlar.TIE_MARGIN:
            return RecognitionOutcome(None, "unknown_tie", frozen)
        return RecognitionOutcome(self._modules[best_name], "accepted", frozen)
