"""Breakthrough Listen modülü (2a tür tanıma; 47b okuyucusu modül sözleşmesine bağlanır): HDF5 imzası ve kök CLASS =
FILTERBANK ile tanır (veri çözülmez), başlığı üst veri olarak verir, (zaman, kanal) dinamik tayfı okur; ayrıştırıcı: kanal
başına medyan (bant geçiş biçimi). Bağlı: numpy, pyfive, moduller.bl.okuyucu, cekirdek.
"""
from __future__ import annotations

import os
from datetime import datetime

import numpy as np

from cekirdek.modul_arayuzu import Component, Decomposer, Module, NoiseModel, Provenance, Recognition, Signature
from cekirdek.zarf import Envelope, FieldStatus, Identity, MetaField, sha256_file

HDF5_IMZA = b"\x89HDF\r\n\x1a\n"


def _bant_uret(p) -> np.ndarray:
    return np.tile(np.asarray(p["deger"], float), (int(p["T"]), 1))


class BantGecis(Decomposer):
    """Kanal başına zaman medyanı: bant geçiş biçimi ve sabit dar bant çizgileri (her taramada aynı)."""
    name = "bant_gecis"
    scope = "global"

    def applicable(self, residual):
        x = np.asarray(residual)
        return (x.ndim == 2 and x.shape[0] >= 3, "(zaman, kanal) ve ≥ 3 zaman")

    def extract(self, residual, params):
        x = np.asarray(residual, float)
        return Component({"deger": np.median(x, 0).tolist(), "T": x.shape[0]}, Provenance(self.name, 0, 0, None),
                         regenerate=_bant_uret)


class BLModulu(Module):
    name = "bl"
    version = "0.1.0"
    kind = "additive"

    def recognize(self, source: str) -> Recognition:
        if not (source.lower().endswith((".h5", ".hdf5")) and os.path.isfile(source)):
            return Recognition(0.0, "HDF5 dosyası değil")
        with open(source, "rb") as f:
            if f.read(8) != HDF5_IMZA:
                return Recognition(0.0, "HDF5 imzası yok")
        try:
            import pyfive
            h = pyfive.File(source)
            sinif = h.attrs.get("CLASS", b"")
            sinif = sinif.decode() if isinstance(sinif, bytes) else str(sinif)
            d = h["data"] if "data" in h else None
            alan = set(d.attrs.keys()) if d is not None else set()
        except Exception as e:
            return Recognition(0.0, f"HDF5 okunamadı: {type(e).__name__}")
        if sinif != "FILTERBANK" or d is None:
            return Recognition(0.0, f"CLASS = {sinif or 'yok'} (BL filterbank değil)")
        if not {"fch1", "foff", "tsamp", "nchans"} <= alan or len(d.shape) != 3:
            return Recognition(0.3, "FILTERBANK ama başlık alanları eksik")
        return Recognition(0.95, f"HDF5 FILTERBANK, {d.shape[0]} × {d.shape[2]} (zaman × kanal)")

    def ust_veri(self, source: str) -> dict:
        import pyfive
        a = pyfive.File(source)["data"].attrs
        g = lambda k: (a[k].decode() if isinstance(a[k], bytes) else a[k].item() if hasattr(a[k], "item") else a[k])  # noqa: E731
        bel = FieldStatus.DOCUMENTED
        return {"kaynak": MetaField(g("source_name"), bel, "başlık source_name"),
                "fch1_mhz": MetaField(float(g("fch1")), bel, "başlık fch1"),
                "foff_mhz": MetaField(float(g("foff")), bel, "başlık foff"),
                "tsamp_s": MetaField(float(g("tsamp")), bel, "başlık tsamp"),
                "tstart_mjd": MetaField(float(g("tstart")), bel, "başlık tstart"),
                "teleskop_id": MetaField(int(g("telescope_id")), bel, "başlık telescope_id (6 = GBT)")}

    def read(self, source: str, kanal: slice | None = None) -> Envelope:
        from moduller.bl.okuyucu import bl_oku
        _, x = bl_oku(source, kanal)
        ident = Identity(source, sha256_file(source), datetime.now().isoformat(timespec="seconds"), self.name, self.version)
        return Envelope(np.asarray(x, float), ident, self.ust_veri(source), ())

    def decomposers(self) -> list[Decomposer]:
        return [BantGecis()]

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
        return NoiseModel(float(1.4826 * np.median(np.abs(x - np.median(x)))), "MAD")

    def as_array(self, p):
        return np.asarray(p, float)

    def length(self, p):
        return int(np.asarray(p).shape[0])

    def take(self, p, sl):
        return np.asarray(p)[sl]

    def concat(self, parts):
        return np.concatenate([np.asarray(x, float) for x in parts], 0)

    def place(self, part, sl, total_length):
        part = np.asarray(part, float)
        out = np.zeros((total_length,) + part.shape[1:])
        out[sl] = part
        return out
