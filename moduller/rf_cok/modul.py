"""Çok hüzmeli RF modülü: yük (n_huzme, n_kanal, n_ornek); hüzmeler aynı gökyüzüne farklı yönlerden bakar. Parazit ile gök
kaynağını hüzme desenini kullanarak ortak ayrıştırır (G1, "bakış açısı değiştirme") ve ayrıştırılamayanı raporlar.
Çekirdeğe dokunmadan yeni bir modül olarak eklenir. Bağlı: cekirdek, moduller.rf.ortak, sentetik.fizik.
"""
from __future__ import annotations

import json
import os
from dataclasses import dataclass
from datetime import datetime

import numpy as np

from cekirdek.modul_arayuzu import Decomposer, Module, NoiseModel, Recognition, Signature
from cekirdek.zarf import Envelope, FieldStatus, Identity, LossEntry, MetaField, sha256_file
from moduller.rf.ortak import kanal_gurultusu
from sentetik.fizik import huzme_konumlari


@dataclass(frozen=True)
class RFCokGeometri:
    tsamp_s: float
    f_mhz: tuple[float, ...]
    konumlar: np.ndarray        # (n_huzme, 2) derece
    sigma_b: float              # Gauss hüzme deseni genişliği (derece)

    @property
    def f(self) -> np.ndarray:
        return np.asarray(self.f_mhz, dtype=np.float64)

    @property
    def n_huzme(self) -> int:
        return int(self.konumlar.shape[0])

    def G(self, theta) -> np.ndarray:
        """Konumu θ olan gök kaynağının hüzme kazançları."""
        return np.exp(-np.sum((np.asarray(theta, float) - self.konumlar) ** 2, axis=1) / (2 * self.sigma_b**2))

    def tek(self):
        """Tek hüzmeli RF araçları için geometri (frekans/zaman)."""
        from moduller.rf.modul import RFGeometri
        return RFGeometri(self.tsamp_s, self.f_mhz)


def _uretim(source: str) -> dict | None:
    p = os.path.join(source, "uretim.json")
    if os.path.isdir(source) and os.path.isfile(p) and os.path.isfile(os.path.join(source, "veri.npz")):
        with open(p, encoding="utf-8") as f:
            return json.load(f)
    return None


