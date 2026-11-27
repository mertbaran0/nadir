"""Parçacık alan paketi (17. dal, ikinci alan): CMS iki-müon olaylarının değişmez kütle histogramını çekirdeğin
"toplanabilir" (additive) modülü olarak sunar. Bileşenler: pürüzsüz zemin ve her tümsek için bir Gauss; imzalar: PDG
parçacıkları ve zemin; BİLİNMİYOR çekirdeğin puanlayıcısında her zaman yarışır. Çekirdek hiç değiştirilmedi — FRB
modülüyle aynı döngü, korunum ve kovalar. Bağlı: cekirdek (zarf, modul_arayuzu), moduller.parcacik.tumsek.
"""
from __future__ import annotations

import os
from datetime import datetime
from typing import Any, Mapping

import numpy as np

from cekirdek.modul_arayuzu import Component, Decomposer, Module, NoiseModel, Provenance, Recognition, Signature
from cekirdek.zarf import Envelope, FieldStatus, Identity, MetaField, sha256_file
from moduller.parcacik import tumsek as T


def _prov(ad: str) -> Provenance:
    return Provenance(ad, 0, 0, None)


def _gauss(p: Mapping[str, Any]) -> np.ndarray:
    return float(p["A"]) * np.exp(-0.5 * ((T.MERKEZ - np.log(float(p["m"]))) / float(p["sigma_ln"])) ** 2)


class ZeminCikarici(Decomposer):
    """Pürüzsüz zemin (kayan medyan); kalıntıda zemin hâlâ duruyorsa (medyan sayım > 3) uygulanır."""
    name = "zemin"
    scope = "global"

    def applicable(self, residual):
        return bool(np.median(np.asarray(residual, float)) > 3.0), "kalıntının medyanı > 3 sayım"

    def extract(self, residual, params):
        b = T.zemin(np.asarray(residual, float))
        return Component(params={"tur": "zemin"}, provenance=_prov(self.name), data=b)


class TumsekCikarici(Decomposer):
    """En büyük z'li tümseği Gauss olarak çıkarır (genlik en küçük kareler); z eşiğin altındaysa uygulanmaz.
    z'nin paydası (Poisson varyansı) okunan histogramın zemininden — modül okurken saklar."""
    name = "tumsek"
    scope = "global"

    def __init__(self, modul: "ParcacikModulu"):
        self.m = modul

    def _en(self, r):
        z = T.tara(np.asarray(r, float) + self.m.b0, self.m.b0)   # tara(n, b) zaten n − b alır
        g, i = np.unravel_index(int(np.argmax(z)), z.shape)
        return float(z[g, i]), int(g), int(i)

    def applicable(self, residual):
        if np.median(np.asarray(residual, float)) > 3.0:
            return False, "önce zemin"
        z, _, _ = self._en(residual)
        return bool(z >= self.m.esik), f"en büyük z ≥ {self.m.esik:.2f}"

    def extract(self, residual, params):
        r = np.asarray(residual, float)
        z, g, i = self._en(r)
        s = T.GENISLIKLER[g]
        k = np.exp(-0.5 * ((T.MERKEZ - T.MERKEZ[i]) / s) ** 2)
        A = float((k @ r) / (k @ k))
        p = {"tur": "tumsek", "m": float(np.exp(T.MERKEZ[i])), "sigma_ln": float(s), "A": A, "z": z}
        return Component(params=p, provenance=_prov(self.name), regenerate=_gauss)


class ParcacikImzasi(Signature):
    def __init__(self, ad: str, m0: float):
        self.name, self.m0 = ad, m0

    def features(self, component):
        return np.array([np.log(float(component.params.get("m", 1.0)))])

    def match(self, component):
        if component.params.get("tur") != "tumsek":
            return 0.0
        d = (np.log(float(component.params["m"])) - np.log(self.m0)) / float(component.params["sigma_ln"])
        return float(np.exp(-0.5 * (d / 2.0) ** 2)) if abs(d) <= 2.0 else 0.0   # 2σ dışında eşleşme yok


class ZeminImzasi(Signature):
    name = "zemin"

    def features(self, component):
        return np.array([0.0])

    def match(self, component):
        return 1.0 if component.params.get("tur") == "zemin" else 0.0


class ParcacikModulu(Module):
    name = "parcacik_iki_muon"
    version = "0.1.0"
    kind = "additive"

    def __init__(self, esik: float = 6.0):
        self.esik = float(esik)
        self.b0 = np.ones(T.N_KUTU)

    # tanı ve okuma
    def recognize(self, source: str) -> Recognition:
        if not (source.endswith(".csv") and os.path.isfile(source)):
            return Recognition(0.0, ".csv değil")
        with open(source, encoding="ascii", errors="replace") as f:
            bas = {h.strip() for h in f.readline().split(",")}
        ok = {"E1", "px1", "E2", "px2", "Q1", "Q2", "M"} <= bas
        return Recognition(0.9 if ok else 0.0, "iki-müon sütunları" if ok else "sütunlar eksik")

    def zarf_histogramdan(self, n: np.ndarray, kaynak: str) -> Envelope:
        n = np.asarray(n, float)
        self.b0 = T.zemin(n)
        ident = Identity(kaynak, "", datetime.now().isoformat(timespec="seconds"), self.name, self.version)
        meta = {"kutu": MetaField(T.N_KUTU, FieldStatus.DOCUMENTED, "ln m ızgarası 2–110 GeV"),
                "birim": MetaField("olay / kutu", FieldStatus.DOCUMENTED, "sayım")}
        return Envelope(n, ident, meta, ())

    def read(self, source: str) -> Envelope:
        d = T.oku(source)
        n = T.histogram(d["M"][T.zit_yuk(d)])
        z = self.zarf_histogramdan(n, source)
        return Envelope(z.payload, Identity(source, sha256_file(source), z.identity.read_time, self.name, self.version),
                        z.meta, ())

    def denetle(self, source: str) -> dict:
        """A0 tür profili (45. dal): CSV sütunlarını fizikle denetler (moduller.parcacik.denetim)."""
        from moduller.parcacik.denetim import parcacik_denetimleri
        return parcacik_denetimleri(T.oku(source))

    # ayrıştırıcılar ve imzalar
    def decomposers(self) -> list[Decomposer]:
        return [ZeminCikarici(), TumsekCikarici(self)]

    def signatures(self) -> list[Signature]:
        return [ZeminImzasi()] + [ParcacikImzasi(a, m) for a, m in T.PDG.items()]

    # korunum
    def subtract(self, residual, component):
        return np.asarray(residual, float) - component.materialize()

    def combine(self, components, residual):
        t = np.array(residual, dtype=np.float64, copy=True)
        for c in components:
            t = t + c.materialize()
        return t

    def noise_model(self, data) -> NoiseModel:
        x = np.asarray(data, float)
        d = np.diff(x)
        return NoiseModel(float(1.4826 * np.median(np.abs(d - np.median(d))) / np.sqrt(2)), "ardışık fark MAD")

    def kalinti_gurultu_mu(self, residual):
        r = np.asarray(residual, float)
        if np.median(r) > 3.0:
            return False
        z = T.tara(r + self.b0, self.b0)
        return bool(z.max() < self.esik)

    def bilesen_onemi(self, component, residual):
        return float(component.params.get("z", np.inf))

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
