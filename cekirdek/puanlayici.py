"""Ortak yapay zekânın arayüzü: kural tabanlı puanlayıcı, öğrenen puanlayıcı (6a) ve ikisinin birleşimi (23. dal).
Her bileşen için imzalar üzerinde olasılık dağılımı üretir; BİLİNMİYOR her zaman yarışır. Çekirdek döngüsü bunlardan
herhangi birini alır. Bağlı: cekirdek.modul_arayuzu.
"""
from __future__ import annotations

from abc import ABC, abstractmethod

import numpy as np

from cekirdek.modul_arayuzu import Component, Signature

UNKNOWN = "BILINMIYOR"


class Scorer(ABC):
    @abstractmethod
    def score(self, component: Component, signatures: list[Signature]) -> dict[str, float]:
        """Anahtarlar: tüm imza adları + UNKNOWN; değerler toplamı 1."""


class RuleBasedScorer(Scorer):
    """Yer tutucu: imzanın kural skoru ham olasılık; BİLİNMİYOR = 1 − en iyi eşleşme (en yakın imzaya uzaklık)."""

    def score(self, component: Component, signatures: list[Signature]) -> dict[str, float]:
        raw = {s.name: float(np.clip(s.match(component), 0.0, 1.0)) for s in signatures}
        best = max(raw.values(), default=0.0)
        raw[UNKNOWN] = 1.0 - best
        total = sum(raw.values())
        return {k: v / total for k, v in raw.items()}


def bonferroni(p: float, trials: int) -> float:
    """Deneme cezası: çok yöntem denendiyse tek bir 'anlamlı' sonucun değeri düşer."""
    return min(1.0, p * max(trials, 1))


class OgrenenPuanlayici(Scorer):
    """Eğitilmiş model (6a): bileşenin YALNIZ verisinden özellik çıkarır (provenance'a bakmaz).
    Dağılım = (1 − U)·softmax(logit / T); U = açık küme (Mahalanobis) BİLİNMİYOR payı. İmzası verilmeyen sınıfların
    payı da BİLİNMİYOR'a gider (sessizce başka imzaya aktarılmaz). Bağlı: cekirdek.ogrenme (paket: model_yukle çıktısı).
    """

    def __init__(self, ozellik_fn, paket: dict):
        self.ozellik_fn = ozellik_fn
        self.paket = paket

    def olasiliklar(self, x: np.ndarray) -> tuple[np.ndarray, float]:
        p = self.paket
        x = np.asarray(x, float).reshape(1, -1)
        if not np.all(np.isfinite(x)):
            return np.zeros(len(p["siniflar"])), 1.0
        z = p["olcek"].donustur(x)
        P = p["model"].olasilik(z, p["sicaklik"])[0]
        U = float(p["acik_kume"].bilinmiyor(z)[0])
        return P, U

    def score(self, component: Component, signatures: list[Signature]) -> dict[str, float]:
        P, U = self.olasiliklar(self.ozellik_fn(component))
        sinif_p = dict(zip(self.paket["siniflar"], (1.0 - U) * P))
        out = {s.name: float(sinif_p.get(s.name, 0.0)) for s in signatures}
        out[UNKNOWN] = max(0.0, 1.0 - sum(out.values()))
        total = sum(out.values())
        return {k: v / total for k, v in out.items()}


class BirlesikPuanlayici(Scorer):
    """Kural + öğrenen (23. dal). Kural tabanlı dağılım önce hesaplanır; kuralın en olası bilinen imzası öğrenenin
    kapsamındaysa (ör. FRB tek darbe / yanlış alarm), kuralın kapsamdaki imzalara verdiği toplam kütle öğrenenin dağılımına
    göre yeniden paylaştırılır; öğrenenin BİLİNMİYOR payı BİLİNMİYOR'a eklenir. Kapsam dışında dağılım kuralla birebir
    aynıdır (geriye uyum). Kuralın kendi BİLİNMİYOR payı hiçbir durumda azaltılmaz."""

    def __init__(self, kural: Scorer, ogrenen: Scorer, kapsam):
        self.kural = kural
        self.ogrenen = ogrenen
        self.kapsam = set(kapsam)

    def score(self, component: Component, signatures: list[Signature]) -> dict[str, float]:
        k = self.kural.score(component, signatures)
        bilinen = {a: v for a, v in k.items() if a != UNKNOWN}
        if not bilinen or max(bilinen, key=bilinen.get) not in self.kapsam:
            return k
        kutle = sum(v for a, v in bilinen.items() if a in self.kapsam)
        o = self.ogrenen.score(component, signatures)
        out = {a: (kutle * float(o.get(a, 0.0)) if a in self.kapsam else v) for a, v in k.items()}
        out[UNKNOWN] = k.get(UNKNOWN, 0.0) + kutle * float(o.get(UNKNOWN, 0.0))
        total = sum(out.values())
        return {a: v / total for a, v in out.items()}
