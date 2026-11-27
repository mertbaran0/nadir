"""Tek darbe (FRB) ayrıştırıcısı (küresel): DM × kutu genişliği ızgarasında en yüksek S/N'li olayı bulur (≥ eşik);
bileşen PARAMETRİKTİR (DM, t0, W, kanal başına genlik) ve aynı tamsayı gecikme kuralıyla yeniden üretilir.
Bağlı: moduller.rf.arama, moduller.rf.ayarlar, sentetik.fizik.
"""
from __future__ import annotations

from typing import Any, Mapping

import numpy as np

from cekirdek.zarf import payload_digest
from cekirdek.modul_arayuzu import Component, Decomposer, Provenance
from moduller.rf.arama import tek_darbe_ara
from moduller.rf.ayarlar import TEK_DARBE_SNR
from sentetik.fizik import dm_gecikme_s


def _kaymalar(dm: float, f_mhz, tsamp_s: float) -> np.ndarray:
    f = np.asarray(f_mhz, dtype=np.float64)
    return np.rint(dm_gecikme_s(dm, f, f[0]) / tsamp_s).astype(int)


def tek_darbe_uret(p: Mapping[str, Any]) -> np.ndarray:
    """Kanal c'de [t0 + kay_c, t0 + kay_c + w) aralığında genlikler[c]; kay dedispersiyonla aynı (en yakın tamsayı)."""
    f = p["f_mhz"]
    n_s = int(p["n_ornek"])
    t0, w = int(p["t0_ornek"]), int(p["w_ornek"])
    out = np.zeros((len(f), n_s))
    for c, k in enumerate(_kaymalar(float(p["dm"]), f, float(p["tsamp_s"]))):
        a, b = max(t0 + k, 0), min(t0 + k + w, n_s)
        if b > a:
            out[c, a:b] = float(p["genlikler"][c])
    return out


class TekDarbe(Decomposer):
    name = "tek_darbe"
    scope = "global"

    def __init__(self, geo):
        self.geo = geo
        self._onbellek: tuple | None = None

    def _ara(self, x):
        anahtar = payload_digest(np.ascontiguousarray(x))  # içerik özeti (toplam+köşe anahtarı bayat sonuç veriyordu)
        if not (self._onbellek and self._onbellek[0] == anahtar):
            self._onbellek = (anahtar, tek_darbe_ara(x, self.geo))
        return self._onbellek[1]

    def applicable(self, residual):
        b = self._ara(np.asarray(residual, dtype=np.float64))
        return b.snr >= TEK_DARBE_SNR, f"en iyi S/N {b.snr:.1f} (DM {b.dm:.1f})"

    def extract(self, residual, params):
        x = np.asarray(residual, dtype=np.float64)
        b = self._ara(x)
        n_s = x.shape[1]
        gen = []
        for c, k in enumerate(_kaymalar(b.dm, self.geo.f, self.geo.tsamp_s)):
            a, e = max(b.t0_ornek + k, 0), min(b.t0_ornek + k + b.w_ornek, n_s)
            gen.append(float(x[c, a:e].mean()) if e > a else 0.0)  # kutu genliğinin en küçük kareler kestirimi
        p = {"dm": b.dm, "t0_ornek": b.t0_ornek, "w_ornek": b.w_ornek, "snr": b.snr, "genlikler": gen,
             "tsamp_s": self.geo.tsamp_s, "f_mhz": list(self.geo.f_mhz), "n_ornek": n_s}
        return Component(params=p, provenance=Provenance(self.name, 0, 0, None), regenerate=tek_darbe_uret)
