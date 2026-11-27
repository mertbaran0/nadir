"""Aday çevresinden kesit alma ve sentetik darbe ekleme (aday sınıflandırıcının eğitimi için). Kesit: parça oku → 8×
seyrelt → kanal başına sağlam normalleştirme → (ters yönse zamanı çevir) → (isteğe bağlı darbe ekle) → ZDMF → maskeli
kanallar 0. Ekleme temizlemeden ÖNCE yapılır: gerçek darbe de temizlemeden geçer. Orijinal dosya değişmez (yalnız bellekte).
Bağlı: gercek.tarama, moduller.rf.arama, sentetik.fizik, kiyas.yontemler.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from gercek.tarama import SEYRELTME, normallestir, seyrelt
from kiyas.yontemler import zdmf
from moduller.rf.arama import ADAY_KUTULARI, dedisperse
from moduller.rf.modul import RFGeometri
from sentetik.fizik import dm_gecikme_s


@dataclass(frozen=True)
class EklenenDarbe:
    dm: float
    merkez_ornek: int     # bandın tepesindeki varış (seyreltilmiş örnek, kesit içinde)
    w_s: float            # FWHM
    f_merkez_mhz: float   # Gauss bant zarfı merkezi
    fwhm_mhz: float
    snr: float            # hedef ideal kutu S/N


def ham_kesit(dosya, t0_s: float, t1_s: float) -> tuple[np.ndarray, RFGeometri]:
    g = dosya.geometri
    bas = max(int(np.floor(t0_s / g.tsamp_s)), 0)
    n = int(np.ceil((t1_s - t0_s) / g.tsamp_s))
    return seyrelt(dosya.parca(bas, n), SEYRELTME), RFGeometri(g.tsamp_s * SEYRELTME, g.f_mhz)


def darbe_ekle(sablon: np.ndarray, geo: RFGeometri, maske: np.ndarray, d: EklenenDarbe) -> np.ndarray:
    """Eklenecek darbe deseni (σ = 1 birimde); ideal kutu S/N'si d.snr olacak biçimde ölçeklenir."""
    n_c, n = sablon.shape
    t = np.arange(n)[None, :]
    merkez = d.merkez_ornek + dm_gecikme_s(d.dm, geo.f, geo.f[0])[:, None] / geo.tsamp_s
    sig_t = max(d.w_s / 2.3548 / geo.tsamp_s, 0.3)
    zarf = np.exp(-0.5 * ((geo.f - d.f_merkez_mhz) / (d.fwhm_mhz / 2.3548)) ** 2) * maske
    P = zarf[:, None] * np.exp(-0.5 * ((t - merkez) / sig_t) ** 2)
    s = dedisperse(P, d.dm, geo)
    S = np.concatenate([[0.0], np.cumsum(s)])
    n_akt = max(int(maske.sum()), 1)
    ideal = max(float((S[w:] - S[:-w]).max()) / np.sqrt(n_akt * w) for w in ADAY_KUTULARI if w < n)
    return P * (d.snr / ideal) if ideal > 0 else P


def hazirla(x: np.ndarray, geo: RFGeometri, yon: str, ekle: EklenenDarbe | None = None,
            yontem: str = "zdmf") -> tuple[np.ndarray, np.ndarray]:
    from gercek.dunya import blok_ici_ters, uygula, yon_coz
    z, maske = normallestir(x)
    ters, kimlik = yon_coz(yon)
    if ters:
        z = z[:, ::-1].copy()
    if kimlik is not None:  # 15. dal: sıfır dünya (kanal blokları karıştırılır; darbe SONRA eklenir)
        z, maske = uygula(z, maske, geo.f, kimlik, blok_ici_ters(yon))
    if ekle is not None:
        z = z + darbe_ekle(z, geo, maske, ekle)
    if yontem == "zdmf":
        z = zdmf(z)
    else:  # 12. dal: başka temizleme (ör. svd_prizma)
        from kiyas.yontemler import YONTEMLER
        z = np.array(YONTEMLER[yontem](z, geo), dtype=np.float64)
    z[~maske] = 0.0
    return z, maske
