"""Oyuncak modül: .npz içindeki 1-B sinyali okur; sabit kaymayı (yerel) ve en güçlü sinüsü (küresel) ayırır.
Gerçek bir fizik alanı değildir; çekirdeğin tüm akışını (tanı, ayrıştırma, korunum, kova, günlük) uçtan uca sınamak için var.
Bağlı: cekirdek (zarf, modul_arayuzu); numpy.
"""
from __future__ import annotations

import os
from datetime import datetime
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
from cekirdek.zarf import Envelope, FieldStatus, Identity, MetaField, sha256_file


def periodogram_noise(x: np.ndarray) -> float:
    """Gürültü düzeyi: periyodogramın MEDYANINDAN. Birkaç frekans kutusunu kaplayan sinüs/kayma medyanı etkilemez.
    Beyaz gürültüde |X_k|² üstel dağılır; medyanı N·σ²·ln2'dir."""
    x = np.asarray(x, dtype=np.float64)
    x = x[np.isfinite(x)]
    if x.size < 8:
        return 0.0
    p = np.abs(np.fft.rfft(x - np.mean(x)))[1:-1] ** 2
    return float(np.sqrt(np.median(p) / (x.size * np.log(2.0))))


def sine_from_params(p: Mapping[str, Any]) -> np.ndarray:
    t = np.arange(int(p["n"])) / float(p["sample_rate"])
    return float(p["amp"]) * np.sin(2 * np.pi * float(p["freq"]) * t + float(p["phase"]))


def golden_min(fn, a: float, b: float, tol: float = 1e-10, max_iter: int = 200) -> float:
    """Altın oran araması: [a, b] aralığında tek tepeli bir fonksiyonun en küçüğünü bulur (scipy'siz)."""
    g = (np.sqrt(5.0) - 1.0) / 2.0
    c, d = b - g * (b - a), a + g * (b - a)
    fc, fd = fn(c), fn(d)
    for _ in range(max_iter):
        if abs(b - a) <= tol:
            break
        if fc < fd:
            b, d, fd = d, c, fc
            c = b - g * (b - a)
            fc = fn(c)
        else:
            a, c, fc = c, d, fd
            d = a + g * (b - a)
            fd = fn(d)
    return (a + b) / 2.0


def _prov(name: str) -> Provenance:
    return Provenance(name, 0, 0, None)  # çekirdek gerçek kökeni kendisi yazar


class OffsetRemover(Decomposer):
    name = "sabit_kayma_cikarici"
    scope = "local"

    def applicable(self, residual):
        x = np.asarray(residual, dtype=np.float64)
        return bool(abs(np.median(x)) > periodogram_noise(x)), "|medyan| > gürültü düzeyi"

    def extract(self, residual, params):
        x = np.asarray(residual, dtype=np.float64)
        m = float(np.median(x))
        return Component(params={"offset": m}, provenance=_prov(self.name), data=np.full(x.shape, m))


class SineRemover(Decomposer):
    """En güçlü periyodogram tepesini bulur; frekansı en küçük kareler hatasını en aza indirerek inceltir."""

    name = "sinus_cikarici"
    scope = "global"

    def __init__(self, sample_rate: float):
        self.sample_rate = sample_rate

    def applicable(self, residual):
        x = np.asarray(residual, dtype=np.float64)
        p = np.abs(np.fft.rfft(x - np.mean(x)))[1:] ** 2
        ok = bool(p.size and p.max() > 25.0 * np.median(p))
        return ok, "tepe gücü > 25 × medyan güç"

    @staticmethod
    def _fit(x: np.ndarray, t: np.ndarray, f: float) -> tuple[float, np.ndarray]:
        A = np.column_stack([np.sin(2 * np.pi * f * t), np.cos(2 * np.pi * f * t)])
        coef, *_ = np.linalg.lstsq(A, x, rcond=None)
        r = x - A @ coef
        return float(r @ r), coef

    def extract(self, residual, params):
        x = np.asarray(residual, dtype=np.float64)
        n = x.size
        t = np.arange(n) / self.sample_rate
        xc = x - np.mean(x)
        k = int(np.argmax(np.abs(np.fft.rfft(xc))[1:]) + 1)
        df = self.sample_rate / n
        f = float(golden_min(lambda fr: self._fit(xc, t, fr)[0], max(k - 1, 0.5) * df, (k + 1) * df))
        _, (a_sin, a_cos) = self._fit(xc, t, f)
        p = {"freq": f, "amp": float(np.hypot(a_sin, a_cos)), "phase": float(np.arctan2(a_cos, a_sin)),
             "n": n, "sample_rate": self.sample_rate}
        return Component(params=p, provenance=_prov(self.name), regenerate=sine_from_params)


class OffsetSignature(Signature):
    name = "sabit_kayma"

    def features(self, component):
        return np.array([float(component.params.get("offset", 0.0))])

    def match(self, component):
        return 1.0 if "offset" in component.params else 0.0


class SineSignature(Signature):
    name = "sinus"

    def features(self, component):
        return np.array([float(component.params.get("freq", 0.0)), float(component.params.get("amp", 0.0))])

    def match(self, component):
        return 1.0 if "freq" in component.params else 0.0


class ToyModule(Module):
    name = "oyuncak"
    version = "0.1.0"
    kind = "additive"

    def __init__(self, sample_rate: float = 100.0):
        self._sample_rate = sample_rate

    def recognize(self, source: str) -> Recognition:
        if not (source.endswith(".npz") and os.path.isfile(source)):
            return Recognition(0.0, ".npz dosyası değil")
        try:
            with np.load(source, allow_pickle=False) as f:
                ok = {"signal", "sample_rate"} <= set(f.files)
        except Exception as e:
            return Recognition(0.0, f"okunamadı: {e}")
        return Recognition(0.9 if ok else 0.0, "signal + sample_rate anahtarları" if ok else "anahtarlar eksik")

    def read(self, source: str) -> Envelope:
        with np.load(source, allow_pickle=False) as f:
            x = np.asarray(f["signal"], dtype=np.float64)
            sr = float(f["sample_rate"])
        self._sample_rate = sr
        ident = Identity(source, sha256_file(source), datetime.now().isoformat(timespec="seconds"),
                         self.name, self.version)
        meta = {
            "sample_rate": MetaField(sr, FieldStatus.DOCUMENTED, "dosyadaki sample_rate anahtarı"),
            "units": MetaField(None, FieldStatus.UNKNOWN, "dosyada birim bilgisi yok"),
        }
        return Envelope(x, ident, meta, ())

    def decomposers(self) -> list[Decomposer]:
        return [OffsetRemover(), SineRemover(self._sample_rate)]

    def signatures(self) -> list[Signature]:
        return [OffsetSignature(), SineSignature()]

    def subtract(self, residual, component):
        return np.asarray(residual, dtype=np.float64) - component.materialize()

    def combine(self, components, residual):
        total = np.array(residual, dtype=np.float64, copy=True)
        for c in components:
            total = total + c.materialize()
        return total

    def noise_model(self, data) -> NoiseModel:
        return NoiseModel(periodogram_noise(data), "periyodogram_medyani")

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
