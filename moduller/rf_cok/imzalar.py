"""Çok hüzmeli imzalar (kural tabanlı yer tutucu): rfi_ortak ← ortak_parazit, frb_cok_huzme ← gok_darbe. Ayrıştırılamayan
(kör nokta) aday içeren bileşen iki imzaya da yarım skor alır → BİLİNMİYOR yarışır.
Bağlı: cekirdek.modul_arayuzu.
"""
from __future__ import annotations

import numpy as np

from cekirdek.modul_arayuzu import Component, Signature


class RFCokImza(Signature):
    def __init__(self, ad: str, ayristirici: str):
        self.name = ad
        self.ayristirici = ayristirici

    def features(self, component: Component) -> np.ndarray:
        return np.array([float(component.params.get("dm") or 0.0)])

    def match(self, component: Component) -> float:
        kaynak = component.provenance.decomposer
        if kaynak not in ("ortak_parazit", "gok_darbe"):
            return 0.0
        belirsiz = any(not a.get("ayrisabilir", True) for a in component.params.get("adaylar", []))
        if belirsiz:
            return 0.5
        return 1.0 if kaynak == self.ayristirici else 0.0


RF_COK_IMZALARI = [RFCokImza("rfi_ortak", "ortak_parazit"), RFCokImza("frb_cok_huzme", "gok_darbe")]
