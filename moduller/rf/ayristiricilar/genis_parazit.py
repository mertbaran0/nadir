"""Korumalı geniş bant parazit ayrıştırıcısı (yerel): sıfır-DM serisindeki aykırı olayları bulur; her olaya DİSPERSİYON
SINAVI uygular (en iyi DM>0 S/N'si DM 0'dakinden %10 yüksekse olay gökten olabilir → çıkarılmaz, korunur); kalan olaylarda
ZDMF ağırlıklarıyla (w_c·z) çıkarır; z = kanal ORTANCASI (ortalama değil). Basit ZDMF'nin düşük DM darbeleri silmesine karşı tasarlandı (Hombal ve ark. 2026).
Bağlı: moduller.rf.arama, moduller.rf.ayarlar.
"""
from __future__ import annotations

import numpy as np

from cekirdek.modul_arayuzu import Component, Decomposer, Provenance
from moduller.rf.arama import KABA_DM_LISTESI, _hazirla, dm_egrisi_yerel
from moduller.rf.ayarlar import ALT_BANT_GECIKME_ORNEK, ALT_BANT_PENCERE_S, DISPERSIYON_USTUNLUK, SIFIR_DM_SIGMA


def _olaylar(maske: np.ndarray) -> list[tuple[int, int]]:
    """Ardışık True örneklerini [t0, t1) olaylarına çevirir (1 örneklik boşluklar birleştirilir)."""
    idx = np.flatnonzero(maske)
    if idx.size == 0:
        return []
    kir = np.flatnonzero(np.diff(idx) > 2)
    bas = np.concatenate([[idx[0]], idx[kir + 1]])
    son = np.concatenate([idx[kir], [idx[-1]]]) + 1
    return list(zip(bas.tolist(), son.tolist()))


