"""Dar bant parazit ayrıştırıcısı (yerel): kanal istatistiklerinden (komşulara göre seviye, yayılım, lag-1 öz-ilinti /
IQRM'nin ACF1'i) IQR aykırısı kanalları bulur; bileşen = o kanallarda kısa kayan medyanla kestirilen parazit seviyesi.
Dispers darbe tek kanalda kısa sürdüğünden medyana girmez. Bağlı: moduller.rf.ortak, moduller.rf.ayarlar.
"""
from __future__ import annotations

import numpy as np

from cekirdek.modul_arayuzu import Component, Decomposer, Provenance
from moduller.rf.ayarlar import DAR_PARAZIT_PENCERE_S, IQR_K
from moduller.rf.ortak import iqr_aykiri, kanal_kayan_medyan
from sentetik.olcum import kayan_medyan

KOMSU_KANAL = 9


def _acf1(x: np.ndarray) -> np.ndarray:
    r = x - np.median(x, axis=1, keepdims=True)
    pay = np.sum(r[:, :-1] * r[:, 1:], axis=1)
    payda = np.sum(r * r, axis=1)
    return np.where(payda > 0, pay / np.where(payda > 0, payda, 1.0), 0.0)


def aykiri_kanallar(x: np.ndarray) -> np.ndarray:
    x = np.asarray(x, dtype=np.float64)
    seviye = np.median(x, axis=1)
    seviye = np.abs(seviye - kayan_medyan(seviye, KOMSU_KANAL))
    yayilim = 1.4826 * np.median(np.abs(x - np.median(x, axis=1, keepdims=True)), axis=1)
    yayilim = yayilim - kayan_medyan(yayilim, KOMSU_KANAL)
    a = _acf1(x)
    return np.flatnonzero(iqr_aykiri(seviye, IQR_K) | iqr_aykiri(yayilim, IQR_K) | iqr_aykiri(a, IQR_K))


class DarParazit(Decomposer):
    name = "dar_parazit"
    scope = "local"

    def __init__(self, geo):
        self.geo = geo
        self.pencere = max(int(round(DAR_PARAZIT_PENCERE_S / geo.tsamp_s)), 3)

    def applicable(self, residual):
        k = aykiri_kanallar(residual)
        return bool(k.size), f"{k.size} aykırı kanal"

    def extract(self, residual, params):
        x = np.asarray(residual, dtype=np.float64)
        k = aykiri_kanallar(x)
        veri = np.zeros_like(x)
        if k.size:
            veri[k] = kanal_kayan_medyan(x[k], self.pencere)
        return Component(params={"kanallar": k.tolist(), "istatistik": "seviye+yayilim+acf1"},
                         provenance=Provenance(self.name, 0, 0, None), data=veri)
