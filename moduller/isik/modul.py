"""Kepler ışık eğrisi modülü (2a tür tanıma; 47c/49'un okuyucusu modül sözleşmesine bağlanır): FITS başlığından tanır
(TELESCOP = Kepler ve LIGHTCURVE tablosu), PDCSAP akısını okur (kalite ≠ 0 ve sonsuz kadanslar kayıp olarak yazılır),
kayan medyan tabanı ayrıştırıcısı ve MAD gürültü modeli verir. Bağlı: numpy, astropy.io.fits (yalnız okuma), cekirdek.
"""
from __future__ import annotations

import os
from datetime import datetime

import numpy as np

from cekirdek.modul_arayuzu import Component, Decomposer, Module, NoiseModel, Provenance, Recognition, Signature
from cekirdek.zarf import Envelope, FieldStatus, Identity, LossEntry, MetaField, sha256_file


def _taban(x: np.ndarray, pencere: int) -> np.ndarray:
    from moduller.rf.periyodiklik import taban_cikar
    return taban_cikar(np.asarray(x, float), pencere)


def _taban_uret(p) -> np.ndarray:
    return np.asarray(p["deger"], float)


class TabanAyristirici(Decomposer):
    """Yavaş değişen yıldız/alet tabanı: kayan medyan (pencere ≈ 1 gün = 49 uzun kadans)."""
    name = "taban"
    scope = "global"

    def param_grid(self):
        return [{"pencere": 49}]

    def applicable(self, residual):
        return (np.asarray(residual).size >= 3 * 49, "yeterli kadans" if np.asarray(residual).size >= 147 else "çok kısa")

    def extract(self, residual, params):
        b = _taban(residual, int(params["pencere"]))
        return Component({"deger": b.tolist(), "pencere": int(params["pencere"])},
                         Provenance(self.name, 0, 0, None), regenerate=_taban_uret)


class KeplerModulu(Module):
    name = "isik_kepler"
    version = "0.1.0"
    kind = "additive"

    def recognize(self, source: str) -> Recognition:
        if not (source.lower().endswith((".fits", ".fit", ".fits.gz")) and os.path.isfile(source)):
            return Recognition(0.0, "FITS dosyası değil")
        try:
            from astropy.io import fits
            with fits.open(source, memmap=True) as h:
                tel = str(h[0].header.get("TELESCOP", "")).strip()
                tablo = len(h) > 1 and str(h[1].header.get("EXTNAME", "")).upper() == "LIGHTCURVE"
                sut = set(h[1].columns.names) if tablo else set()
        except Exception as e:
            return Recognition(0.0, f"FITS okunamadı: {type(e).__name__}")
        if tel != "Kepler":
            return Recognition(0.0, f"TELESCOP = {tel or 'yok'} (Kepler değil)")
        if not tablo or not {"TIME", "PDCSAP_FLUX", "SAP_QUALITY"} <= sut:
            return Recognition(0.2, "Kepler FITS ama ışık eğrisi tablosu yok")
        return Recognition(0.95, "TELESCOP = Kepler, LIGHTCURVE tablosu (TIME, PDCSAP_FLUX, SAP_QUALITY)")

    def ust_veri(self, source: str) -> dict:
        from astropy.io import fits
        with fits.open(source, memmap=True) as h:
            b = h[0].header
            return {"kic": MetaField(int(b.get("KEPLERID", 0)), FieldStatus.DOCUMENTED, "FITS başlığı KEPLERID"),
                    "ceyrek": MetaField(int(b.get("QUARTER", -1)), FieldStatus.DOCUMENTED, "FITS başlığı QUARTER"),
                    "modul": MetaField(int(b.get("MODULE", -1)), FieldStatus.DOCUMENTED, "FITS başlığı MODULE (CCD)"),
                    "birim": MetaField("e⁻/s", FieldStatus.DOCUMENTED, "PDCSAP_FLUX")}

    def read(self, source: str) -> Envelope:
        from astropy.io import fits
        with fits.open(source, memmap=True) as h:
            d = h[1].data
            f = np.array(d["PDCSAP_FLUX"], float)
            iyi = (np.asarray(d["SAP_QUALITY"]) == 0) & np.isfinite(f) & np.isfinite(np.asarray(d["TIME"], float))
        kayip = (LossEntry("kalite", f"{int((~iyi).sum())} kadans kalite ≠ 0 ya da sonlu değil; dışarıda", ~iyi),)
        ident = Identity(source, sha256_file(source), datetime.now().isoformat(timespec="seconds"), self.name, self.version)
        return Envelope(f[iyi], ident, self.ust_veri(source), kayip)

    def decomposers(self) -> list[Decomposer]:
        return [TabanAyristirici()]

    def signatures(self) -> list[Signature]:
        return []

    def subtract(self, residual, component):
        return np.asarray(residual, float) - component.materialize()

    def combine(self, components, residual):
        t = np.array(residual, float, copy=True)
        for c in components:
            t = t + c.materialize()
        return t

    def noise_model(self, data) -> NoiseModel:
        x = np.asarray(data, float)
        return NoiseModel(float(1.4826 * np.median(np.abs(np.diff(x)))) / np.sqrt(2), "ardışık fark MAD")

    def as_array(self, p):
        return np.asarray(p, float)

    def length(self, p):
        return int(np.asarray(p).shape[0])

    def take(self, p, sl):
        return np.asarray(p)[sl]

    def concat(self, parts):
        return np.concatenate([np.asarray(x, float) for x in parts])

    def place(self, part, sl, total_length):
        out = np.zeros(total_length)
        out[sl] = part
        return out
