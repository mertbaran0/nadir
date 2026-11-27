"""Arka plan ayrıştırıcısı (yerel): kanal başına zaman boyunca yavaş taban (2 s kayan medyan) — bant geçirgen, kazanç
sürüklenmesi ve kırmızı gürültünün yavaş kısmı. Pencere en geniş darbenin ≥ 2.5 katı olduğundan darbeyi almaz.
Bağlı: moduller.rf.ortak, moduller.rf.ayarlar.
"""
from __future__ import annotations

import numpy as np

from cekirdek.modul_arayuzu import Component, Decomposer, Provenance
from moduller.rf.ayarlar import ARKA_PLAN_ESIK, ARKA_PLAN_PENCERE_S
from moduller.rf.ortak import kanal_gurultusu, kanal_kayan_medyan, kanal_kayan_medyan_maskeli


MASKE_SIGMA = 4.0   # keyfi, kalibre edilecek
MASKE_PAY_S = 0.1
MASKE_YUMUSATMA_S = 0.05


class ArkaPlan(Decomposer):
    name = "arka_plan"
    scope = "local"

    def __init__(self, geo):
        self.geo = geo
        self.pencere = max(int(round(ARKA_PLAN_PENCERE_S / geo.tsamp_s)), 3)

    def _taban(self, x) -> np.ndarray:
        """İki geçiş: (1) kayan medyan taban; (2) tabandan sonra kanal ortalamasında belirgin fazlalık (geniş darbe,
        patlama) varsa o zaman aralığı (+ 0.1 s pay) maskelenip taban yeniden kestirilir — geniş darbe tabanı
        kirletmesin (bağımsız inceleme bulgusu 8)."""
        x = np.asarray(x, dtype=np.float64)
        t1 = kanal_kayan_medyan(x, self.pencere)
        m = (x - t1).mean(axis=0)
        # Geniş darbe örnek başına zayıftır: fazlalık 50 ms kayan ortalamayla yumuşatılmış seride aranır.
        L = max(int(round(MASKE_YUMUSATMA_S / self.geo.tsamp_s)), 1)
        ms = np.convolve(m - np.median(m), np.ones(L) / L, mode="same")
        sig = 1.4826 * float(np.median(np.abs(ms - np.median(ms))))
        if sig == 0.0:
            return t1
        fazla = np.abs(ms - np.median(ms)) > MASKE_SIGMA * sig
        if not fazla.any():
            return t1
        pay = int(round(MASKE_PAY_S / self.geo.tsamp_s))
        maske = np.convolve(fazla.astype(float), np.ones(2 * pay + 1), mode="same") > 0
        if maske.mean() > 0.5:   # maske verinin yarısını aşıyorsa güvenilmez → maskesiz taban
            return t1
        return kanal_kayan_medyan_maskeli(x, self.pencere, maske)

    def applicable(self, residual):
        t = self._taban(residual)
        # kayan medyanın kendi istatistik gürültüsü: 1.2533·σ/√pencere (σ: kanal gürültüsü)
        esik = ARKA_PLAN_ESIK * 1.2533 * float(np.median(kanal_gurultusu(residual))) / np.sqrt(self.pencere)
        return bool(np.max(np.abs(t)) > esik), f"taban > {ARKA_PLAN_ESIK}σ (medyan gürültüsüne göre)"

    def extract(self, residual, params):
        return Component(params={"pencere_s": ARKA_PLAN_PENCERE_S}, provenance=Provenance(self.name, 0, 0, None),
                         data=self._taban(residual))
