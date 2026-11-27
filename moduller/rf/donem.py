"""47a RF dönem özelliği: bir filterbank dosyasından alt bant başına iki ölçü — doluluk (kendi medyan/MAD'ine göre |z| > 5
zaman kutusu oranı) ve seviye (log₁₀ medyan güç − alt bantlar medyanı) — 16 zaman parçasından ortalama ve se; aynı dönemin
dosyalarını ters varyansla birleştirir. Çekirdek (cekirdek.zaman_degisim) bu serileri sınar. Bağlı: numpy, moduller.rf.denetim.
"""
from __future__ import annotations

import os

import numpy as np


def dosya_ozellik(x: np.ndarray, alt: int = 16, n_parca: int = 16, kutu: int = 64, esik: float = 5.0,
                  niceleme: bool = False) -> dict:
    """x: (kanal, zaman). Döner: doluluk, doluluk_se, seviye, seviye_se — her biri (alt bant sayısı,).
    niceleme=True (48b): seviye_se'ye 1 sayımlık tekdüze nicemleme tabanı √((1/m_b² + 1/m_ref²)/12)/ln 10 konur; 8 bitlik
    tam sayı medyanlar parçalar arasında aynı çıkınca istatistik se 0 oluyordu."""
    nb = x.shape[0] // alt
    T = x.shape[1] // n_parca // kutu * kutu
    dol, sev, meds = [], [], []
    for i in range(n_parca):
        p = np.asarray(x[: nb * alt, i * T:(i + 1) * T], np.float64).reshape(nb, alt, T)
        med = np.median(p, axis=(1, 2))
        meds.append(med)
        s = p.mean(1).reshape(nb, T // kutu, kutu).mean(2)
        m = np.median(s, 1, keepdims=True)
        mad = 1.4826 * np.median(np.abs(s - m), 1, keepdims=True)
        z = np.where(mad > 0, np.abs(s - m) / np.where(mad > 0, mad, 1), 0.0)
        dol.append((z > esik).mean(1))
        lg = np.log10(np.maximum(med, 1e-6))
        sev.append(lg - np.median(lg))
    dol, sev = np.array(dol), np.array(sev)
    k = np.sqrt(n_parca)
    sev_se = sev.std(0, ddof=1) / k
    if niceleme:
        mb = np.maximum(np.array(meds).mean(0), 0.5)
        sev_se = np.maximum(sev_se, np.sqrt((1 / mb ** 2 + 1 / np.median(mb) ** 2) / 12) / np.log(10))
    return {"doluluk": dol.mean(0), "doluluk_se": dol.std(0, ddof=1) / k,
            "seviye": sev.mean(0), "seviye_se": sev_se}


def donem_birlestir(ys: list, ses: list) -> tuple[np.ndarray, np.ndarray]:
    """Aynı dönemin dosyalarını ters varyansla birleştirir (se tabanı 1e-6: sıfır se tek dosyaya tüm ağırlığı vermesin)."""
    Y, S = np.array(ys, float), np.maximum(np.array(ses, float), 1e-6)
    w = 1 / S ** 2
    return (w * Y).sum(0) / w.sum(0), 1 / np.sqrt(w.sum(0))


def fil_oku(yol: str) -> np.ndarray:
    """SIGPROC .fil (8 bit) → (kanal, zaman) salt okunur bellek eşlemi; özgün dosya değişmez."""
    from moduller.rf.denetim import fil_bas_oku
    bas, _, n_bayt = fil_bas_oku(yol, 0)
    assert bas.get("nbits", 8) == 8
    ofs = os.path.getsize(yol) - n_bayt
    nc = int(bas["nchans"])
    m = np.memmap(yol, np.uint8, "r", offset=ofs, shape=(n_bayt // nc, nc))
    return m.T
