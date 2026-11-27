"""Katman 7 — kırpılma (ADC doyması, DOĞRUSAL DEĞİL): değerler [alt, üst] aralığına kesilir.
Kırpılan örnekler bilgi kaybıdır; maskesi kaydedilir ve ileride zarfın kayıp kaydına gider (atılmaz).
Bağlı: numpy.
"""
from __future__ import annotations

import numpy as np

from sentetik.ayar import VektorAyari

KATMAN = "kirpma"


def kirp(onceki: np.ndarray, ayar: VektorAyari) -> tuple[np.ndarray, dict]:
    p = ayar.kirpma
    maske = (onceki > p.ust) | (onceki < p.alt)
    delta = np.clip(onceki, p.alt, p.ust) - onceki
    return delta, {"alt": p.alt, "ust": p.ust, "kirpma_orani": float(maske.mean()),
                   "nonlinear": True, "maske_kirpma": maske}
