"""Periyodik parazit ayrıştırıcısı (küresel): sıfır-DM serisinde güçlü bir periyot (50 Hz şebeke, radar) bulur; aynı periyot
DM>0'da daha güçlüyse pulsar sayar ve dokunmaz. Bileşen = etkilenen kanallarda o periyotla katlanmış ortalama şablon.
Bağlı: moduller.rf.arama, moduller.rf.ortak, moduller.rf.ayarlar.
"""
from __future__ import annotations

import numpy as np

from cekirdek.modul_arayuzu import Component, Decomposer, Provenance
from moduller.rf.arama import KABA_DM_LISTESI, dedisperse, en_guclu_periyot, ince_frekans, katla, katlanmis_snr, _hazirla
from moduller.rf.ayarlar import PERIYODIK_DM_USTUNLUK
from moduller.rf.ortak import kanal_gurultusu


KANAL_ONEM_KAT = 5.0  # profil varyansı / beklenen gürültü varyansı eşiği (keyfi)


class PeriyodikParazit(Decomposer):
    name = "periyodik_parazit"
    scope = "global"

    def __init__(self, geo):
        self.geo = geo

    def _bul(self, x: np.ndarray):
        ts = self.geo.tsamp_s
        z = x.mean(axis=0)  # dar kanallardaki periyodik parazit kanal ortancasında görünmezdi
        b = en_guclu_periyot(z, ts)
        if b is None:
            return None, "güçlü periyot yok"
        P = 1.0 / ince_frekans(z, 1.0 / b[0], ts)
        s0 = katlanmis_snr(dedisperse(x, 0.0, self.geo), P, ts)
        sdm = max(katlanmis_snr(dedisperse(x, dm, self.geo), P, ts) for dm in KABA_DM_LISTESI)
        if sdm > (1.0 + PERIYODIK_DM_USTUNLUK) * s0:
            return None, f"P={P:.4g} s DM>0'da daha güçlü (pulsar olabilir)"
        return P, f"P={P:.4g} s DM 0'da"

    def applicable(self, residual):
        P, neden = self._bul(np.asarray(residual, dtype=np.float64))
        return P is not None, neden

    def extract(self, residual, params):
        x = np.asarray(residual, dtype=np.float64)
        P, _ = self._bul(x)
        veri = np.zeros_like(x)
        kanallar: list[int] = []
        if P is not None:
            profiller, kutular = [], None
            for c in range(x.shape[0]):
                r, _ = _hazirla(x[c], self.geo.tsamp_s)
                prof, kutular = katla(r, P, self.geo.tsamp_s)
                profiller.append(prof - prof.mean())
            # Kanal seçimi: katlanmış profil varyansı, o kanalın BEYAZ gürültüsünden beklenen kutu varyansına göre
            # (IQR sıralaması, kanalların çoğu etkilenince hiç kanal seçmiyordu — bağımsız inceleme bulgusu 3)
            say = float(np.bincount(kutular).mean())
            sig_c = kanal_gurultusu(x)
            beklenen = sig_c ** 2 / max(say, 1.0)
            var = np.array([np.var(p) for p in profiller])
            kanallar = np.flatnonzero(var > KANAL_ONEM_KAT * np.where(beklenen > 0, beklenen, np.inf)).tolist()
            for c in kanallar:
                veri[c] = profiller[c][kutular]
        return Component(params={"periyot_s": P, "kanallar": kanallar}, provenance=Provenance(self.name, 0, 0, None),
                         data=veri)
