"""Pulsar ayrıştırıcısı (küresel): DM ızgarasında (kaba-ince) dedispersiyon + FFT harmonik toplamıyla en güçlü periyodu ve
DM'i bulur (DM>0 şartı), frekansı katlamayla inceltir; bileşen = her kanalda kendi gecikmesiyle katlanmış profil şablonu.
FFA yok (uzun periyotta daha duyarlı; ertelendi). Bağlı: moduller.rf.arama, sentetik.fizik.
"""
from __future__ import annotations

import numpy as np

from cekirdek.zarf import payload_digest
from cekirdek.modul_arayuzu import Component, Decomposer, Provenance
from moduller.rf.arama import (_hazirla, dedisperse, dm_izgarasi, en_guclu_periyot, ince_frekans, katla, katlanmis_snr,
                              periyot_duzelt)
from moduller.rf.ayarlar import KABA_KAT
from sentetik.fizik import dm_gecikme_s


class Pulsar(Decomposer):
    name = "pulsar"
    scope = "global"

    def __init__(self, geo):
        self.geo = geo
        self._onbellek: tuple | None = None

    def _ara(self, x: np.ndarray):
        anahtar = payload_digest(np.ascontiguousarray(x))  # içerik özeti (toplam+köşe anahtarı bayat sonuç veriyordu)
        if self._onbellek and self._onbellek[0] == anahtar:
            return self._onbellek[1]
        ts = self.geo.tsamp_s
        g = dm_izgarasi(self.geo)

        def dene(i):
            b = en_guclu_periyot(dedisperse(x, g[i], self.geo), ts)
            return (b[1] if b else 0.0, i, b[0] if b else None)

        kaba = [dene(i) for i in range(0, g.size, KABA_KAT)]
        j = max(kaba)[1]
        en = max([dene(i) for i in range(max(j - KABA_KAT, 0), min(j + KABA_KAT + 1, g.size))] + kaba)
        sonuc = None
        if en[2] is not None and g[en[1]] > 0:
            dm = float(g[en[1]])
            seri = dedisperse(x, dm, self.geo)
            P0 = periyot_duzelt(seri, en[2], ts)
            P = 1.0 / ince_frekans(seri, 1.0 / P0, ts)
            # DM'i katlanmış S/N ile incelt: FFT gücü DM'e karşı çok yayvan, katlanmış profil daha keskin
            yakin = g[np.abs(g - dm) <= max(KABA_KAT * (g[1] - g[0]) * 4, 1.0)]
            dm = float(max(yakin, key=lambda d: katlanmis_snr(dedisperse(x, float(d), self.geo), P, ts)))
            P = 1.0 / ince_frekans(dedisperse(x, dm, self.geo), 1.0 / P, ts)
            sonuc = (P, dm)
        self._onbellek = (anahtar, sonuc)
        return sonuc

    def applicable(self, residual):
        s = self._ara(np.asarray(residual, dtype=np.float64))
        return s is not None, "DM>0'da güçlü periyot" if s else "pulsar yok"

    def extract(self, residual, params):
        x = np.asarray(residual, dtype=np.float64)
        s = self._ara(x)
        veri = np.zeros_like(x)
        P = dm = None
        if s is not None:
            P, dm = s
            gec = dm_gecikme_s(dm, self.geo.f, self.geo.f[0])
            for c in range(x.shape[0]):
                r, _ = _hazirla(x[c], self.geo.tsamp_s)
                prof, kutu = katla(r, P, self.geo.tsamp_s, kayma_s=float(gec[c]))
                veri[c] = (prof - np.median(prof))[kutu]
        return Component(params={"periyot_s": P, "dm": dm}, provenance=Provenance(self.name, 0, 0, None), data=veri)