class RFCokHuzmeModule(Module):
    name = "rf_cok"
    version = "0.1.0"
    kind = "additive"

    def __init__(self) -> None:
        self.geometri: RFCokGeometri | None = None

    def recognize(self, source: str) -> Recognition:
        u = _uretim(source)
        if u is None:
            return Recognition(0.0, "çok hüzmeli sentetik klasör değil")
        n = int((u["ayar"].get("huzme") or {}).get("n", 1))
        if n < 2:
            return Recognition(0.0, "tek hüzme: ortak ayrıştırma için en az 2 hüzme gerekir")
        return Recognition(0.95, f"{n} hüzmeli sentetik klasör")

    def read(self, source: str) -> Envelope:
        u = _uretim(source)
        if u is None:
            raise ValueError("okunamadı: çok hüzmeli sentetik klasör değil")
        o, h = u["ayar"]["olcek"], u["ayar"]["huzme"]
        n_c = int(o["n_kanal"])
        foff = -(o["f_ust_mhz"] - o["f_alt_mhz"]) / n_c
        fch1 = o["f_ust_mhz"] + foff / 2
        konum = huzme_konumlari(int(h["n"]), float(h["aralik_derece"]))
        self.geometri = RFCokGeometri(float(o["tsamp_s"]), tuple(fch1 + foff * i for i in range(n_c)), konum,
                                      float(h["sigma_b_derece"]))
        with np.load(os.path.join(source, "veri.npz")) as z:
            x = np.asarray(z["veri"], dtype=np.float64)
        kayip = []
        kp = os.path.join(source, "katmanlar.npz")
        if os.path.isfile(kp):
            with np.load(kp) as z:
                if "maske_kirpma" in z.files:
                    kayip.append(LossEntry("kirpma", "ADC doyması (üreteç)", z["maske_kirpma"]))
        meta = {
            "tsamp": MetaField(float(o["tsamp_s"]), FieldStatus.DOCUMENTED, "uretim.json"),
            "huzme_sayisi": MetaField(int(h["n"]), FieldStatus.DOCUMENTED, "uretim.json"),
            "huzme_konumlari": MetaField(konum.tolist(), FieldStatus.DOCUMENTED, "uretim.json (huzme_konumlari)"),
            "sigma_b": MetaField(float(h["sigma_b_derece"]), FieldStatus.DOCUMENTED, "uretim.json"),
            "birim": MetaField(None, FieldStatus.UNKNOWN, "akı birimi kaydedilmemiş"),
        }
        ident = Identity(source, sha256_file(os.path.join(source, "veri.npz")),
                         datetime.now().isoformat(timespec="seconds"), self.name, self.version)
        return Envelope(x, ident, meta, tuple(kayip))

    def decomposers(self) -> list[Decomposer]:
        if self.geometri is None:
            raise RuntimeError("geometri yok: önce read() çağrılmalı")
        from moduller.rf_cok.ayristiricilar import GokDarbe, OrtakParazit
        return [OrtakParazit(self.geometri), GokDarbe(self.geometri)]

    def signatures(self) -> list[Signature]:
        from moduller.rf_cok.imzalar import RF_COK_IMZALARI
        return list(RF_COK_IMZALARI)

    # Çekirdek kancaları: gök darbesi örnek başına gürültünün altındadır; karar aday araması ve ortak bileşenle verilir
    def kalinti_gurultu_mu(self, residual) -> bool:
        from moduller.rf_cok.ayristiricilar import GokDarbe, OrtakParazit
        x = np.asarray(residual, dtype=np.float64)
        return not OrtakParazit(self.geometri).applicable(x)[0] and not GokDarbe(self.geometri).applicable(x)[0]

    def bilesen_onemi(self, component, residual) -> float:
        from moduller.rf.arama import dedisperse
        from moduller.rf.ayarlar import KUTU_IZGARASI
        c = np.asarray(component.materialize(), dtype=np.float64)
        dm = float(component.params.get("dm") or 0.0)
        sig = self.noise_model(residual).level * np.sqrt(c.shape[1])
        if sig == 0.0:
            return float("inf") if np.any(c) else 0.0
        en = 0.0
        for k in range(c.shape[0]):
            S = np.concatenate([[0.0], np.cumsum(dedisperse(c[k], dm, self.geometri.tek()))])
            for w in KUTU_IZGARASI:
                if w >= S.size - 1:
                    break
                en = max(en, float(np.abs(S[w:] - S[:-w]).max() / (sig * np.sqrt(w))))
        return en

    def subtract(self, residual, component):
        return np.asarray(residual, dtype=np.float64) - component.materialize()

    def combine(self, components, residual):
        toplam = np.array(residual, dtype=np.float64, copy=True)
        for c in components:
            toplam = toplam + c.materialize()
        return toplam

    def noise_model(self, data) -> NoiseModel:
        x = np.asarray(data, dtype=np.float64)
        return NoiseModel(float(np.median([np.nanmedian(kanal_gurultusu(x[k])) for k in range(x.shape[0])])),
                          "mad_fark_huzme_medyani")

    def as_array(self, p):
        return np.asarray(p, dtype=np.float64)

    def length(self, p):
        return int(np.asarray(p).shape[2])

    def take(self, p, sl):
        return np.asarray(p)[:, :, sl]

    def concat(self, parts):
        return np.concatenate([np.asarray(x, dtype=np.float64) for x in parts], axis=2)

    def place(self, part, sl, total_length):
        part = np.asarray(part, dtype=np.float64)
        out = np.zeros(part.shape[:2] + (total_length,))
        out[:, :, sl] = part
        return out
