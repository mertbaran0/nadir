"""RF imzaları (kural tabanlı yer tutucu; 6. dalda eğitilmiş model): bileşeni hangi ayrıştırıcının çıkardığına bakar.
Belirsiz durumları (ör. korunan olaylar) çekirdeğin BİLİNMİYOR yarışması taşır.
Bağlı: cekirdek.modul_arayuzu.
"""
from __future__ import annotations

import numpy as np

from cekirdek.modul_arayuzu import Component, Signature


DM_SIFIR_ESIGI = 2.0  # pc/cm³; altındaki tek darbe dispers sayılmaz (keyfi)


class RFImza(Signature):
    def __init__(self, ad: str, ayristirici: str):
        self.name = ad
        self.ayristirici = ayristirici

    def features(self, component: Component) -> np.ndarray:
        p = component.params
        return np.array([float(p.get("dm") or 0.0), float(p.get("periyot_s") or 0.0)])

    def match(self, component: Component) -> float:
        kaynak = component.provenance.decomposer
        # DM ≈ 0 "tek darbe": dispers değil → FRB mi geniş bant parazit mi belirsiz; ikisine yarım skor, BİLİNMİYOR yarışır
        dm = component.params.get("dm")
        if kaynak == "tek_darbe" and dm is not None and float(dm) < DM_SIFIR_ESIGI:
            return 0.5 if self.ayristirici in ("tek_darbe", "genis_parazit_korumali") else 0.0
        return 1.0 if kaynak == self.ayristirici else 0.0


RF_IMZALARI = [
    RFImza("arka_plan", "arka_plan"),
    RFImza("rfi_dar", "dar_parazit"),
    RFImza("rfi_genis", "genis_parazit_korumali"),
    RFImza("rfi_periyodik", "periyodik_parazit"),
    RFImza("frb_tek_darbe", "tek_darbe"),
    RFImza("pulsar", "pulsar"),
]
