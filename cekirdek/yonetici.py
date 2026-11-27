"""Yönetici (6b; beyin fırtınası 4, kullanıcının triyaj fikri): veri parçalarını ucuz bir risk ölçüsüyle yeşil/sarı/kırmızı
sınıflara ayırır ve toplam yanlış alarm iznini sınıflara, hedef örneklerin (eklenen sinyaller) en çok yakalandığı biçimde
dağıtır. Kazanç küresel eşiği geçmiyorsa küresel eşiği kullanır (yönetici yalnız gerektiğinde devreye girer). Alana bağımsız:
girdi sınıf başına arka plan (sıfır dünya) ve hedef puanları. Bağlı: numpy.
"""
from __future__ import annotations

import numpy as np

KIRMIZI, SARI = 0.05, 0.15


def risk_siniflari(risk, kirmizi: float = KIRMIZI, sari: float = SARI) -> np.ndarray:
    """0 yeşil, 1 sarı, 2 kırmızı: en riskli %5 kırmızı, sonraki %15 sarı (eşitlikte sıra korunur)."""
    risk = np.asarray(risk, float)
    n = risk.size
    sira = np.argsort(-risk, kind="stable")
    s = np.zeros(n, int)
    s[sira[:int(np.ceil((kirmizi + sari) * n))]] = 1
    s[sira[:int(np.ceil(kirmizi * n))]] = 2
    return s


def _esik(arka_azalan: np.ndarray, m: int) -> float:
    """Sınıfta en çok m arka plan aşımına izin veren eşik (aşım: puan ≥ eşik)."""
    return float(np.nextafter(arka_azalan[m], np.inf)) if m < arka_azalan.size else -np.inf


def butce_dagit(arka: list, hedef: list, izin: int) -> dict:
    """Sınıf başına izinler toplamı ≤ izin; hedef yakalama sayısını en büyütür. Döner: esik (sınıf başına), izin_sinif,
    bulunan, kuresel_bulunan, kullan ('yonetici' | 'kuresel')."""
    az = [np.sort(np.asarray(a, float))[::-1] for a in arka]
    hd = [np.asarray(h, float) for h in hedef]
    f = [[int(np.sum(hd[c] >= _esik(az[c], m))) for m in range(izin + 1)] for c in range(len(az))]
    en, sec = np.array(f[0]), [[(m,) for m in range(izin + 1)]]
    for c in range(1, len(az)):
        yeni, ys = [], []
        for m in range(izin + 1):
            j = max(range(m + 1), key=lambda j: en[j] + f[c][m - j])
            yeni.append(en[j] + f[c][m - j])
            ys.append(sec[-1][j] + (m - j,))
        en, sec = np.array(yeni), sec + [ys]
    paylar = list(sec[-1][izin])
    havuz = np.sort(np.concatenate(az))[::-1] if az else np.array([])
    tk = _esik(havuz, izin)
    kuresel = sum(int(np.sum(h >= tk)) for h in hd)
    bulunan = int(en[izin])
    if bulunan <= kuresel:
        return {"esik": [tk] * len(az), "izin_sinif": [int(np.sum(a >= tk)) for a in az], "bulunan": kuresel,
                "kuresel_bulunan": kuresel, "kuresel_esik": tk, "kullan": "kuresel"}
    return {"esik": [_esik(az[c], paylar[c]) for c in range(len(az))], "izin_sinif": paylar, "bulunan": bulunan,
            "kuresel_bulunan": kuresel, "kuresel_esik": tk, "kullan": "yonetici"}
