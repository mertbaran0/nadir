"""Katman 2 — darbeler (periyodik dizi, tek FRB, pulsar): dispersiyon gecikmesi, kanal içi yayılma, isteğe bağlı
tayf indisi ve saçılma kuyruğuyla; kesirli örnek örtüşmesi tam hesaplanır ve her kanalda akı (toplam) korunur.
Bağlı: sentetik.fizik, sentetik.ayar.
"""
from __future__ import annotations

import numpy as np

from sentetik.ayar import DarbeAyari, VektorAyari
from sentetik.fizik import dm_gecikme_s, huzme_kazanci, huzme_konumlari, kanal_ici_yayilma_s, snr_genlik

KATMAN = "darbe"
VARSAYILAN_ILK_S = 1.0
SACILMA_KESIM = 10.0  # kuyruk 10 zaman sabitinde kesilir; çekirdek yeniden normalize edilir (akı tam korunur)


def _kutu(s: float, e: float, n: int) -> tuple[int, np.ndarray]:
    """[s, e) aralığının (örnek biriminde) her örnek kutusuna düşen kesri; (başlangıç indeksi, ağırlıklar)."""
    k0, k1 = int(np.floor(s)), int(np.ceil(e))
    k = np.arange(k0, k1)
    w = np.clip(np.minimum(k + 1, e) - np.maximum(k, s), 0.0, None)
    return k0, w


def _varislar(d: DarbeAyari, sure_s: float, iz_suresi_s: float, sigar=None) -> list[float]:
    ilk = VARSAYILAN_ILK_S if d.ilk_varis_s is None else float(d.ilk_varis_s)
    if d.tur == "frb":
        return [ilk]
    if d.tur == "dizi":
        return [ilk + i * d.periyot_s for i in range(d.sayi)]
    out, t = [], ilk
    # pulsar: pencereye sığan tüm darbeler; "sığar" ölçütü aşağıdaki taşma denetimiyle aynı (yuvarlama payı dahil)
    while t + iz_suresi_s <= sure_s and (sigar is None or sigar(t)):
        out.append(t)
        t += d.periyot_s
    return out


def darbeler(onceki: np.ndarray, ayar: VektorAyari) -> tuple[np.ndarray, dict]:
    o = ayar.olcek
    f = o.frekanslar_mhz
    n_h, n_c, n_s = onceki.shape
    delta = np.zeros_like(onceki, dtype=np.float64)
    merkezler = huzme_konumlari(ayar.huzme.n, ayar.huzme.aralik_derece)
    kayitlar = []
    for d in ayar.darbeler:
        w = d.genislik_s / o.tsamp_s
        A = snr_genlik(d.snr, 1.0, n_c, w)
        gecikme = dm_gecikme_s(d.dm, f, f[0]) / o.tsamp_s
        yayilma = kanal_ici_yayilma_s(d.dm, o.foff_mhz, f) / o.tsamp_s
        w_eff = w + yayilma
        spec = (f / f[0]) ** d.tayf_indisi
        spec = spec / spec.mean()
        tau = (d.sacilma_s / o.tsamp_s) * (f / f[0]) ** -4 if d.sacilma_s > 0 else np.zeros(n_c)
        iz_s = (gecikme[-1] + w_eff[-1] + SACILMA_KESIM * tau[-1]) * o.tsamp_s
        sigar = lambda t0: bool(np.all(np.ceil(t0 / o.tsamp_s + gecikme + w_eff + SACILMA_KESIM * tau) + 1 <= n_s))
        varislar = _varislar(d, o.sure_s, iz_s, sigar)
        kazanclar = [huzme_kazanci(d.konum_derece, m, ayar.huzme.sigma_b_derece) for m in merkezler]

        profil = np.zeros((n_c, n_s))
        for t0 in varislar:
            bas = t0 / o.tsamp_s + gecikme
            son = bas + w_eff + SACILMA_KESIM * tau
            if np.any(bas < 0) or np.any(np.ceil(son) + 1 > n_s):  # +1: saçılma evrişiminin taşabileceği örnek
                raise ValueError(f"darbe izi pencereyi aşıyor (varış {t0} s, DM {d.dm}); sessizce kesilmez")
            for c in range(n_c):
                k0, kesir = _kutu(bas[c], bas[c] + w_eff[c], n_s)
                prof = kesir * (A * spec[c] * w / w_eff[c])
                if tau[c] > 0:
                    j = np.arange(int(np.ceil(SACILMA_KESIM * tau[c])) + 1)
                    cek = np.exp(-j / tau[c])
                    prof = np.convolve(prof, cek / cek.sum())
                profil[c, k0:k0 + prof.size] += prof
        for k in range(n_h):
            delta[k] += kazanclar[k] * profil
        kayitlar.append({
            "tur": d.tur, "dm": d.dm, "genislik_s": d.genislik_s, "istenen_snr": d.snr,
            "varis_s": [float(t) for t in varislar], "kanal_genligi": float(A),
            "huzme_kazanclari": [float(g) for g in kazanclar], "konum_derece": list(d.konum_derece),
            "tayf_indisi": d.tayf_indisi, "sacilma_s": d.sacilma_s,
        })
    return delta, {"darbeler": kayitlar}