class GenisParazitKorumali(Decomposer):
    name = "genis_parazit_korumali"
    scope = "local"

    def __init__(self, geo, ustunluk: float | None = None, gecikme_esigi: float | None = None):
        self.geo = geo
        self.ustunluk = ustunluk            # None → ayarlar.DISPERSIYON_USTUNLUK (kalibrasyon için geçersiz kılınabilir)
        self.gecikme_esigi = gecikme_esigi  # None → ayarlar.ALT_BANT_GECIKME_ORNEK

    def olay_ozellikleri(self, x: np.ndarray):
        """Sıfır-DM olayları ve karar özellikleri: (kanal ortancası serisi z, [{t0, t1, s0, sdm, dm, gecikme}]).
        Kalibrasyon (6. dal) aynı özelliklerle farklı eşikleri dener."""
        # Kanal ORTANCASI: geniş bant parazit tüm kanallara vurur (ortanca yakalar); dispers darbe belirli bir anda
        # kanalların yalnız bir kısmındadır (W < bant kayması iken < %50) → ortancaya girmez. Ortalama onu da alırdı.
        # ARAMA ortalama serisinde (gürültüsü ortancanınkinden ~1.25 kat küçük → zayıf parazit kaçmaz); ÇIKARMA ortancayla.
        x = np.asarray(x, dtype=np.float64)
        z = np.median(x, axis=0)
        r, sig = _hazirla(x.mean(axis=0), self.geo.tsamp_s)
        if sig == 0.0:
            return z, []
        olaylar = _olaylar(np.abs(r) > SIFIR_DM_SIGMA * sig)
        if not olaylar:
            return z, []
        dmler = (0.0,) + KABA_DM_LISTESI
        e = dm_egrisi_yerel(x, self.geo, olaylar, dmler)
        ust, alt = self._yarilar(x)
        out = []
        for k, (t0, t1) in enumerate(olaylar):
            j = int(np.argmax(e[k, 1:])) + 1
            out.append({"t0": t0, "t1": t1, "s0": float(e[k, 0]), "sdm": float(e[k, j]), "dm": float(dmler[j]),
                        "gecikme": self._alt_bant_gecikmesi(ust, alt, t0, t1)})
        return z, out

    @staticmethod
    def korunur(s0: float, sdm: float, gecikme: float, ustunluk: float = None, gecikme_esigi: float = None) -> bool:
        """Koruma: (a) DM>0 açıkça daha güçlü, YA DA (b) alt yarı geç geliyor VE DM sınavı açıkça "DM 0" demiyor
        (geniş pencerede yoğun parazitin gürültüsü küçük sahte gecikmeler üretebilir; DM 0'da çok güçlü olan olay,
        gecikmesi ne olursa olsun parazittir)."""
        u = DISPERSIYON_USTUNLUK if ustunluk is None else ustunluk
        d = ALT_BANT_GECIKME_ORNEK if gecikme_esigi is None else gecikme_esigi
        return sdm > (1.0 + u) * s0 or (gecikme >= d and sdm >= (1.0 - u / 2) * s0)

    def _incele(self, x: np.ndarray):
        z, ozellik = self.olay_ozellikleri(x)
        cikar, koru = [], []
        for o in ozellik:
            if self.korunur(o["s0"], o["sdm"], o["gecikme"], self.ustunluk, self.gecikme_esigi):
                koru.append([o["t0"], o["t1"], o["dm"], o["s0"], o["sdm"], o["gecikme"]])
            else:
                cikar.append([o["t0"], o["t1"]])
        return z, cikar, koru

    def _yarilar(self, x: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        """Bandın üst ve alt yarısının yerel tabanı çıkarılmış ortalama serileri ve sağlam σ'ları."""
        h = x.shape[0] // 2
        out = []
        for parca in (x[:h], x[h:]):
            r, sig = _hazirla(parca.mean(axis=0), self.geo.tsamp_s)
            out.append((r, sig))
        return out[0], out[1]

    def _alt_bant_gecikmesi(self, ust, alt, t0: int, t1: int) -> float:
        """Alt yarının olay penceresindeki ağırlık merkezi − üst yarınınki (örnek). Dispers darbe: > 0 (alt yarı geç
        gelir); geniş bant parazit: ≈ 0 (iki yarıya aynı anda vurur → yoğun parazitte bile farkta birbirini götürür)."""
        (ru, su), (ra, sa) = ust, alt
        if su == 0 or sa == 0:
            return 0.0
        # Pencere ≥ 50 ms: bir darbenin küçük bir parçası olan olay da darbenin tamamını görsün (alt yarı geç gelir)
        n = max(t1 - t0, int(round(ALT_BANT_PENCERE_S / self.geo.tsamp_s)))
        a, b = max(t0 - n, 0), min(t1 + 2 * n + 2, ru.size)
        t = np.arange(a, b)
        wu = np.clip(ru[a:b] - 2 * su, 0, None)
        wa = np.clip(ra[a:b] - 2 * sa, 0, None)
        if wu.sum() <= 0 or wa.sum() <= 0:
            return 0.0
        return float((t * wa).sum() / wa.sum() - (t * wu).sum() / wu.sum())

    def applicable(self, residual):
        _, cikar, koru = self._incele(np.asarray(residual, dtype=np.float64))
        return bool(cikar), f"{len(cikar)} çıkarılacak, {len(koru)} korunan olay"

    def extract(self, residual, params):
        x = np.asarray(residual, dtype=np.float64)
        z, cikar, koru = self._incele(x)
        veri = np.zeros_like(x)
        if cikar:
            T = np.concatenate([np.arange(t0, t1) for t0, t1 in cikar])
            zt = z[T]
            w = (x[:, T] @ zt) / float(zt @ zt) if float(zt @ zt) > 0 else np.zeros(x.shape[0])
            veri[:, T] = np.outer(w, zt)
        return Component(params={"cikarilan_olaylar": cikar, "korunan_olaylar": koru},
                         provenance=Provenance(self.name, 0, 0, None), data=veri)
